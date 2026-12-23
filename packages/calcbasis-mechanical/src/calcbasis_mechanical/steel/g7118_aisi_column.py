"""mechanical/G-7118 — axial strength of a cold-formed steel column, AISI S100-16 chapter E."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, G_STEEL, available, basis_param, s100
from ._dsm import distortional_strength, local_strength

CALC_ID = "mechanical/G-7118"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
FACTORS = (0.85, 1.80, 0.80)


def torsional_stress(area: float, ro2: float, j: float, cw: float, length: float) -> float:
    """σ_t of Eq. E2.2-5, in MPa."""
    return (G_STEEL * j + math.pi**2 * E_STEEL * cw / length**2) / (area * ro2)


def column_stress(fy: float, fcre: float) -> float:
    lam2 = fy / fcre
    return fy * (0.658**lam2 if lam2 <= 2.25 else 0.877 / lam2)


def _elastic(v):
    """F_cre and the partial buckling stresses of E2.1 to E2.3."""
    symmetry = v["symmetry"]
    sx = math.pi**2 * E_STEEL * (v["radius_x"] / v["effective_length_x"]) ** 2
    sy = math.pi**2 * E_STEEL * (v["radius_y"] / v["effective_length_y"]) ** 2
    out = {"flexural_stress_x": sx, "flexural_stress_y": sy}
    if symmetry == "no_torsion":
        return min(sx, sy), out
    for name in ("torsion_constant", "warping_constant", "effective_length_t"):
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for an open section. No result is returned.",
                hint="Use symmetry no_torsion only for closed sections and sections held against twist.",
            )
    xo = v["shear_centre_distance"]
    if (symmetry == "singly_symmetric") != (xo is not None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: shear_centre_distance belongs to singly_symmetric and only to it. No result is returned.",
            hint="It is zero for doubly and point-symmetric sections, so leave it out there.",
        )
    xo = xo or 0.0
    ro2 = v["radius_x"] ** 2 + v["radius_y"] ** 2 + xo**2
    st = torsional_stress(v["area"], ro2, v["torsion_constant"], v["warping_constant"], v["effective_length_t"])
    out["torsional_stress"] = st
    if symmetry != "singly_symmetric":
        return min(sx, sy, st), out
    beta = 1.0 - xo**2 / ro2
    total = sx + st
    ft = (total - math.sqrt(total**2 - 4.0 * beta * sx * st)) / (2.0 * beta)
    out["flexural_torsional_stress"] = ft
    return min(sy, ft), out


def _formula(v, ctx):
    area, fy, basis = v["area"], v["yield_strength"], v["design_basis"]
    fcre, out = _elastic(v)
    fn = column_stress(fy, fcre)
    pne = area * fn
    modes = {"global_strength": pne}
    ae, pcrl, pcrd = v["effective_area"], v["local_buckling_load"], v["distortional_buckling_load"]
    if ae is not None and pcrl is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_area and local_buckling_load are two methods. No result is returned.",
            hint="Enter one of them: effective width method or direct strength method.",
        )
    if ae is not None:
        if ae > area:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: effective_area is above area. No result is returned.",
                hint="Take it from the effective widths at the stress F_n.",
            )
        modes["local_strength"] = ae * fn
    elif pcrl is not None:
        modes["local_strength"] = local_strength(pne, pcrl)
        out["local_slenderness"] = math.sqrt(pne / pcrl)
    else:
        ctx.warn(
            "local_not_checked",
            "Neither effective_area nor local_buckling_load is given, so local buckling is not in the result.",
        )
    if pcrd is not None:
        py = area * fy
        modes["distortional_strength"] = distortional_strength(py, pcrd, limit=0.561, factor=0.25, power=0.6)
        out["distortional_slenderness"] = math.sqrt(py / pcrd)
    else:
        ctx.warn(
            "distortional_not_checked",
            "No distortional buckling load. Sections with lipped flanges need that check of section E4 as well.",
        )
    nominal = min(modes.values())
    pa = available(nominal, basis, FACTORS)
    out |= {name: value / 1e3 for name, value in modes.items()}
    out |= {
        "available_strength": pa / 1e3,
        "nominal_strength": nominal / 1e3,
        "elastic_buckling_stress": fcre,
        "column_slenderness": math.sqrt(fy / fcre),
        "column_stress": fn,
    }
    if v["axial_force"] is not None:
        use = v["axial_force"] * 1e3 / pa
        out["utilisation"] = use
        if use > 1.0 and not math.isclose(use, 1.0, rel_tol=1e-9):
            ctx.warn("strength_exceeded", f"The utilisation is {use:.2f}. The column is not strong enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel column strength (AISI S100)",
        version="1.0.0",
        summary=(
            "Axial strength of a cold-formed steel column by chapter E of AISI S100-16: flexural, torsional and "
            "flexural-torsional buckling, with local and distortional buckling."
        ),
        keywords=(
            "AISI S100 column strength",
            "cold-formed steel compression member",
            "flexural-torsional buckling C-section stud",
            "stud axial strength AISI",
            "Pne Fn Fcre cold-formed",
            "美标冷弯型钢 轴心受压",
            "AISI S100 弯扭屈曲 立柱",
            "冷弯薄壁 轻钢龙骨 轴压承载力 美标",
        ),
        inputs=(
            basis_param(),
            Param(
                "symmetry",
                "Section: closed or held against twist (no_torsion), open singly symmetric such as C or hat, doubly "
                "symmetric, or point-symmetric such as Z.",
                kind="choice",
                choices=("no_torsion", "singly_symmetric", "doubly_symmetric", "point_symmetric"),
            ),
            Param("area", "Gross area.", unit="mm^2", symbol="A_g", **_POS),
            Param("yield_strength", "Design yield strength.", unit="MPa", symbol="F_y", hard_min=150.0, hard_max=655.0),
            Param(
                "radius_x",
                "Radius of gyration about x. For one axis of symmetry, x is that axis. For a Z, a principal axis.",
                unit="mm",
                symbol="r_x",
                **_POS,
            ),
            Param("radius_y", "Radius of gyration about the other principal axis.", unit="mm", symbol="r_y", **_POS),
            Param("effective_length_x", "Effective length K·L for bending about x.", unit="mm", symbol="KL_x", **_POS),
            Param("effective_length_y", "Effective length K·L for bending about y.", unit="mm", symbol="KL_y", **_POS),
            Param(
                "effective_length_t",
                "Effective length K·L for twisting. For open sections.",
                unit="mm",
                symbol="KL_t",
                required=False,
                **_POS,
            ),
            Param(
                "shear_centre_distance",
                "Distance from the centroid to the shear centre, without its sign. For singly symmetric sections.",
                unit="mm",
                symbol="x_o",
                required=False,
                **_POS,
            ),
            Param(
                "torsion_constant",
                "St Venant torsion constant. For open sections.",
                unit="mm^4",
                symbol="J",
                required=False,
                **_POS,
            ),
            Param(
                "warping_constant",
                "Warping constant. For open sections.",
                unit="mm^6",
                symbol="C_w",
                required=False,
                **_POS,
            ),
            Param(
                "effective_area",
                "Effective area at the stress F_n, for the effective width method.",
                unit="mm^2",
                symbol="A_e",
                required=False,
                **_POS,
            ),
            Param(
                "local_buckling_load",
                "Elastic local buckling load, for the direct strength method.",
                unit="N",
                symbol="P_crl",
                required=False,
                **_POS,
            ),
            Param(
                "distortional_buckling_load",
                "Elastic distortional buckling load.",
                unit="N",
                symbol="P_crd",
                required=False,
                **_POS,
            ),
            Param("axial_force", "Required axial strength.", unit="kN", symbol="P", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("available_strength", "Available axial strength.", "kN", "P_a"),
            Output("nominal_strength", "Nominal axial strength.", "kN", "P_n"),
            Output("utilisation", "Force over the available strength.", "1", "U"),
            Output("global_strength", "Nominal strength for yielding and global buckling.", "kN", "P_ne"),
            Output("local_strength", "Nominal strength with local buckling.", "kN", "P_nl"),
            Output("distortional_strength", "Nominal strength for distortional buckling.", "kN", "P_nd"),
            Output("column_stress", "Stress F_n. Use it for the effective widths.", "MPa", "F_n"),
            Output("elastic_buckling_stress", "Least elastic buckling stress.", "MPa", "F_cre"),
            Output("flexural_stress_x", "Elastic stress for flexural buckling about x.", "MPa", "σ_ex"),
            Output("flexural_stress_y", "Elastic stress for flexural buckling about y.", "MPa", "σ_ey"),
            Output("torsional_stress", "Elastic stress for torsional buckling.", "MPa", "σ_t"),
            Output("flexural_torsional_stress", "Elastic stress for flexural-torsional buckling.", "MPa", "F_ft"),
            Output("column_slenderness", "Slenderness of the column.", "1", "λ_c", intermediate=True),
            Output("local_slenderness", "Slenderness for local buckling.", "1", "λ_l", intermediate=True),
            Output("distortional_slenderness", "Slenderness for distortional buckling.", "1", "λ_d", intermediate=True),
        ),
        formulas=(
            "σ_ex = π²·E/(KL_x/r_x)², σ_ey = π²·E/(KL_y/r_y)²",
            "σ_t = [G·J + π²·E·C_w/KL_t²]/(A_g·r_o²), r_o² = r_x² + r_y² + x_o²",
            "F_ft = [σ_ex + σ_t − √((σ_ex + σ_t)² − 4·β·σ_ex·σ_t)]/(2·β), β = 1 − (x_o/r_o)²",
            "F_n = 0.658^(λ_c²)·F_y for λ_c ≤ 1.5, 0.877/λ_c²·F_y above, λ_c = √(F_y/F_cre)",
            "P_ne = A_g·F_n",
            "P_nl = A_e·F_n (effective width method)",
            "P_nl = [1 − 0.15·(P_crl/P_ne)^0.4]·(P_crl/P_ne)^0.4·P_ne for λ_l > 0.776",
            "P_nd = [1 − 0.25·(P_crd/P_y)^0.6]·(P_crd/P_y)^0.6·P_y for λ_d > 0.561",
            "P_a = φ_c·P_n or P_n/Ω_c, φ_c = 0.85 (LRFD), 0.80 (LSD), Ω_c = 1.80",
        ),
        assumptions=(
            "E = 203 000 MPa and G = 78 000 MPa.",
            "The section is inside the limits of table B4.1-1, so Ω_c and φ_c of chapter E apply.",
            "The load acts through the centroid of the effective section.",
        ),
        limitations=(
            "Sections without any symmetry and sections with holes are not covered.",
            "Single angles need an extra moment by section H1.2, which is not added here.",
            "The reduced radius of closed boxes of steel with 3 to 10 % elongation (E2.1.1) is not used.",
        ),
        sources=(s100("E2.1 to E2.3, E3.1, E3.2.1, E4.1"),),
        related=("mechanical/G-7117", "mechanical/G-7105", "mechanical/G-7119", "mechanical/G-7107"),
        formula=_formula,
    )
)
