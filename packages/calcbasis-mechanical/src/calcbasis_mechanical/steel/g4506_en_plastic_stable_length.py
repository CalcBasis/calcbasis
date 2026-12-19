"""mechanical/G-4506 — stable lengths of segments with plastic hinges, EN 1993-1-1 6.3.5.3 and annex BB.3.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4506"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.5.3(1)B (6.68); annex BB.3.1.1 (BB.5), BB.3.1.2 (BB.6), (BB.7), (BB.8), with AC2",
    note="6.3.5.3: for uniform I or H segments with h/t_f ≤ 40ε, linear moment and no significant compression, "
    "L_stable = 35εi_z for 0.625 ≤ ψ ≤ 1 and (60 − 40ψ)εi_z for −1 ≤ ψ ≤ 0.625, ψ = M_Ed,min/M_pl,Rd. BB.5: "
    "L_m = 38i_z/√[(1/57.4)(N_Ed/A) + (1/(756C_1²))(W_pl,y²/(A·I_T))(f_y/235)²] (N, mm), C_1 = k_c⁻² with k_c from "
    "table 6.6. BB.6: L_k = (5.4 + 600f_y/E)(h/t_f)i_z/√(5.4(f_y/E)(h/t_f)² − 1) for constant moment between "
    "torsional restraints; BB.7: L_s = √C_m·L_k·M_pl,y,Rk/(M_N,y,Rk + aN_Ed) for a linear gradient with compression; "
    "BB.8: L_s = √C_n·L_k for a non-linear gradient. Method cited; text not reproduced. Checked against the text of "
    "EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-19; clause numbers differ in the 2022 edition.",
)


def _formula(v, ctx):
    iz, fy, e = v["radius_z"], v["yield_strength"], v["elastic_modulus"]
    eps = math.sqrt(235.0 / fy)
    out: dict[str, float] = {"epsilon": eps}
    n_ed = v["design_force"] * 1000.0
    have_lm = [v[k] is not None for k in ("area", "plastic_modulus", "torsion_constant")]
    if any(have_lm) and not all(have_lm):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: L_m needs area, plastic_modulus and torsion_constant together. No result is returned.",
            hint="Take A, W_pl,y and I_T from the section table.",
        )
    if all(have_lm):
        c1 = v["kc"] ** -2
        a, w, it = v["area"], v["plastic_modulus"], v["torsion_constant"]
        root = n_ed / a / 57.4 + (w * w / (a * it)) * (fy / 235.0) ** 2 / (756.0 * c1 * c1)
        out["lateral_stable_length"] = 38.0 * iz / math.sqrt(root) / 1000.0
        out["c1_used"] = c1
    ratio = v["depth"] / v["flange_thickness"]
    out["depth_ratio"] = ratio
    den = 5.4 * fy / e * ratio**2 - 1.0
    if den > 0.0:
        lk = (5.4 + 600.0 * fy / e) * ratio * iz / math.sqrt(den) / 1000.0
        out["torsional_stable_length"] = lk
        if v["cm"] is not None:
            if v["plastic_moment"] is None or v["reduced_moment"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: L_s with C_m needs plastic_moment and reduced_moment. No result is returned.",
                    hint="M_pl,y,Rk and M_N,y,Rk are characteristic values (f_y, no γ).",
                )
            denom = v["reduced_moment"] + v["restraint_offset"] / 1000.0 * v["design_force"]
            out["gradient_stable_length"] = math.sqrt(v["cm"]) * lk * v["plastic_moment"] / denom
        elif v["cn"] is not None:
            out["gradient_stable_length"] = math.sqrt(v["cn"]) * lk
    else:
        ctx.warn("lk_not_defined", "5.4(f_y/E)(h/t_f)² ≤ 1: BB.6 gives no length for so stocky a flange.")
    if v["moment_ratio"] is not None:
        psi = v["moment_ratio"]
        factor = 35.0 if psi >= 0.625 else 60.0 - 40.0 * psi
        out["stable_length"] = factor * eps * iz / 1000.0
        if ratio > 40.0 * eps:
            ctx.warn("depth_ratio_exceeded", f"h/t_f = {ratio:.1f} > 40ε = {40 * eps:.1f}: (6.68) does not apply.")
        if v["design_force"] > 0.0:
            ctx.warn("compression_present", "(6.68) is for segments without significant axial compression.")
    if v["segment_length"] is not None:
        governing = [out[k] for k in ("stable_length", "lateral_stable_length") if k in out]
        if governing:
            out["length_ratio"] = v["segment_length"] / min(governing)
            if out["length_ratio"] > 1.0:
                ctx.warn("segment_too_long", "The segment is longer than the stable length: check it by 6.3.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stable lengths of segments with plastic hinges (EN 1993-1-1 6.3.5.3, annex BB.3.1)",
        version="1.0.0",
        summary=(
            "Lengths up to which lateral-torsional buckling can be ignored next to a rotated plastic hinge, for "
            "uniform rolled or equivalent welded I-sections: L_stable of 6.3.5.3 (6.68), L_m between lateral "
            "restraints (BB.5), L_k between torsional restraints under constant moment (BB.6) and L_s for moment "
            "gradients (BB.7, BB.8)."
        ),
        keywords=(
            "EN 1993-1-1 6.3.5.3",
            "annex BB.3",
            "stable length Lm",
            "Lk Ls torsional restraint",
            "plastic hinge segment",
            "35 epsilon iz",
            "欧标",
            "稳定长度",
            "塑性设计",
            "侧向支撑间距",
            "扭转约束",
        ),
        inputs=(
            Param("radius_z", "Radius of gyration about the minor axis i_z.", unit="mm", symbol="i_z", **_POS),
            Param("yield_strength", "Yield strength f_y.", unit="MPa", symbol="f_y", **_POS),
            Param("depth", "Overall depth h.", unit="mm", symbol="h", **_POS),
            Param("flange_thickness", "Flange thickness t_f.", unit="mm", symbol="t_f", **_POS),
            Param(
                "design_force",
                "Design compression N_Ed in the member.",
                unit="kN",
                symbol="N_Ed",
                default=0.0,
                default_reason="no axial force",
                hard_min=0.0,
            ),
            Param("area", "Cross-section area A, for L_m.", unit="mm**2", symbol="A", required=False, **_POS),
            Param(
                "plastic_modulus",
                "Plastic modulus W_pl,y, for L_m.",
                unit="mm**3",
                symbol="W_pl,y",
                required=False,
                **_POS,
            ),
            Param(
                "torsion_constant", "Torsion constant I_T, for L_m.", unit="mm**4", symbol="I_T", required=False, **_POS
            ),
            Param(
                "kc",
                "Correction factor k_c of table 6.6 (C_1 = k_c⁻²).",
                symbol="k_c",
                default=1.0,
                default_reason="k_c = 1 for constant moment, the lowest C_1 and so the shortest L_m",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "moment_ratio",
                "ψ = M_Ed,min/M_pl,Rd of the segment, for L_stable of (6.68). Optional.",
                symbol="ψ",
                required=False,
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "cm", "C_m of BB.3.3.1, for L_s with a linear gradient. Optional.", symbol="C_m", required=False, **_POS
            ),
            Param(
                "cn",
                "C_n of BB.3.3.2, for L_s with a non-linear gradient. Optional.",
                symbol="C_n",
                required=False,
                **_POS,
            ),
            Param("plastic_moment", "M_pl,y,Rk, for BB.7.", unit="kN*m", symbol="M_pl,y,Rk", required=False, **_POS),
            Param(
                "reduced_moment",
                "M_N,y,Rk reduced for N_Ed, for BB.7.",
                unit="kN*m",
                symbol="M_N,y,Rk",
                required=False,
                **_POS,
            ),
            Param(
                "restraint_offset",
                "Distance a from the member centroid to the centroid of the restraining members, for BB.7.",
                unit="mm",
                symbol="a",
                default=0.0,
                default_reason="restraint at the member centroid",
                hard_min=0.0,
            ),
            Param(
                "segment_length",
                "Length L of the segment to compare. Optional.",
                unit="m",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus E.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="E = 210000 MPa in EN 1993-1-1 3.2.6",
                **_POS,
            ),
        ),
        outputs=(
            Output("stable_length", "L_stable of (6.68).", "m", "L_stable"),
            Output("lateral_stable_length", "L_m between lateral restraints (BB.5).", "m", "L_m"),
            Output("torsional_stable_length", "L_k between torsional restraints, constant moment (BB.6).", "m", "L_k"),
            Output("gradient_stable_length", "L_s with a moment gradient (BB.7 or BB.8).", "m", "L_s"),
            Output("length_ratio", "L divided by the smaller of L_stable and L_m.", "1"),
            Output("epsilon", "ε = √(235/f_y).", "1", "ε", intermediate=True),
            Output("c1_used", "C_1 = k_c⁻².", "1", "C_1", intermediate=True),
            Output("depth_ratio", "h/t_f.", "1", intermediate=True),
        ),
        formulas=(
            "L_stable = 35εi_z (0.625 ≤ ψ ≤ 1),   (60 − 40ψ)εi_z (−1 ≤ ψ ≤ 0.625)",
            "L_m = 38i_z/√[(1/57.4)(N_Ed/A) + (1/(756C_1²))(W_pl,y²/(A·I_T))(f_y/235)²]",
            "L_k = (5.4 + 600f_y/E)(h/t_f)i_z/√(5.4(f_y/E)(h/t_f)² − 1)",
            "L_s = √C_m·L_k·M_pl,y,Rk/(M_N,y,Rk + aN_Ed)   or   √C_n·L_k",
        ),
        assumptions=(
            "Uniform rolled or equivalent welded I-section, restrained at the hinge as required by 6.3.5.2.",
            "BB.5 is evaluated in N and mm as written in the standard.",
        ),
        limitations=(
            "C_m and C_n are inputs; their expressions in BB.3.3 are not evaluated here.",
            "Haunched and tapered segments (BB.3.2) are not covered.",
            "Rotation capacity of the hinge is not checked; clauses marked B (buildings).",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4503", "mechanical/G-4406", "mechanical/G-3107", "mechanical/G-3104"),
        formula=_formula,
    )
)
