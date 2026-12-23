"""mechanical/G-7168 — notional load, reduced stiffness and B1-B2 amplification for cold-formed frames, AISI S100-16 C1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, basis_param, s100

CALC_ID = "mechanical/G-7168"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _amplifier(numerator, demand, capacity, what):
    if demand >= capacity:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {what} buckles: {demand:.4g} kN on {capacity:.4g} kN. No result is returned.",
            hint="Use stiffer members or bracing.",
        )
    return max(1.0, numerator / (1.0 - demand / capacity))


def _formula(v, ctx):
    alpha = 1.6 if v["design_basis"] == "ASD" else 1.0
    if v["frame_load"] > v["story_load"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: frame_load is above story_load. No result is returned.",
            hint="story_load is the whole vertical load of the story, leaning columns included.",
        )
    r_m = 1.0 - 0.15 * v["frame_load"] / v["story_load"]
    story = r_m * v["story_height"] * 1e3 * v["story_shear"] / v["story_drift"]
    b2 = _amplifier(1.0, alpha * v["story_load"], story, "the story")

    axial, yield_load = v["axial_nt"] + v["axial_lt"], v["area"] * v["yield_strength"] / 1e3
    ratio = alpha * axial / yield_load
    if ratio >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above the yield load of {yield_load:.4g} kN. No result is returned.",
            hint="Use a larger section.",
        )
    extra = v["extra_notional_load"] == "yes"
    tau = 1.0 if ratio <= 0.5 or extra else 4.0 * ratio * (1.0 - ratio)
    stiffness = 0.90 * tau * E_STEEL * v["second_moment"] * 1e4
    euler = math.pi**2 * stiffness / (v["length_factor"] * v["length"] * 1e3) ** 2 / 1e3
    if v["transverse_load"] == "yes":
        c_m = 1.0
    else:
        c_m = 0.6 - 0.4 * v["moment_ratio"]
    b1 = _amplifier(c_m, alpha * axial, euler, "the member") if axial > 0.0 else 1.0
    notional = alpha * v["level_load"] * (1.0 / 240.0 + (1.0 / 1000.0 if extra else 0.0))
    if b2 > 1.7:
        ctx.warn(
            "large_drift", "B2 is above 1.7. The notional loads then act together with the other lateral loads too."
        )
    if ratio > 0.5 and not extra:
        ctx.warn(
            "tau", "The axial force is above half of the yield load. The frame analysis must use the reduced τ_b too."
        )
    return {
        "moment": b1 * v["moment_nt"] + b2 * v["moment_lt"],
        "axial_force": v["axial_nt"] + b2 * v["axial_lt"],
        "member_amplifier": b1,
        "story_amplifier": b2,
        "notional_load": notional,
        "stiffness_factor": 0.90 * tau,
        "moment_factor": c_m,
        "member_buckling_load": euler,
        "story_buckling_load": story,
        "yield_ratio": ratio,
    }


def _force(name, text, symbol, unit="kN", **extra):
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel frame: notional load, reduced stiffness and second-order B1 and B2 (AISI S100)",
        version="1.0.0",
        summary=(
            "Second-order moment and axial force of a member in a cold-formed steel frame from a first-order analysis, with the "
            "notional load and the reduced stiffness of the direct analysis method."
        ),
        keywords=(
            "cold-formed steel frame direct analysis method",
            "AISI S100 notional load 1/240",
            "cold-formed frame second-order B1 B2",
            "AISI S100 C1.2 amplified first-order analysis",
            "冷弯型钢 框架 二阶效应 直接分析法",
            "冷弯薄壁 框架 假想水平力 1/240",
            "冷弯 刚架 弯矩放大系数 刚度折减 AISI S100",
        ),
        inputs=(
            basis_param(),
            Param(
                "story_load",
                "Vertical load on the whole story, with leaning columns.",
                unit="kN",
                symbol="P_st",
                **_POS,
            ),
            _force("frame_load", "Part of it in columns of moment frames. 0 for braced frames.", "P_mf"),
            Param("story_height", "Height of the story.", unit="m", symbol="H", **_POS),
            Param("story_shear", "Story shear of the first-order analysis.", unit="kN", symbol="F", **_POS),
            Param(
                "story_drift",
                "First-order drift from this story shear, with the reduced stiffness 0.90·τ_b·E·I.",
                unit="mm",
                symbol="Δ_F",
                **_POS,
            ),
            _force("level_load", "Gravity load applied at the level, for its notional load.", "Y"),
            _force("axial_nt", "Compression in the member with the frame held against sway.", "P_nt"),
            _force("axial_lt", "Compression in the member from sway.", "P_lt"),
            _force("moment_nt", "Largest moment in the member with the frame held against sway.", "M_nt", "kN*m"),
            _force("moment_lt", "Largest moment in the member from sway.", "M_lt", "kN*m"),
            Param("second_moment", "Second moment of area in the plane of bending.", unit="cm^4", symbol="I", **_POS),
            Param("area", "Gross area of the section.", unit="mm^2", symbol="A_g", **_POS),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="F_y", hard_min=165.0, hard_max=552.0),
            Param("length", "Length of the member between supports in the plane.", unit="m", symbol="L", **_POS),
            Param(
                "length_factor",
                "Effective length factor without sway.",
                unit="1",
                symbol="K_1",
                hard_min=0.5,
                hard_max=1.0,
                default=1.0,
                default_reason="The value of the standard unless an analysis gives a smaller one.",
            ),
            Param(
                "transverse_load",
                "Load on the member between its ends.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Columns usually carry load at their ends only.",
            ),
            Param(
                "moment_ratio",
                "Smaller over larger end moment, positive for reverse curvature and negative for single curvature.",
                unit="1",
                symbol="r_M",
                hard_min=-1.0,
                hard_max=1.0,
                default=-1.0,
                default_reason="Uniform moment in single curvature, the worst case.",
            ),
            Param(
                "extra_notional_load",
                "Apply 1/1000 more notional load at all levels in place of τ_b below 1.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The reduction τ_b is used.",
            ),
        ),
        outputs=(
            Output("moment", "Second-order moment in the member.", "kN*m", "M"),
            Output("axial_force", "Second-order compression in the member.", "kN", "P"),
            Output("member_amplifier", "Amplifier for the curvature of the member.", "1", "B_1"),
            Output("story_amplifier", "Amplifier for the sway of the story.", "1", "B_2"),
            Output("notional_load", "Notional lateral load at the level.", "kN", "N_i"),
            Output("stiffness_factor", "Factor on E·I in the frame analysis.", "1", "κ"),
            Output("moment_factor", "Factor for the shape of the moment diagram.", "1", "C_m", intermediate=True),
            Output(
                "member_buckling_load", "Buckling load of the member without sway.", "kN", "P_e1", intermediate=True
            ),
            Output("story_buckling_load", "Buckling load of the story.", "kN", "P_es", intermediate=True),
            Output("yield_ratio", "Axial force over the yield load.", "1", "r_y", intermediate=True),
        ),
        formulas=(
            "M = B_1·M_nt + B_2·M_lt, P = P_nt + B_2·P_lt",
            "B_1 = C_m/(1 − α·(P_nt + P_lt)/P_e1) ≥ 1",
            "B_2 = 1/(1 − α·P_st/P_es) ≥ 1",
            "P_es = R_M·H·F/Δ_F, R_M = 1 − 0.15·P_mf/P_st",
            "P_e1 = π²·κ·E·I/(K_1·L)², κ = 0.90·τ_b",
            "τ_b = 1 (r_y ≤ 0.5), 4·r_y·(1 − r_y) (r_y > 0.5), r_y = α·P/(A_g·F_y)",
            "C_m = 0.6 − 0.4·r_M, or 1 with load between the ends",
            "N_i = α·Y/240, with 1/1000 more in place of τ_b",
            "α = 1.0 (LRFD, LSD), 1.6 (ASD)",
        ),
        assumptions=(
            "E = 203 000 MPa. Gravity loads act mainly on vertical columns, walls or frames.",
            "All loads come from the same load combination.",
        ),
        limitations=(
            "The member check then uses an effective length factor of 1, for example in mechanical/G-7128.",
            "The notional loads may be left out of combinations with other lateral loads if B_2 is at most 1.7.",
        ),
        sources=(s100("C1.1.1.2, C1.1.1.3, C1.2.1.1"),),
        related=("mechanical/G-7128", "mechanical/G-7118", "mechanical/G-4302"),
        formula=_formula,
    )
)
