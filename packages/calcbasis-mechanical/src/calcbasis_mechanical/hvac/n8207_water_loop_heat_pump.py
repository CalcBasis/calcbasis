"""mechanical/N-8207 — heating and heat rejection of a water loop heat pump system."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MEASURES_LOOP, missing

CALC_ID = "mechanical/N-8207"


def _formula(v, ctx):
    heating, interior = v["heating_load"], v["interior_load"]
    estimate = v["method"] == "estimate"
    cop, eer = v["heat_pump_cop"], v["heat_pump_eer"]
    if estimate:
        heating_power, cooling_power = 0.25 * heating, 0.3 * interior
    else:
        if cop is None:
            raise missing(CALC_ID, "the heat pump is not described.", "Give heat_pump_cop, or use the estimate.")
        if interior > 0.0 and eer is None:
            raise missing(CALC_ID, "the interior units are not described.", "Give heat_pump_eer for them.")
        heating_power = heating / cop
        cooling_power = 0.0 if interior <= 0.0 else interior / eer
    if interior > 0.0:
        loop = 0.75 * heating - 1.3 * interior if estimate else heating - (interior + cooling_power + heating_power)
    else:
        loop = 0.75 * heating if estimate else heating - heating_power
    out = {
        "loop_heat": loop,
        "extracted": heating - heating_power,
        "rejected_in_winter": interior + cooling_power,
        "heating_power": heating_power,
        "cooling_power": cooling_power,
        "loop_range": v["loop_temperature_high"] - v["loop_temperature_low"],
        "share_of_load": loop / heating,
    }
    summer, summer_eer = v["summer_load"], v["summer_eer"]
    if (summer is None) != (summer_eer is None):
        raise missing(CALC_ID, "the summer is half given.", "Give summer_load and summer_eer together.")
    if summer is not None:
        out["summer_rejection"] = summer * (1.0 + 1.0 / summer_eer)
    if v["loop_flow"] is not None:
        out["winter_change"] = loop / (1.163 * v["loop_flow"])
        if summer is not None:
            out["summer_change"] = out["summer_rejection"] / (1.163 * v["loop_flow"])
    if loop <= 0.0:
        ctx.warn("no_boiler", "The interior zones heat the loop by themselves. No heating of the loop is needed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water loop heat pump: heat that the loop needs in winter and gives off in summer",
        version="1.0.0",
        summary=(
            "Heat that the loop of a water loop heat pump system needs in winter, with and without interior zones "
            "that cool at the same time, by the formulas of the technical measures or by their estimate, and the "
            "heat that the loop has to give off in summer."
        ),
        keywords=(
            "water loop heat pump",
            "loop heating",
            "interior zone cooling",
            "boiler of a water loop",
            "heat rejection cooling tower",
            "WLHP",
            "水环热泵",
            "水环热泵加热量",
            "内区冷负荷",
            "辅助加热",
            "循环水排热量",
            "水环路",
        ),
        inputs=(
            Param(
                "method",
                "formula: the heat pumps are counted with their input power, formulas 5.13.6-1 and 5.13.6-3. estimate: the shares of formulas 5.13.6-2 and 5.13.6-4 are used.",
                kind="choice",
                choices=("formula", "estimate"),
                default="formula",
                default_reason="the full formulas of clause 5.13.6",
            ),
            Param(
                "heating_load",
                "Winter design heating load of the rooms or zones that heat, with the envelope and the fresh air.",
                unit="kW",
                symbol="Q_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "interior_load",
                "Winter cooling load of the interior zones that cool at the same time.",
                unit="kW",
                symbol="Q_L",
                hard_min=0.0,
                default=0.0,
                default_reason="no interior zone that cools in winter",
            ),
            Param(
                "heat_pump_cop",
                "Coefficient of performance of the heat pump units when they heat.",
                symbol="COP",
                hard_min=0.1,
                hard_max=30.0,
                required=False,
            ),
            Param(
                "heat_pump_eer",
                "Energy efficiency ratio of the interior units when they cool.",
                symbol="EER",
                hard_min=0.1,
                hard_max=30.0,
                required=False,
            ),
            Param(
                "summer_load",
                "Cooling load of the whole building in summer, for the heat that the loop gives off.",
                unit="kW",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "summer_eer",
                "Energy efficiency ratio of the units in summer.",
                symbol="EER_s",
                hard_min=0.1,
                hard_max=30.0,
                required=False,
            ),
            Param(
                "loop_temperature_low",
                "Lowest temperature that the loop may reach, from the maker of the units.",
                unit="degC",
                symbol="t_wl",
                hard_min=5.0,
                hard_max=30.0,
                default=15.0,
                default_reason="usual lower end of the range that clause 5.13.1 points to",
            ),
            Param(
                "loop_temperature_high",
                "Highest temperature that the loop may reach.",
                unit="degC",
                symbol="t_wh",
                hard_min=20.0,
                hard_max=45.0,
                default=35.0,
                default_reason="usual upper end of the range that clause 5.13.1 points to",
            ),
            Param(
                "loop_flow",
                "Water in the loop, for the temperature it changes by.",
                unit="m**3/h",
                symbol="V_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("loop_heat", "Heat that the loop needs in winter.", "kW", "Q"),
            Output("extracted", "Heat that the heating units take out of the loop.", "kW", "Q_ex"),
            Output("rejected_in_winter", "Heat that the interior units put into the loop in winter.", "kW", "Q_in"),
            Output("heating_power", "Input power of the units that heat.", "kW", "N_r"),
            Output("cooling_power", "Input power of the interior units.", "kW", "N_L"),
            Output("summer_rejection", "Heat that the loop gives off in summer.", "kW", "Q_rej"),
            Output("winter_change", "Temperature change of the loop at the winter heat.", "delta_degC", "Δt_w"),
            Output("summer_change", "Temperature change of the loop at the summer heat.", "delta_degC", "Δt_s"),
            Output("loop_range", "Range that the loop may work in.", "delta_degC", "Δt_a"),
            Output("share_of_load", "Loop heat over the heating load.", "1", "s_q"),
        ),
        formulas=(
            "N_r = Q_r/COP, or 0.25·Q_r in the estimate",
            "N_L = Q_L/EER, or 0.3·Q_L in the estimate",
            "Q_ex = Q_r − N_r, Q_in = Q_L + N_L",
            "Without interior zones: Q = Q_r − N_r, or Q = 0.75·Q_r",
            "With interior zones: Q = Q_r − (Q_L + N_L + N_r), or Q = 0.75·Q_r − 1.3·Q_L",
            "Q_rej = Q_s·(1 + 1/EER_s)",
            "Δt = Q/(1.163·V_w)",
            "Δt_a = t_wh − t_wl",
        ),
        assumptions=(
            (
                "The heat pump units take their heat from the loop and give it back with their input power, so the "
                "loop sees the load less the power when they heat and the load plus the power when they cool."
            ),
            "All units work at the same time at their design load.",
            "Water with 4.187 kJ/(kg·K) and 1000 kg/m³, so 1.163 kW per m³/h and kelvin.",
        ),
        limitations=(
            (
                "The formulas come from clause 5.13.6 of the technical measures. The estimate takes COP 4 and EER "
                "3.33, which is what its shares 0.25 and 0.3 mean; check them against the units that are chosen."
            ),
            (
                "A loop heat that comes out at or below zero means that the interior zones heat the loop by "
                "themselves. A boiler is then not needed, but the loop may have to give off heat even in winter."
            ),
            (
                "The range of the loop temperature is set by the units. Clause 5.13.1 points to a table of the maker, "
                "which was not read here; the defaults are the usual ends of that range and have to be checked."
            ),
            (
                "Storage in the loop, the heat of the pump and the losses of the pipes are not counted. They work in "
                "favour of the loop in winter."
            ),
            (
                "For the tower that gives off the summer heat use the cooling tower calculations, such as "
                "mechanical/N-9001."
            ),
        ),
        sources=(MEASURES_LOOP,),
        related=(
            "mechanical/N-8205",
            "mechanical/N-9001",
            "mechanical/N-2206",
        ),
        formula=_formula,
    )
)
