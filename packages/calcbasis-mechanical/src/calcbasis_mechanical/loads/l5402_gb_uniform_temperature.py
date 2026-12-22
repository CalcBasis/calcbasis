"""mechanical/L-5402 — uniform temperature action, GB 50009-2012 9.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_wind_sources import gb50009

CALC_ID = "mechanical/L-5402"


def _formula(v, ctx):
    t_max, t_min = v["max_air_temperature"], v["min_air_temperature"]
    if t_min >= t_max:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the minimum air temperature must be below the maximum.",
            hint="Check the order of T_max and T_min.",
        )
    if v["min_closure_temperature"] > v["max_closure_temperature"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the minimum closure temperature is above the maximum.",
            hint="Check the order of T_0,min and T_0,max.",
        )
    hot, cold = t_max + v["metal_allowance"], t_min - v["metal_allowance"]
    if v["exposure"] == "enclosed":
        inside = (v["indoor_summer_temperature"], v["indoor_winter_temperature"])
        if None in inside:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an enclosed structure needs indoor_summer_temperature and indoor_winter_temperature.",
                hint="Give both, or use exposure exposed for an outdoor structure.",
            )
        hot, cold = (hot + inside[0]) / 2.0, (cold + inside[1]) / 2.0
    rise, drop = hot - v["min_closure_temperature"], cold - v["max_closure_temperature"]
    if rise < 0.0:
        ctx.warn("no_temperature_rise", "The structure never gets warmer than at closure: ΔT_k,rise is negative.")
    if drop > 0.0:
        ctx.warn("no_temperature_drop", "The structure never gets colder than at closure: ΔT_k,drop is positive.")
    return {
        "temperature_rise": rise,
        "temperature_drop": drop,
        "max_structure_temperature": hot,
        "min_structure_temperature": cold,
    }


def _temperature(name: str, text: str, symbol: str, **more) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, hard_min=-80.0, hard_max=100.0, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Uniform temperature action on a structure (GB 50009)",
        version="1.0.0",
        summary=(
            "Characteristic uniform temperature rise and drop of a structure by GB 50009-2012 9.3.1, "
            "ΔT_k = T_s,max − T_0,min and T_s,min − T_0,max, from the basic air temperatures and the range of closure "
            "temperatures, for exposed structures and for structures between indoor and outdoor air."
        ),
        keywords=(
            "GB 50009",
            "uniform temperature action",
            "thermal action",
            "closure temperature",
            "temperature rise",
            "均匀温度作用",
            "合拢温度",
            "基本气温",
            "温升 温降",
        ),  # fmt: skip
        inputs=(
            Param(
                "exposure",
                "exposed: outdoor structure or construction stage, follows the air temperature; enclosed: mean of indoor "
                "and outdoor temperature.",
                kind="choice",
                choices=("exposed", "enclosed"),
            ),
            _temperature("max_air_temperature", "Basic maximum air temperature (appendix E.5).", "T_max"),
            _temperature("min_air_temperature", "Basic minimum air temperature (appendix E.5).", "T_min"),
            _temperature("min_closure_temperature", "Lowest possible temperature at closure.", "T_0,min"),
            _temperature("max_closure_temperature", "Highest possible temperature at closure.", "T_0,max"),
            Param(
                "metal_allowance",
                "Amount added to T_max and taken from T_min for structures that follow air temperature quickly, such as "
                "steel (9.2.2). The code gives no value.",
                unit="delta_degC",
                symbol="ΔT_a",
                hard_min=0.0,
                hard_max=40.0,
                default=0.0,
                default_reason="Concrete and masonry; choose a value for steel.",
            ),
            _temperature("indoor_summer_temperature", "Indoor temperature in summer.", "T_in,s", required=False),
            _temperature("indoor_winter_temperature", "Indoor temperature in winter.", "T_in,w", required=False),
        ),
        outputs=(
            Output("temperature_rise", "Largest temperature rise.", "delta_degC", "ΔT_k,rise"),
            Output("temperature_drop", "Largest temperature drop, negative.", "delta_degC", "ΔT_k,drop"),
            Output("max_structure_temperature", "Highest mean temperature of the structure.", "degC", "T_s,max"),
            Output("min_structure_temperature", "Lowest mean temperature of the structure.", "degC", "T_s,min"),
        ),
        formulas=(
            "exposed: T_s,max = T_max + ΔT_a, T_s,min = T_min − ΔT_a",
            "enclosed: mean of that outdoor value and the indoor temperature",
            "ΔT_k,rise = T_s,max − T_0,min",
            "ΔT_k,drop = T_s,min − T_0,max",
        ),
        assumptions=(
            "One layer of material with similar air conditions on both sides for the enclosed case, the condition the "
            "commentary sets for the simple mean.",
        ),
        limitations=(
            "Solar heating, temperature gradients and process heat are not included; add them to the inputs.",
            "Shrinkage and creep of concrete are separate, or can be entered as an equivalent drop.",
        ),
        sources=(
            gb50009(
                "9.2.1, 9.2.2, 9.3.1, 9.3.2 and commentary, expressions (9.3.1-1) and (9.3.1-2)",
                "Outdoor structures follow the basic air temperature; indoor structures of one layer take the mean of "
                "indoor and outdoor temperature.",
            ),
        ),
        related=("mechanical/L-5405",),
        formula=_formula,
    )
)
