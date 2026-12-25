"""mechanical/G-4004 — rupture of flanges with holes under axial force and flexure, AISC 360 section H4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4004"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_H4 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter H, section H4, with "
    "sections D2(b) and F13.1",
    publisher="AISC",
    license_status="method_cited",
    section="H4, equation H4-1; D2(b); F13.1, equation F13-1",
    note="At bolt holes in a flange in tension under axial force and major-axis flexure, P_r/P_c + M_rx/M_cx "
    "≤ 1.0, each flange checked separately; P_r positive in tension, M_rx positive for tension in the "
    "flange checked. P_c = φ_t·F_u·A_e (φ_t = 0.75) or F_u·A_e/Ω_t (Ω_t = 2.00), tensile rupture of the "
    "net section by D2(b). M_cx from F13.1: if F_u·A_fn < Y_t·F_y·A_fg, M_n = F_u·A_fn/A_fg·S_x, "
    "otherwise the plastic moment M_p without holes; Y_t = 1.0 for F_y/F_u ≤ 0.8, else 1.1; φ_b = 0.90, "
    "Ω_b = 1.67. Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 "
    "(August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def _formula(v, ctx):
    fy, fu = v["yield_strength"], v["tensile_strength"]
    lrfd = v["design_basis"] == "LRFD"
    pn = fu * v["effective_net_area"] / 1000.0
    pc = 0.75 * pn if lrfd else pn / 2.00
    yt = 1.0 if fy / fu <= 0.8 + 1e-9 else 1.1
    gross, net = v["gross_flange_area"], v["net_flange_area"]
    rupture = fu * net < yt * fy * gross
    if rupture:
        mn = fu * net / gross * v["section_modulus"] / 1.0e6
    else:
        mn = fy * v["plastic_modulus"] / 1.0e6
    mc = 0.90 * mn if lrfd else mn / 1.67
    axial_ratio = v["required_axial"] / pc
    moment_ratio = v["required_moment"] / mc
    ratio = axial_ratio + moment_ratio
    if ratio > 1.0:
        ctx.warn(
            "strength_exceeded",
            f"P_r/P_c + M_rx/M_cx = {ratio:.3f} exceeds 1.0: the flange ruptures at the bolt holes.",
        )
    if ratio <= 0.0:
        ctx.warn(
            "flange_not_in_tension",
            "The combined ratio is not positive, so this flange is not in net tension at the holes; check the "
            "other flange.",
        )
    return {
        "interaction_ratio": ratio,
        "axial_ratio": axial_ratio,
        "moment_ratio": moment_ratio,
        "axial_capacity": pc,
        "flexural_capacity": mc,
        "nominal_axial": pn,
        "nominal_moment": mn,
        "hole_factor": yt,
        "rupture_applies": 1.0 if rupture else 0.0,
    }


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **_POS, **k)


register(
    Calculation(
        id=CALC_ID,
        name="Rupture of flanges with holes under axial force and bending (AISC 360 H4)",
        version="1.1.0",
        summary=(
            "Checks tensile rupture of a flange at bolt holes under combined axial force and major-axis bending "
            "by AISC 360 section H4: P_r/P_c + M_rx/M_cx ≤ 1.0. P_c is the net-section rupture strength of D2(b) "
            "and M_cx comes from F13.1, or is the plastic moment when rupture in flexure does not apply. Each "
            "flange is checked separately."
        ),
        keywords=(
            "AISC 360",
            "H4",
            "flange rupture",
            "bolt holes in flange",
            "axial and flexure",
            "net section",
            "F13.1",
            "LRFD",
            "ASD",
            "美标",
            "翼缘开孔",
            "受拉断裂",
            "拉弯",
            "螺栓孔",
        ),
        inputs=(
            Param(
                "required_axial",
                "Required axial force at the holes, positive in tension and negative in compression (P_u for "
                "LRFD, P_a for ASD).",
                unit="kN",
                symbol="P_r",
            ),
            Param(
                "required_moment",
                "Required major-axis moment at the holes, positive when it puts the flange being checked in "
                "tension and negative when it compresses it.",
                unit="kN*m",
                symbol="M_rx",
            ),
            _p("yield_strength", "Specified minimum yield stress. No default: it depends on the steel.", "MPa", "F_y"),
            _p(
                "tensile_strength",
                "Specified minimum tensile strength. No default: it depends on the steel.",
                "MPa",
                "F_u",
            ),
            _p("effective_net_area", "Effective net area of the member at the holes (section D3).", "mm**2", "A_e"),
            _p("gross_flange_area", "Gross area of the tension flange (B4.3a).", "mm**2", "A_fg"),
            _p("net_flange_area", "Net area of the tension flange (B4.3b).", "mm**2", "A_fn"),
            _p("section_modulus", "Minimum elastic section modulus about the x axis.", "mm**3", "S_x"),
            _p("plastic_modulus", "Plastic section modulus about the x axis, holes not deducted.", "mm**3", "Z_x"),
            Param(
                "design_basis",
                "LRFD: design strengths, to compare with factored loads. ASD: allowable strengths, to compare "
                "with service loads. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
        ),
        outputs=(
            Output("interaction_ratio", "P_r/P_c + M_rx/M_cx; at most 1.0.", "1"),
            Output("axial_ratio", "P_r/P_c.", "1", intermediate=True),
            Output("moment_ratio", "M_rx/M_cx.", "1", intermediate=True),
            Output("axial_capacity", "P_c, available tensile rupture strength.", "kN", "P_c"),
            Output("flexural_capacity", "M_cx, available flexural strength at the holes.", "kN*m", "M_cx"),
            Output("nominal_axial", "P_n = F_u·A_e.", "kN", "P_n", intermediate=True),
            Output(
                "nominal_moment",
                "M_n from F13-1, or M_p when rupture does not apply.",
                "kN*m",
                "M_n",
                intermediate=True,
            ),
            Output("hole_factor", "Y_t.", "1", "Y_t", intermediate=True),
            Output("rupture_applies", "1 when F_u·A_fn < Y_t·F_y·A_fg, otherwise 0.", "1", intermediate=True),
        ),
        formulas=(
            "P_r/P_c + M_rx/M_cx ≤ 1.0",
            "P_c = 0.75·F_u·A_e (LRFD) or F_u·A_e/2.00 (ASD)",
            "F_u·A_fn < Y_t·F_y·A_fg: M_n = F_u·A_fn/A_fg·S_x",
            "otherwise: M_n = M_p = F_y·Z_x",
            "Y_t = 1.0 for F_y/F_u ≤ 0.8, otherwise 1.1",
            "M_cx = 0.90·M_n (LRFD) or M_n/1.67 (ASD)",
        ),
        assumptions=(
            "M_p is taken as F_y·Z_x of the section without holes.",
            "A_e is found separately, for example with the shear lag factor of table D3.1.",
        ),
        limitations=(
            "Only the rupture limit state at the holes; the member still needs the checks of section H1.",
            "Minor-axis bending is not part of H4.",
            "F13.1 covers standard and oversized bolt holes and slots parallel to the load; slots across the "
            "load are outside it.",
        ),
        sources=(AISC_H4,),
        related=("mechanical/G-3012", "mechanical/G-4001"),
        formula=_formula,
    )
)
