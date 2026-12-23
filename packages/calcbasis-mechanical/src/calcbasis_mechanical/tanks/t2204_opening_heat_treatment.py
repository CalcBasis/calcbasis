"""mechanical/T-2204 — stress relief of shell openings (API 650, 5.7.4)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-2204"
HOLDING = ((480.0, 20.0), (510.0, 10.0), (540.0, 4.0), (570.0, 2.0), (600.0, 1.0))  # °C, hours for each 25 mm
LIMIT = {"I_to_IIIA": 25.0, "IV_to_VI": 13.0}  # mm


def _formula(v, ctx):
    t, size, group = v["shell_thickness"], v["nominal_size"], v["material_group"]
    if v["flush_type"] == "yes":
        needed, limit = True, 0.0
    else:
        limit = LIMIT[group]
        smallest = 12.0 if group == "I_to_IIIA" else 2.0
        big_enough = size >= smallest if group == "I_to_IIIA" else size > smallest
        needed = big_enough and t > limit * (1.0 + 1e-9)
    result = {"required": 1.0 if needed else 0.0, "thickness_limit": limit}
    if not needed:
        return result
    warm = v["temperature"]
    if warm >= 600.0:
        rate = 1.0
    else:
        ctx.warn(
            "low_temperature",
            "Below 600 °C the purchaser has to agree, and a metallurgist should review the treatment.",
        )
        if v["quenched_and_tempered"] == "yes" and warm < 540.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: API 650 does not allow such a low temperature for A 537 Class 2.",
                hint="Use at least 540 °C, and stay below the tempering temperature of the plate.",
            )
        for (low, slow), (high, fast) in zip(HOLDING, HOLDING[1:], strict=False):
            if low <= warm <= high:
                rate = slow + (fast - slow) * (warm - low) / (high - low)
                break
    if v["quenched_and_tempered"] == "yes":
        ctx.warn("tempering_limit", "Stay below the tempering temperature of the quenched and tempered plate.")
    return result | {"holding_rate": rate, "holding_time": rate * t / 25.0}


register(
    Calculation(
        id=CALC_ID,
        name="API 650 stress relief of shell openings",
        version="1.0.0",
        summary="Tells whether a nozzle, manhole or cleanout in a tank shell has to be heat-treated before it goes into the tank, and how long to hold the temperature, by API 650, 5.7.4.",
        keywords=(
            "API 650 5.7.4 stress relief",
            "tank nozzle PWHT",
            "shell opening heat treatment",
            "flush-type cleanout stress relief",
            "holding time PWHT tank",
            "储罐开孔热处理",
            "清扫孔消除应力热处理",
            "罐壁开孔焊后热处理",
        ),
        inputs=(
            Param(
                "flush_type",
                "Flush-type cleanout or flush-type shell connection.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="an ordinary nozzle or manhole",
            ),
            Param(
                "material_group",
                "Material group of the shell plate: I, II, III and IIIA, or IV, IVA, V and VI.",
                kind="choice",
                choices=tuple(LIMIT),
            ),
            positive("nominal_size", "Nominal pipe size of the opening, NPS (inches).", None, "NPS", hard_max=144.0),
            positive(
                "shell_thickness", "Thickness of the shell plate or thickened insert plate.", "mm", "t", hard_max=45.0
            ),
            Param(
                "temperature",
                "Metal temperature during the treatment.",
                unit="degC",
                symbol="θ",
                default=600.0,
                default_reason="the lower end of the normal range",
                hard_min=480.0,
                hard_max=650.0,
            ),
            Param(
                "quenched_and_tempered",
                "Quenched and tempered plate such as A 537 Class 2.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="rolled or normalized plate",
            ),
        ),
        outputs=(
            Output("required", "1 = stress relief is needed, 0 = not needed.", "1", "i"),
            Output("thickness_limit", "Plate thickness above which it is needed.", "mm", "t_lim"),
            Output("holding_rate", "Holding time for each 25 mm of thickness.", "hour", "τ_25"),
            Output("holding_time", "Holding time for this plate.", "hour", "τ"),
        ),
        formulas=(
            "Flush-type: always needed. Groups I to IIIA: NPS ≥ 12 and t > 25 mm. Groups IV to VI: NPS > 2 and t > 13 mm",
            "τ = τ_25·t/25 mm",
            "τ_25 = 1 h at 600 to 650 °C, 2 h at 570 °C, 4 h at 540 °C, 10 h at 510 °C, 20 h at 480 °C, straight lines between",
        ),
        assumptions=(
            "In groups IV to VI the rule counts openings that need reinforcement, which are those above NPS 2.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Stainless steel tanks (Appendix S) need no stress relief of openings; low design stresses (Appendix A) only if specified.",
            "The opening is welded into its plate in the shop and treated as one piece. Weld examination comes afterwards (5.7.4.4).",
            "Heating and cooling rates are not given in 5.7.4.",
        ),
        sources=(api650("5.7.2.1 and 5.7.4", "When stress relief is needed, temperatures and holding times."),),
        related=("mechanical/T-2203", "mechanical/T-2201", "mechanical/T-7009"),
        formula=_formula,
    )
)
