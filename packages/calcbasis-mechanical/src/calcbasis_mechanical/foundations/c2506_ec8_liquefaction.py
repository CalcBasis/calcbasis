"""mechanical/C-2506 — Liquefaction check with blow counts (Eurocode 8)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import en1998
from ._gb import positive
from ._ground import _between as between

CALC_ID = "mechanical/C-2506"
SCOPE = "Follows Eurocode 8 with its recommended values. The National Annex may set others."

_RATIOS = tuple(0.05 + 0.025 * k for k in range(19))
# Figure B.1, blow counts N1(60) at the cyclic stress ratios above for magnitude 7.5; the last two start at 0.10
_CURVES = {
    5.0: (
        4.6,
        7.0,
        9.0,
        11.3,
        13.4,
        15.4,
        17.4,
        19.5,
        21.45,
        23.3,
        24.7,
        25.9,
        26.9,
        27.7,
        28.3,
        28.8,
        29.2,
        29.5,
        29.7,
    ),
    15.0: (5.3, 7.25, 9.25, 11.15, 12.95, 14.8, 16.6, 18.15, 19.2, 20.3, 21.15, 21.95, 22.6, 23.15, 23.55, 23.75, 23.8),
    35.0: (2.35, 4.6, 6.35, 8.15, 10.2, 11.95, 13.5, 15.4, 16.5, 17.5, 18.25, 18.8, 19.2, 19.35, 19.45, 19.6, 19.65),
}
_MAGNITUDES = (5.5, 6.0, 6.5, 7.0, 7.5, 8.0)
_FACTORS = (2.86, 2.20, 1.69, 1.30, 1.0, 0.67)


def _ratio(count, fines):
    def one(curve):
        ratios = _RATIOS[-len(curve) :]
        if count <= curve[0]:
            return ratios[0] * count / curve[0]
        return between(count, curve, ratios)

    return between(fines, tuple(_CURVES), [one(c) for c in _CURVES.values()])


def _formula(v, ctx):
    depth, total, stress, size = v["depth"], v["total_stress"], v["effective_stress"], v["magnitude"]
    if depth > 20.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the simplified method ends at a depth of 20 m.",
            hint="Use a site response analysis below this depth.",
        )
    if stress > total * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the effective stress is above the total stress.",
            hint="Subtract the water pressure from the total stress.",
        )
    count = v["blow_count"] * (0.75 if depth < 3.0 else 1.0)
    normal = count * min(max(math.sqrt(100.0 / stress), 0.5), 2.0) * v["energy_ratio"] / 60.0
    fines = v["fines_content"]
    ground = v["acceleration_ratio"] * v["soil_factor"]
    clay, plastic = v["clay_content"], v["plasticity_index"]
    skip = ground < 0.15 and (
        (clay > 20.0 and plastic > 10.0) or (fines > 35.0 and normal > 20.0) or (fines <= 5.0 and normal > 30.0)
    )
    if skip:
        ctx.warn("not_needed", "EN 1998-5, 4.1.4(8), lets you leave the check out for this soil and this earthquake.")
    shear = 0.65 * ground * total
    scale = between(size, _MAGNITUDES, _FACTORS)
    ratio = _ratio(normal, fines)
    if normal > _CURVES[5.0][-1]:
        ctx.warn("curve_end", "The blow count lies beyond the end of the curves. The last value, 0.5, is used.")
    if ratio > 0.30:
        ctx.warn("dashed_curve", "The curves are dashed in this range, so their values are less certain.")
    strength = ratio * scale * stress
    safety = strength / shear
    need = 1.0 / v["limit_factor"]
    if safety < need * (1.0 - 1e-9) and not skip:
        ctx.warn("susceptible", f"The soil can liquefy: safety factor {safety:.4g}, needed {need:.4g}.")
    return {
        "normalized_blow_count": normal,
        "seismic_shear_stress": shear,
        "stress_ratio": shear / stress,
        "resistance_ratio": ratio * scale,
        "safety_factor": safety,
        "utilization": 100.0 * need / safety,
        "check_needed": 0.0 if skip else 1.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Liquefaction check with blow counts (Eurocode 8)",
        version="1.0.0",
        summary="Safety of sand against liquefaction from SPT blow counts with the charts of EN 1998-5, Annex B, and the simple rules to leave the check out.",
        keywords=(
            "does sand liquefy by Eurocode 8",
            "sand liquefaction Eurocode 8",
            "按欧标判断砂土会不会液化",
            "liquefaction",
            "Eurocode 8 liquefaction",
            "EN 1998-5 Annex B",
            "N1(60)",
            "blow count",
            "seismic shear stress",
            "magnitude correction CM",
            "液化判别",
            "标准贯入",
            "欧标液化判别",
            "地震剪应力",
            "EN 1998-5",
        ),
        inputs=(
            positive("depth", "Depth of the point.", "m", "z"),
            positive(
                "acceleration_ratio",
                "Design ground acceleration on rock a_g as a share of gravity.",
                "1",
                "α",
                hard_max=1.5,
            ),
            Param("soil_factor", "Soil factor S of EN 1998-1.", symbol="S", hard_min=1.0, hard_max=2.0),
            Param("magnitude", "Surface wave magnitude of the earthquake.", symbol="M_s", hard_min=5.5, hard_max=8.0),
            positive("total_stress", "Total vertical stress at this depth.", "kPa", "σ_v"),
            positive("effective_stress", "Effective vertical stress at this depth.", "kPa", "σ_e"),
            positive("blow_count", "Measured SPT blow count.", "1", "N_m"),
            Param("fines_content", "Fines content.", unit="percent", symbol="FC", hard_min=0.0, hard_max=100.0),
            Param(
                "energy_ratio",
                "Energy ratio of the SPT hammer.",
                unit="percent",
                symbol="E_R",
                default=60.0,
                default_reason="the reference value; measure the hammer",
                hard_min=30.0,
                hard_max=100.0,
            ),
            Param(
                "clay_content",
                "Clay content, for the rule to leave the check out.",
                unit="percent",
                symbol="c_l",
                default=0.0,
                default_reason="the rule for clayey sand is then not used",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "plasticity_index",
                "Plasticity index, for the same rule.",
                unit="1",
                symbol="I_p",
                default=0.0,
                default_reason="the rule for clayey sand is then not used",
                hard_min=0.0,
                hard_max=200.0,
            ),
            Param(
                "limit_factor",
                "Largest share of the resistance that the shear stress may use.",
                unit="1",
                symbol="λ",
                default=0.8,
                default_reason="recommended value of EN 1998-5, 4.1.4(11), a safety factor of 1.25",
                hard_min=0.3,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("normalized_blow_count", "Blow count for 100 kPa and 60 % energy.", "1", "N_1"),
            Output("seismic_shear_stress", "Seismic shear stress.", "kPa", "τ_e"),
            Output("stress_ratio", "Shear stress over effective stress.", "1", "r_e"),
            Output(
                "resistance_ratio",
                "Shear stress over effective stress that starts liquefaction in this earthquake.",
                "1",
                "r_c",
            ),
            Output("safety_factor", "Safety factor against liquefaction.", "1", "F_L"),
            Output("utilization", "Shear stress over the allowed one.", "percent", "η"),
            Output("check_needed", "0 when the code lets you leave the check out, else 1.", "1", "C_n"),
        ),
        formulas=(
            "τ_e = 0.65·α·S·σ_v",
            "N_1 = N_m·√(100/σ_e)·E_R/60, root from 0.5 to 2",
            "above 3 m: 0.75·N_m",
            "r_c = C_M·r_7.5(N_1, FC), Figure B.1",
            "F_L = r_c·σ_e/τ_e ≥ 1/λ",
        ),
        assumptions=(
            "The ground is level.",
            "The curves for 5, 15 and 35 % fines are used between these values by straight lines. Below their start a line to zero is used, which is on the safe side.",
            "The factor C_M is linear between the magnitudes of Table B.1.",
        ),
        limitations=(
            SCOPE,
            "The curves were read from Figure B.1 to about 0.2 blows.",
            "Layers deeper than 15 m below the ground may be left out for buildings on shallow foundations (4.1.4(7)).",
        ),
        sources=(
            en1998("4.1.4, Annex B, Figure B.1, Table B.1", "Shear stress, corrections, curves and magnitude factors."),
        ),
        related=(
            "mechanical/C-2505",
            "mechanical/L-8008",
            "mechanical/C-2502",
            "mechanical/C-2510",
        ),
        formula=_formula,
    )
)
