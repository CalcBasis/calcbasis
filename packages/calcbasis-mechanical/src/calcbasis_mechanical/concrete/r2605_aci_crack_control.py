"""mechanical/R-2605 — Crack control by spreading the bars of a beam (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._aci import (
    FT,
    FY,
    INCH,
    KIP_INCH,
    PSI,
    SCOPE_CODES,
    aci318,
    check_depth,
    check_range,
)
from ._beam import (
    need_together,
)

CALC_ID = "mechanical/R-2605"
LIMITS = {"interior": 175.0, "exterior": 145.0}  # kips/in


def _formula(v, ctx):
    fy, h, d, b = v["yield_strength"], v["height"], v["effective_depth"], v["width"]
    check_range("aci318_95", 30.0, fy, CALC_ID)
    check_depth(d, h, CALC_ID)
    cover, count = v["bar_cover"], v["bars"]
    if cover > (h - d) * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_cover must not be above height less effective_depth.",
            hint="It ends at the centre of the bar closest to the tension face.",
        )
    given = need_together(
        CALC_ID,
        "Give moment and steel_area together, or leave both out for 60 % of the yield strength.",
        moment=v["moment"],
        steel_area=v["steel_area"],
    )
    if given:
        stress = v["moment"] * 1e6 / (v["steel_area"] * v["arm_factor"] * d)
        if stress > fy:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the bars would yield under the service moment.",
                hint="Give the moment without load factors, in kN·m.",
            )
    else:
        stress = 0.6 * fy
    around = 2.0 * (h - d) * b
    z = stress * (cover * around / count) ** (1.0 / 3.0)
    limit = LIMITS[v["exposure"]] * KIP_INCH
    use = 100.0 * z / limit
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("bars_too_coarse", "z is above its limit. Use more and thinner bars.")
    if fy <= 40000.0 * PSI * (1.0 + 1e-9):
        ctx.warn("not_required", "The check is only required for bars above 40000 psi (276 MPa).")
    result = {
        "utilization": use,
        "z_factor": z,
        "z_limit": limit,
        "service_stress": stress,
        "area_per_bar": around / count,
        "needed_bars": float(math.ceil(cover * around / (limit / stress) ** 3 - 1e-9)),
    }
    if d > 36.0 * INCH * (1.0 + 1e-9):
        result["skin_steel"] = 0.012 * (d / INCH - 30.0) * INCH**2 / (FT / 1000.0)
        result["skin_spacing"] = min(d / 6.0, 12.0 * INCH)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crack control by spreading the bars of a beam (ACI 318-95)",
        version="1.0.0",
        summary="The factor z of ACI 318-95, 10.6.4, from the stress and layout of the bars in a beam, its limit inside and outside, the number of bars that meets it, and the skin steel of deep webs.",
        keywords=(
            "crack control",
            "distribution of reinforcement",
            "z factor",
            "crack width",
            "bar spacing",
            "skin reinforcement",
            "service stress",
            "ACI 318",
            "裂缝控制",
            "钢筋分布",
            "美标裂缝",
            "腰筋",
            "受拉钢筋应力",
        ),
        inputs=(
            positive("width", "Width of the beam at the tension bars.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "Effective depth, to the centroid of all tension bars.", "mm", "d"),
            positive("bar_cover", "From the tension face to the centre of the closest bar.", "mm", "d_c"),
            Param(
                "bars",
                "Number of tension bars. With different bars, the total area over the area of the largest bar.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
            ),
            FY,
            Param("exposure", "Where the beam is.", kind="choice", choices=("interior", "exterior")),
            positive(
                "moment",
                "Bending moment under the service loads. Leave it out to take 60 % of the yield strength.",
                "kN*m",
                "M",
                False,
            ),
            positive("steel_area", "Area of the tension bars, together with moment.", "mm**2", "A_s", False),
            Param(
                "arm_factor",
                "Lever arm of the inner forces over the effective depth.",
                unit="1",
                symbol="j",
                default=0.87,
                default_reason="close to the cracked section of common beams",
                hard_min=0.6,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "z over its limit.", "percent", "η"),
            Output("z_factor", "Factor z.", "kN/m", "z"),
            Output("z_limit", "Largest z.", "kN/m", "z_max"),
            Output("service_stress", "Stress of the bars under the service loads.", "MPa", "f_s"),
            Output("area_per_bar", "Concrete in tension around one bar.", "mm**2", "A"),
            Output("needed_bars", "Number of bars that meets the limit with the same layout.", "1", "n_r"),
            Output(
                "skin_steel", "Steel per metre of height at each side face. Only for d above 36 in.", "mm**2/m", "A_sk"
            ),
            Output("skin_spacing", "Largest spacing of this steel.", "mm", "s_k"),
        ),
        formulas=(
            "z = f_s·∛(d_c·A)",
            "A = 2·(h − d)·b/n",
            "f_s = M/(A_s·j·d), or 0.6·f_yk",
            "z_max = 175 kips/in inside, 145 kips/in outside",
            "n_r = d_c·2·(h − d)·b·(f_s/z_max)³, rounded up",
            "A_sk = 0.012·(d − 30) in in²/ft with d in inches",
            "s_k = d/6 ≤ 12 in",
        ),
        assumptions=("The tension zone around the bars has the full width b and the same centroid as the bars.",),
        limitations=(
            SCOPE_CODES,
            "For beams and one-way slabs of buildings. Not for very aggressive places or watertight tanks (10.6.5).",
            "z is not a crack width. The number of bars is found for the same cover and effective depth.",
        ),
        sources=(aci318("10.6", "Distribution of the bars."),),
        related=(
            "mechanical/R-2601",
            "mechanical/R-2509",
            "mechanical/R-2705",
        ),
        formula=_formula,
    )
)
