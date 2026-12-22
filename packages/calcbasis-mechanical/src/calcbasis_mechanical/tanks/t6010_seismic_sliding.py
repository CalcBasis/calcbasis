"""mechanical/T-6010 — sliding and foundation overturning of a tank in an earthquake."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import OTHER_EDITIONS, api650, optional_zero, positive
from ._seismic import VERTICAL

CALC_ID = "mechanical/T-6010"


def _formula(v, ctx):
    weight = v["tank_weight"] + v["bottom_weight"] + v["liquid_weight"]
    resistance = v["friction"] * weight * (1.0 - 0.4 * v["vertical_acceleration"])
    result = {
        "sliding_resistance": resistance,
        "utilization": 100.0 * v["base_shear"] / resistance,
        "required_friction": v["base_shear"] * v["friction"] / resistance,
    }
    if v["base_shear"] > resistance * (1.0 + 1e-9):
        ctx.warn("sliding", "Friction alone does not hold the tank in place.")
    if v["slab_moment"] is not None:
        if v["diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the stability ratio needs the diameter.",
                hint="Give diameter together with slab_moment.",
            )
        stability = 0.5 * v["diameter"] * (weight + v["foundation_weight"] + v["soil_weight"]) / v["slab_moment"]
        result["stability_ratio"] = stability
        if stability < 2.0:
            ctx.warn(
                "overturning", "The stability ratio of tank and foundation is below 2.0. Make the foundation heavier."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Seismic sliding and stability ratio of a tank",
        version="1.0.0",
        summary=(
            "Friction that holds a storage tank in place in an earthquake, and the overturning stability ratio of an anchored tank "
            "with its foundation."
        ),
        keywords=(
            "tank sliding earthquake",
            "overturning stability ratio",
            "tank friction base shear",
            "tank foundation overturning",
            "储罐抗滑移",
            "储罐地震滑移",
            "基础抗倾覆 储罐",
        ),
        inputs=(
            positive("base_shear", "Horizontal force at the base, from mechanical/T-6004.", "kN", "V"),
            positive("tank_weight", "Weight of shell and roof.", "kN", "W_T"),
            optional_zero("bottom_weight", "Weight of the tank bottom.", "kN", "W_f", "not counted, on the safe side"),
            positive("liquid_weight", "Weight of the liquid.", "kN", "W_p"),
            positive(
                "friction",
                "Friction between tank bottom and foundation, at most 0.4.",
                None,
                "μ",
                required=False,
                default=0.4,
                default_reason="the largest value that API 650 allows; use less on smooth or lined foundations",
                hard_max=0.4,
            ),
            VERTICAL,
            positive("slab_moment", "Moment on the whole base, from mechanical/T-6004.", "kN*m", "M_s", required=False),
            positive("diameter", "Tank diameter, with slab_moment.", "m", "D", required=False),
            optional_zero("foundation_weight", "Weight of the foundation.", "kN", "W_fd", "not counted"),
            optional_zero("soil_weight", "Weight of the soil above the footing.", "kN", "W_g", "not counted"),
        ),
        outputs=(
            Output("sliding_resistance", "Force that friction can hold.", "kN", "V_s"),
            Output("utilization", "Base shear over friction.", "percent", "η"),
            Output("required_friction", "Friction coefficient that would be just enough.", "1", "μ_req"),
            Output("stability_ratio", "Overturning stability ratio, at least 2 for anchored tanks.", "1", "S_o"),
        ),
        formulas=(
            "V_s = μ·(W_T + W_f + W_p)·(1 − 0.4·A_v), η = V/V_s, μ_req = μ·V/V_s",
            "S_o = 0.5·D·(W_p + W_f + W_T + W_fd + W_g)/M_s",
        ),
        assumptions=("The bottom lies flat on the foundation. Vertical acceleration counts for sliding only.",),
        limitations=(
            OTHER_EDITIONS,
            "Anchored tanks need no check of sliding by the standard. Strongly crowned bottoms and tanks on grillages are outside it.",
        ),
        sources=(
            api650("Appendix E, E.7.6 and E.6.2.3", "Sliding resistance and stability ratio; Annex EC, example 7."),
        ),
        related=("mechanical/T-6004", "mechanical/T-5102", "mechanical/T-6006"),
        formula=_formula,
    )
)
