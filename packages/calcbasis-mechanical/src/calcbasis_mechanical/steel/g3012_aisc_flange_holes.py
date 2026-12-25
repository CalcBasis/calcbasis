"""mechanical/G-3012 — flexural strength of beams with holes in the tension flange, AISC 360 section F13.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3012"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_F13 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter F, section F13.1 "
    "(strength reductions for members with bolt holes in the tension flange)",
    publisher="AISC",
    license_status="method_cited",
    note="For standard and oversized bolt holes, and slots parallel to the load. If F_u·A_fn ≥ Y_t·F_y·A_fg "
    "the limit state of tensile rupture does not apply. Otherwise the nominal flexural strength at the "
    "holes is limited to M_n = F_u·A_fn/A_fg·S_x. Y_t = 1.0 for F_y/F_u ≤ 0.8 and 1.1 otherwise. φ_b = "
    "0.90, Ω_b = 1.67. Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 "
    "(August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def _formula(v, ctx):
    fy, fu, gross, net = v["yield_strength"], v["tensile_strength"], v["gross_flange_area"], v["net_flange_area"]
    yt = 1.0 if fy / fu <= 0.8 + 1e-9 else 1.1
    ratio = fu * net / (yt * fy * gross)
    out = {"rupture_ratio": ratio, "hole_factor": yt}
    if ratio < 1.0:
        nominal = fu * net / gross * v["section_modulus_x"] / 1.0e6
        out["nominal_strength"] = nominal
        out["available_strength"] = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
        ctx.warn(
            "tensile_rupture_applies",
            "The holes weaken the tension flange enough that tensile rupture limits the flexural strength at "
            "this section; compare it with the strength from the other limit states and use the smaller.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Beams with holes in the tension flange (AISC 360 F13.1)",
        version="1.1.0",
        summary=(
            "Checks whether bolt holes in the tension flange of a beam limit its flexural strength, by AISC 360 "
            "section F13.1. If the net flange can develop the yield force of the gross flange the holes are "
            "ignored. If it cannot, the strength at the holes is capped at F_u·A_fn/A_fg·S_x."
        ),
        keywords=(
            "AISC 360",
            "F13.1",
            "holes in tension flange",
            "bolt holes",
            "net flange area",
            "tensile rupture",
            "flexural strength reduction",
            "LRFD",
            "ASD",
            "美标",
            "受拉翼缘开孔",
            "螺栓孔",
            "净截面",
            "受弯承载力折减",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                **_POS,
            ),
            Param(
                "tensile_strength",
                "Specified minimum tensile strength. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_u",
                **_POS,
            ),
            Param("gross_flange_area", "Gross area of the tension flange.", unit="mm**2", symbol="A_fg", **_POS),
            Param(
                "net_flange_area",
                "Net area of the tension flange at the holes, with the hole allowance of section B4.3b.",
                unit="mm**2",
                symbol="A_fn",
                **_POS,
            ),
            Param(
                "section_modulus_x",
                "Minimum elastic section modulus about the axis of bending.",
                unit="mm**3",
                symbol="S_x",
                **_POS,
            ),
            Param(
                "design_basis",
                "LRFD: φ_b·M_n, to compare with factored loads. ASD: M_n/Ω_b, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
        ),
        outputs=(
            Output(
                "rupture_ratio",
                "F_u·A_fn/(Y_t·F_y·A_fg). At 1.0 or more the holes do not limit the strength.",
                "1",
            ),
            Output(
                "available_strength",
                "φ_b·M_n or M_n/Ω_b for tensile rupture at the holes (only when the ratio is below 1.0).",
                "kN*m",
                "M_c",
            ),
            Output("nominal_strength", "F_u·A_fn/A_fg·S_x (only when the ratio is below 1.0).", "kN*m", "M_n"),
            Output("hole_factor", "Y_t: 1.0 for F_y/F_u ≤ 0.8, otherwise 1.1.", "1", "Y_t", intermediate=True),
        ),
        formulas=(
            "F_u·A_fn ≥ Y_t·F_y·A_fg: tensile rupture does not apply",
            "otherwise: M_n = F_u·A_fn/A_fg·S_x",
            "Y_t = 1.0 for F_y/F_u ≤ 0.8,   1.1 otherwise",
            "φ_b = 0.90 (LRFD),   Ω_b = 1.67 (ASD)",
        ),
        assumptions=("The holes are in the tension flange only and the net area is taken at the critical section.",),
        limitations=(
            "The other limit states of chapter F (yielding, lateral-torsional and local buckling) are checked "
            "separately; the smallest strength governs.",
            "Section F13.1 covers standard and oversized holes and slots parallel to the load; slots across "
            "the load are outside it. Holes in the web and block shear at connections are not covered.",
        ),
        sources=(AISC_F13,),
        related=("mechanical/G-3001", "mechanical/G-3102"),
        formula=_formula,
    )
)
