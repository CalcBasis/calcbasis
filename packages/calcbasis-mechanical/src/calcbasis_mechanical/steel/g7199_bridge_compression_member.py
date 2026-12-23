"""mechanical/G-7199 — compression members of steel bridges, AASHTO LRFD 6.9.4 in the FHWA handbook."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aashto_girder import column_strength
from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7199"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    area, fy, e, g = v["gross_area"], v["yield_strength"], v["elastic_modulus"], v["shear_modulus"]
    ix, iy = v["inertia_x"] * 1e4, v["inertia_y"] * 1e4
    lx, ly = v["effective_length_x"] * 1000.0, v["effective_length_y"] * 1000.0
    plates = v["stiffened_plates"] or []
    root = sqrt(e / fy)
    removed = 0.0
    for row in plates:
        slenderness = row["width"] / row["plate_thickness"]
        uniform = v["section_type"] == "box"
        first, second = (1.40, 0.38) if uniform else (1.49, 0.34)
        if slenderness >= first * root:
            effective = 1.92 * row["plate_thickness"] * root * (1.0 - second / slenderness * root)
            removed += row["number"] * max(row["width"] - effective, 0.0) * row["plate_thickness"]
    if removed >= area:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plates have more area than the member. No result is returned.",
            hint="Check gross_area and the widths, thicknesses and numbers of the plates.",
        )
    if v["flange_slenderness"] is not None:
        limit = 0.64 * sqrt(v["flange_coefficient"] * e / fy)
        if v["flange_slenderness"] > limit:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: an unstiffened plate is slender (b/t limit {limit:.1f}). No result is returned.",
                hint="Use a thicker plate. The reduction for slender unstiffened plates is not included.",
            )
    q = 1.0 - removed / area
    squash = q * fy * area / 1000.0
    slender_x, slender_y = lx / sqrt(ix / area), ly / sqrt(iy / area)
    out = {}
    if v["connector_spacing"] is not None:
        if v["component_radius"] is None or v["component_distance"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a built-up member needs component_radius and component_distance. No result is returned.",
                hint="Enter the radius of gyration of one component and the distance between the centroids.",
            )
        alpha = v["component_distance"] / (2.0 * v["component_radius"])
        local = v["connector_spacing"] / v["component_radius"]
        slender_y = sqrt(slender_y**2 + 0.82 * alpha**2 / (1.0 + alpha**2) * local**2)
        if local > 0.75 * max(slender_x, slender_y):
            ctx.warn("connector_spacing", "The slenderness of one component is above 3/4 of that of the member.")
    elastic = {"x": pi**2 * e * area / slender_x**2 / 1000.0, "y": pi**2 * e * area / slender_y**2 / 1000.0}
    pe = min(elastic.values())
    if v["torsion_constant"] is not None:
        yo = v["shear_center_distance"]
        polar = yo**2 + (ix + iy) / area
        lz = (v["effective_length_z"] or max(v["effective_length_x"], v["effective_length_y"])) * 1000.0
        pz = (pi**2 * e * v["warping_constant"] * 1e6 / lz**2 + g * v["torsion_constant"] * 1e4) / polar / 1000.0
        if yo > 0.0:
            h = 1.0 - yo**2 / polar
            total = elastic["y"] + pz
            coupled = total / (2.0 * h) * (1.0 - sqrt(max(1.0 - 4.0 * elastic["y"] * pz * h / total**2, 0.0)))
        else:
            coupled = pz
        out["torsional_load"] = coupled
        pe = min(pe, coupled)
    nominal = column_strength(squash, pe)
    out |= {
        "design_resistance": v["compression_factor"] * nominal,
        "nominal_resistance": nominal,
        "elastic_load": pe,
        "elastic_load_x": elastic["x"],
        "elastic_load_y": elastic["y"],
        "squash_load": squash,
        "form_factor": q,
        "slenderness_x": slender_x,
        "slenderness_y": slender_y,
    }
    ratio = 0.0
    if v["compression"] is not None:
        ratio = v["compression"] / out["design_resistance"]
        out["utilisation"] = out["axial_ratio"] = ratio
    bending = v["moment_ratio_x"] + v["moment_ratio_y"]
    if bending:
        out["utilisation"] = ratio / 2.0 + bending if ratio < 0.2 else ratio + 8.0 / 9.0 * bending
    if out.get("utilisation", 0.0) > 1.0:
        ctx.warn("overstressed", "The member is above its design resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compression member of a steel bridge, also with bending (AASHTO LRFD)",
        version="1.0.0",
        summary="Design compression resistance of a bridge member from flexural, torsional and torsional-flexural buckling, with slender webs or box walls and built-up members, and the check with bending.",
        keywords=(
            "AASHTO compression member resistance 6.9.4",
            "bridge truss chord buckling",
            "slender element form factor Q_a box chord",
            "built-up member modified slenderness",
            "beam-column interaction bridge AASHTO",
            "钢桥 受压构件 稳定承载力",
            "桁架桥 弦杆 压弯",
            "组合构件 换算长细比 AASHTO",
        ),
        inputs=(
            Param(
                "section_type",
                "Section for the plates held on both edges: box (box section of uniform thickness) or other (such as a web).",
                kind="choice",
                choices=("box", "other"),
            ),
            Param("gross_area", "Gross area.", unit="mm^2", symbol="A_g", **_POS),
            Param("inertia_x", "Moment of inertia about the x axis.", unit="cm^4", symbol="I_x", **_POS),
            Param(
                "inertia_y",
                "Moment of inertia about the y axis, the axis of symmetry of a singly symmetric section.",
                unit="cm^4",
                symbol="I_y",
                **_POS,
            ),
            Param(
                "effective_length_x",
                "Effective length for buckling about the x axis.",
                unit="m",
                symbol="K·L_x",
                **_POS,
            ),
            Param(
                "effective_length_y",
                "Effective length for buckling about the y axis.",
                unit="m",
                symbol="K·L_y",
                **_POS,
            ),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "stiffened_plates",
                "Plates held on both long edges, such as webs and box walls.",
                kind="table",
                symbol="b_i",
                fields=(
                    Param("width", "Clear width.", unit="mm", symbol="b", **_POS),
                    Param("plate_thickness", "Thickness.", unit="mm", symbol="t", **_POS),
                    Param("number", "Number of equal plates.", unit="1", symbol="n", whole=True, **_POS),
                ),
                min_rows=0,
                max_rows=6,
                required=False,
            ),
            Param(
                "flange_slenderness",
                "Largest b/t of a plate held on one edge only.",
                unit="1",
                symbol="b/t",
                required=False,
                **_POS,
            ),
            Param(
                "flange_coefficient",
                "Buckling coefficient of that plate.",
                unit="1",
                symbol="k_c",
                default=0.35,
                default_reason="Lowest value for flanges of built-up sections. Rolled flanges: 0.76.",
                hard_max=1.4,
                **_POS,
            ),
            Param(
                "torsion_constant",
                "St. Venant torsion constant. Enter it to check torsional buckling.",
                unit="cm^4",
                symbol="J",
                required=False,
                **_POS,
            ),
            Param(
                "warping_constant",
                "Warping constant.",
                unit="cm^6",
                symbol="C_w",
                default=0.0,
                default_reason="Tees, double angles and cruciform sections.",
                hard_min=0.0,
            ),
            Param(
                "shear_center_distance",
                "Distance from the centroid to the shear centre.",
                unit="mm",
                symbol="y_o",
                default=0.0,
                default_reason="Doubly symmetric section.",
                hard_min=0.0,
            ),
            Param(
                "effective_length_z",
                "Effective length for torsional buckling. Without it, the larger of the other two.",
                unit="m",
                symbol="K·L_z",
                required=False,
                **_POS,
            ),
            Param(
                "connector_spacing",
                "Distance between the connectors of a built-up member that bends about the y axis.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "component_radius",
                "Radius of gyration of one component, about its axis parallel to y.",
                unit="mm",
                symbol="r_ib",
                required=False,
                **_POS,
            ),
            Param(
                "component_distance",
                "Distance between the centroids of the components.",
                unit="mm",
                symbol="h",
                required=False,
                **_POS,
            ),
            Param("compression", "Factored compression.", unit="kN", symbol="P_u", required=False, hard_min=0.0),
            Param(
                "moment_ratio_x",
                "Factored second-order moment over the design moment resistance, about the x axis.",
                unit="1",
                symbol="m_x",
                default=0.0,
                default_reason="No bending.",
                hard_min=0.0,
            ),
            Param(
                "moment_ratio_y",
                "The same about the y axis.",
                unit="1",
                symbol="m_y",
                default=0.0,
                default_reason="No bending.",
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
            Param(
                "shear_modulus",
                "Shear modulus.",
                unit="MPa",
                symbol="G",
                default=77200.0,
                default_reason="Steel, 11,200 ksi.",
                **_POS,
            ),
            Param(
                "compression_factor",
                "Resistance factor for compression.",
                unit="1",
                symbol="φ_c",
                default=0.9,
                default_reason="Value in the handbook.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("design_resistance", "Design compression resistance.", "kN", "φ_c·P_n"),
            Output("nominal_resistance", "Nominal compression resistance.", "kN", "P_n"),
            Output("utilisation", "Ratio of the member check, with bending if given.", "1", "U"),
            Output("axial_ratio", "Compression over the design resistance.", "1", "U_P"),
            Output("elastic_load", "Governing elastic buckling load.", "kN", "P_e", intermediate=True),
            Output("elastic_load_x", "Elastic buckling load about the x axis.", "kN", "P_ex", intermediate=True),
            Output("elastic_load_y", "Elastic buckling load about the y axis.", "kN", "P_ey", intermediate=True),
            Output(
                "torsional_load",
                "Elastic torsional or torsional-flexural buckling load.",
                "kN",
                "P_eTF",
                intermediate=True,
            ),
            Output("squash_load", "Stub column strength.", "kN", "P_o", intermediate=True),
            Output("form_factor", "Form factor for slender plates.", "1", "Q_a", intermediate=True),
            Output("slenderness_x", "Slenderness about the x axis.", "1", "λ_x", intermediate=True),
            Output(
                "slenderness_y",
                "Slenderness about the y axis, with the effect of connectors.",
                "1",
                "λ_y",
                intermediate=True,
            ),
        ),
        formulas=(
            "P_e ≥ 0.44·P_o: P_n = 0.658^(P_o/P_e)·P_o, otherwise P_n = 0.877·P_e",
            "P_o = Q_a·F_y·A_g, Q_a = 1 − Σ n·(b − b_e)·t/A_g",
            "Box: b_e = 1.92·t·√(E/F_y)·[1 − 0.38/(b/t)·√(E/F_y)], b/t ≥ 1.40·√(E/F_y)",
            "Other: b_e = 1.92·t·√(E/F_y)·[1 − 0.34/(b/t)·√(E/F_y)], b/t ≥ 1.49·√(E/F_y)",
            "Plates held on one edge: b/t ≤ 0.64·√(k_c·E/F_y)",
            "P_ex = π²·E·A_g/λ_x², P_ey = π²·E·A_g/λ_y²",
            "Built-up: λ_y² = (K·L_y/r_y)² + 0.82·α²/(1 + α²)·(a/r_ib)², α = h/(2·r_ib)",
            "P_ez = [π²·E·C_w/(K·L_z)² + G·J]/r_o², r_o² = y_o² + (I_x + I_y)/A_g",
            "P_eTF = (P_ey + P_ez)/(2·H)·[1 − √(1 − 4·P_ey·P_ez·H/(P_ey + P_ez)²)]",
            "H = 1 − y_o²/r_o², P_eTF = P_ez for y_o = 0",
            "P_u/(φ_c·P_n) < 0.2: U = P_u/(2·φ_c·P_n) + m_x + m_y",
            "Otherwise U = P_u/(φ_c·P_n) + 8/9·(m_x + m_y)",
        ),
        assumptions=(
            "The member is straight and has the same section and compression over its length.",
            "The edge stress of slender plates is taken as F_y.",
            "The connectors of a built-up member are welded or fully tensioned bolts, and its ends cannot slip.",
        ),
        limitations=(
            "Slender plates that are held on one edge only are refused.",
            "Single angles, laced and battened members need other rules.",
            "Later editions of the standard may use another resistance factor and another rule for slender plates.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("behavior", "5.2.1 to 5.2.5 and 5.6.2 (equations 5.2.1-1 to 5.2.5-1 and 5.6.2-1)"),),
        related=(
            "mechanical/G-7197",
            "mechanical/G-7609",
            "mechanical/G-7610",
        ),
        formula=_formula,
    )
)
