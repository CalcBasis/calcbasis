"""mechanical/G-7724 — panel zone of a special moment frame joint, AISC 341-22 section E3.6e."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7724"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    depth, flange, dc = v["beam_depth"], v["beam_flange_thickness"], v["column_depth"]
    tcf, web, doubler, fy = (
        v["column_flange_thickness"],
        v["column_web_thickness"],
        v["doubler_thickness"],
        v["column_yield_strength"],
    )
    inner, wide = depth - 2.0 * flange, dc - 2.0 * tcf
    if min(inner, wide) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the flanges leave no panel. No result is returned.",
            hint="Check the depths and the flange thicknesses.",
        )
    plates = 0.0 if doubler == 0.0 else v["doubler_plates"]
    least = (inner + wide) / 90.0
    moments = v["face_moment_1"] + v["face_moment_2"]
    needed = moments * 1e3 / (depth - flange) - v["column_shear"]
    axial = 0.0
    if v["axial_force"] is not None:
        if v["column_area"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the area of the column is missing. No result is returned.",
                hint="Enter column_area together with axial_force.",
            )
        axial = v["axial_force"] * 1e3 / (v["column_area"] * 1e2 * fy)
        if axial >= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the axial force alone yields the column. No result is returned.",
                hint="Check the axial force and the area.",
            )
    if v["panel_deformation"] == "included":
        share = min(1.0, 1.9 - 1.2 * axial)
        extra = 3.0 * v["column_flange_width"] * tcf**2 / depth
    else:
        share, extra = min(1.0, 1.4 - axial), 0.0
    unit = 0.6 * fy * share / 1e3
    strength = unit * (dc * (web + plates * doubler) + extra)
    total = max((needed / unit - extra) / dc, 0.0)
    missing = max(total - web, 0.0)
    out = {
        "utilization": needed / strength,
        "required_shear": needed,
        "design_shear": strength,
        "least_thickness": least,
        "needed_thickness": total,
        "needed_doubler": missing,
        "axial_ratio": axial,
        "axial_factor": share,
    }
    if needed > strength:
        ctx.warn("panel_zone_weak", f"The panel zone needs {missing:.1f} mm of doubler plates, or a heavier column.")
    if doubler > 0.0:
        out["doubler_weld_force"] = 0.6 * fy * doubler / 1e3
        if doubler < 6.0:
            ctx.warn("doubler_too_thin", "Doubler plates must be at least 6 mm thick.")
    if v["plug_welds"] == "yes" and doubler > 0.0:
        out["plug_weld_grid"] = 90.0 * min(web, doubler)
        if web + plates * doubler < least:
            ctx.warn("panel_too_slender", f"Web and doubler plates together are thinner than {least:.1f} mm.")
    elif web < least or 0.0 < doubler < least:
        ctx.warn(
            "panel_too_slender",
            f"The web and each doubler plate must be at least {least:.1f} mm thick, or be joined with plug welds.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Panel zone of a special moment frame joint: shear, thickness and doubler plates (AISC 341-22)",
        version="1.0.0",
        summary="Shear of the column panel zone from the probable beam moments, its strength with the seismic resistance factor of 1.0, the least thickness against buckling and the doubler plates that are needed.",
        keywords=(
            "seismic panel zone AISC 341",
            "panel zone thickness (dz + wz)/90",
            "special moment frame doubler plate",
            "AISC 341 E3.6e",
            "SMF panel zone shear",
            "plug welds doubler",
            "抗震节点域 美标",
            "节点域 厚度 (dz+wz)/90",
            "特殊抗弯框架 节点域 补强板",
            "AISC 341 节点域",
        ),
        inputs=(
            Param(
                "face_moment_1",
                "Probable maximum moment of the beam at the column face, from G-7729 or G-7725.",
                unit="kN*m",
                symbol="M_f1",
                **_POS,
            ),
            Param(
                "face_moment_2",
                "The same for the beam on the other side.",
                unit="kN*m",
                symbol="M_f2",
                hard_min=0.0,
                default=0.0,
                default_reason="One beam.",
            ),
            Param(
                "column_shear",
                "Shear of the column at the same time. It relieves the panel zone.",
                unit="kN",
                symbol="V_c",
                hard_min=0.0,
                default=0.0,
                default_reason="Not counted, on the safe side.",
            ),
            Param("beam_depth", "Depth of the deeper beam.", unit="mm", symbol="d_b", **_POS),
            Param("beam_flange_thickness", "Thickness of its flange.", unit="mm", symbol="t_bf", **_POS),
            Param("column_depth", "Depth of the column.", unit="mm", symbol="d_c", **_POS),
            Param("column_flange_width", "Width of the column flange.", unit="mm", symbol="b_cf", **_POS),
            Param("column_flange_thickness", "Thickness of the column flange.", unit="mm", symbol="t_cf", **_POS),
            Param(
                "column_web_thickness",
                "Thickness of the column web without doubler plates.",
                unit="mm",
                symbol="t_cw",
                **_POS,
            ),
            Param(
                "doubler_thickness",
                "Thickness of one doubler plate. 0 without plates.",
                unit="mm",
                symbol="t_d",
                hard_min=0.0,
                default=0.0,
                default_reason="No doubler plate.",
            ),
            Param(
                "doubler_plates",
                "Number of doubler plates.",
                unit="1",
                symbol="n_d",
                whole=True,
                hard_min=1.0,
                hard_max=2.0,
                default=1.0,
                default_reason="One plate.",
            ),
            Param(
                "plug_welds",
                "yes: plug welds join the doubler plates to the web, so that they buckle together.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="No plug welds.",
            ),
            Param(
                "column_yield_strength",
                "Specified minimum yield stress of the column web and of the doubler plates.",
                unit="MPa",
                symbol="F_yc",
                **_POS,
            ),
            Param(
                "axial_force",
                "Required compression of the column.",
                unit="kN",
                symbol="P_r",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "column_area",
                "Gross area of the column. Needed with the axial force.",
                unit="cm^2",
                symbol="A_g",
                required=False,
                **_POS,
            ),
            Param(
                "panel_deformation",
                "included: the frame analysis counts the inelastic deformation of the panel zone, so the column flanges add strength. not_included: they do not.",
                kind="choice",
                choices=("not_included", "included"),
                default="not_included",
                default_reason="The safe choice.",
            ),
        ),
        outputs=(
            Output("utilization", "Required over design shear strength.", "1", "U"),
            Output("required_shear", "Shear of the panel zone.", "kN", "R_u"),
            Output("design_shear", "Design shear strength.", "kN", "φ_v·R_n"),
            Output("least_thickness", "Least thickness of the web and of each doubler plate.", "mm", "t_min"),
            Output("needed_thickness", "Total thickness that the shear needs.", "mm", "t_req"),
            Output("needed_doubler", "Total thickness of doubler plates that the shear needs.", "mm", "t_d,req"),
            Output("plug_weld_grid", "Largest sum of the two distances between plug welds.", "mm", "s_1 + s_2"),
            Output(
                "doubler_weld_force",
                "Shear yield strength of one doubler plate per length, for its welds.",
                "kN/mm",
                "q_d",
            ),
            Output("axial_ratio", "Axial force over the yield force of the column.", "1", "η", intermediate=True),
            Output("axial_factor", "Reduction for the axial force.", "1", "k_a", intermediate=True),
        ),
        formulas=(
            "R_u = (M_f1 + M_f2)/(d_b − t_bf) − V_c",
            "t_min = (d_z + w_z)/90, d_z = d_b − 2·t_bf, w_z = d_c − 2·t_cf",
            "not included: R_n = 0.6·F_yc·d_c·t·k_a, k_a = 1.4 − η ≤ 1",
            "included: R_n = 0.6·F_yc·(d_c·t + 3·b_cf·t_cf²/d_b)·k_a, k_a = 1.9 − 1.2·η ≤ 1",
            "t = t_cw + n_d·t_d, φ_v = 1.0",
            "t_req: thickness t with R_n = R_u, t_d,req = t_req − t_cw ≥ 0",
            "s_1 + s_2 = 90·min(t_cw; t_d)",
            "q_d = 0.6·F_yc·t_d",
            "η = P_r/(A_g·F_yc)",
        ),
        assumptions=(
            "The beam moment acts as a couple of forces at the flange centres.",
            "Column web and doubler plates have the same yield stress.",
        ),
        limitations=(
            "The page works at the LRFD level. ASD with Ω_v = 1.50 gives the same utilization when the moments are divided by 1.5.",
            "At least four plug welds are needed when they are used.",
            "Doubler plates must reach at least 150 mm above and below the deeper beam unless they end at continuity plates. Their welds are not checked.",
            "Intermediate and ordinary moment frames use the resistance factor of 0.90 and the moments of the analysis. See G-6001.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section E3.6e, equation E3-6",
                note="Required shear, resistance factor, least thickness, plug welds and doubler plates. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 360-22, Specification for Structural Steel Buildings (August 1, 2022, as revised in January 2025)",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section J10.6, equations J10-9 to J10-12",
                note="Nominal shear strength of the panel zone. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-6001",
            "mechanical/G-6007",
            "mechanical/G-7725",
            "mechanical/G-7729",
            "mechanical/G-6004",
        ),
        formula=_formula,
    )
)
