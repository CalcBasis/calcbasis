"""mechanical/D-2101 — split of the temperature difference between the effects of an evaporator."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import NPTEL_EVAPORATOR_DESIGN, positive, scope_error

CALC_ID = "mechanical/D-2101"

EFFECTS = (1, 2, 3, 4, 5)


def _formula(v, ctx):
    coefficients = [v[f"coefficient_{i}"] for i in EFFECTS]
    count = sum(u is not None for u in coefficients)
    if any(u is None for u in coefficients[:count]):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a coefficient is missing between two effects.",
            hint="Number the effects from 1 without a gap, starting where the live steam enters.",
        )
    if any(v[f"boiling_point_rise_{i}"] > 0.0 for i in EFFECTS[count:]):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a boiling point rise is given for an effect without a coefficient.",
            hint="Give the coefficient of that effect too, or leave its rise out.",
        )
    rises = [v[f"boiling_point_rise_{i}"] for i in EFFECTS[:count]]
    overall = v["steam_temperature"] - v["condenser_temperature"]
    useful = overall - sum(rises)
    if useful <= 0.0:
        raise scope_error(
            CALC_ID,
            f"the boiling point rises ({sum(rises):.4g} °C) use up the whole difference ({overall:.4g} °C).",
            "Take fewer effects, hotter steam or a deeper vacuum.",
        )
    resistance = sum(1.0 / u for u in coefficients[:count])
    out = {"overall_difference": overall, "useful_difference": useful, "effects": count}
    heating = v["steam_temperature"]
    for i in EFFECTS[:count]:
        difference = useful / coefficients[i - 1] / resistance
        solution = heating - difference
        heating = solution - rises[i - 1]
        out[f"difference_{i}"] = difference
        out[f"solution_temperature_{i}"] = solution
        out[f"vapor_temperature_{i}"] = heating
    out["heat_flux"] = useful / resistance / 1000.0
    if min(useful / u / resistance for u in coefficients[:count]) < 5.0:
        ctx.warn("small_difference", "An effect has less than 5 °C: the heating surface becomes very large.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperatures in a multiple effect evaporator",
        version="1.0.0",
        summary=(
            "Useful temperature difference of a multiple effect evaporator and its split between up to five "
            "effects of equal area, with the boiling and vapour temperature of each. The starting point of the "
            "full calculation."
        ),
        keywords=(
            "multiple effect evaporator",
            "temperature distribution effects",
            "effective temperature difference",
            "triple effect evaporator",
            "double effect evaporator",
            "equal area effects",
            "多效蒸发",
            "有效温差",
            "温差分配",
            "三效蒸发",
            "双效蒸发",
            "各效温度",
        ),
        inputs=(
            Param(
                "steam_temperature",
                "Temperature of the saturated live steam in the first effect.",
                unit="degC",
                symbol="t_S",
                hard_min=0.0,
                hard_max=350.0,
            ),
            Param(
                "condenser_temperature",
                "Boiling temperature of water at the pressure of the last effect.",
                unit="degC",
                symbol="t_C",
                hard_min=0.0,
                hard_max=340.0,
            ),
            positive(
                "coefficient_1",
                "Overall heat transfer coefficient of effect 1, counted from the live steam.",
                "W/(m**2*K)",
                "U_1",
            ),
            positive(
                "coefficient_2",
                "Overall heat transfer coefficient of effect 2, counted from the live steam.",
                "W/(m**2*K)",
                "U_2",
                required=False,
            ),
            positive(
                "coefficient_3",
                "Overall heat transfer coefficient of effect 3, counted from the live steam.",
                "W/(m**2*K)",
                "U_3",
                required=False,
            ),
            positive(
                "coefficient_4",
                "Overall heat transfer coefficient of effect 4, counted from the live steam.",
                "W/(m**2*K)",
                "U_4",
                required=False,
            ),
            positive(
                "coefficient_5",
                "Overall heat transfer coefficient of effect 5, counted from the live steam.",
                "W/(m**2*K)",
                "U_5",
                required=False,
            ),
            Param(
                "boiling_point_rise_1",
                "Boiling point rise in effect 1.",
                unit="delta_degC",
                symbol="b_1",
                required=False,
                default=0.0,
                default_reason="a dilute solution boils like water",
                hard_min=0.0,
                hard_max=150.0,
            ),
            Param(
                "boiling_point_rise_2",
                "Boiling point rise in effect 2.",
                unit="delta_degC",
                symbol="b_2",
                required=False,
                default=0.0,
                default_reason="a dilute solution boils like water",
                hard_min=0.0,
                hard_max=150.0,
            ),
            Param(
                "boiling_point_rise_3",
                "Boiling point rise in effect 3.",
                unit="delta_degC",
                symbol="b_3",
                required=False,
                default=0.0,
                default_reason="a dilute solution boils like water",
                hard_min=0.0,
                hard_max=150.0,
            ),
            Param(
                "boiling_point_rise_4",
                "Boiling point rise in effect 4.",
                unit="delta_degC",
                symbol="b_4",
                required=False,
                default=0.0,
                default_reason="a dilute solution boils like water",
                hard_min=0.0,
                hard_max=150.0,
            ),
            Param(
                "boiling_point_rise_5",
                "Boiling point rise in effect 5.",
                unit="delta_degC",
                symbol="b_5",
                required=False,
                default=0.0,
                default_reason="a dilute solution boils like water",
                hard_min=0.0,
                hard_max=150.0,
            ),
        ),
        outputs=(
            Output("overall_difference", "Live steam to the vapour of the last effect.", "delta_degC", "Δt_g"),
            Output("useful_difference", "Difference left after the boiling point rises.", "delta_degC", "Δt_u"),
            Output("effects", "Number of effects.", "1", "n"),
            Output("difference_1", "Temperature difference in effect 1.", "delta_degC", "Δt_1"),
            Output("solution_temperature_1", "Boiling temperature of the solution in effect 1.", "degC", "t_1"),
            Output("vapor_temperature_1", "Temperature at which the vapour of effect 1 condenses.", "degC", "t_v1"),
            Output("difference_2", "Temperature difference in effect 2.", "delta_degC", "Δt_2"),
            Output("solution_temperature_2", "Boiling temperature of the solution in effect 2.", "degC", "t_2"),
            Output("vapor_temperature_2", "Temperature at which the vapour of effect 2 condenses.", "degC", "t_v2"),
            Output("difference_3", "Temperature difference in effect 3.", "delta_degC", "Δt_3"),
            Output("solution_temperature_3", "Boiling temperature of the solution in effect 3.", "degC", "t_3"),
            Output("vapor_temperature_3", "Temperature at which the vapour of effect 3 condenses.", "degC", "t_v3"),
            Output("difference_4", "Temperature difference in effect 4.", "delta_degC", "Δt_4"),
            Output("solution_temperature_4", "Boiling temperature of the solution in effect 4.", "degC", "t_4"),
            Output("vapor_temperature_4", "Temperature at which the vapour of effect 4 condenses.", "degC", "t_v4"),
            Output("difference_5", "Temperature difference in effect 5.", "delta_degC", "Δt_5"),
            Output("solution_temperature_5", "Boiling temperature of the solution in effect 5.", "degC", "t_5"),
            Output("vapor_temperature_5", "Temperature at which the vapour of effect 5 condenses.", "degC", "t_v5"),
            Output("heat_flux", "Heat per area, the same in all effects.", "kW/m**2", "q_A"),
        ),
        formulas=(
            "Δt_g = t_S − t_C, Δt_u = Δt_g − Σb_i",
            "Δt_i = Δt_u·(1/U_i)/Σ(1/U_j)",
            "t_1 = t_S − Δt_1, t_i = t_v(i−1) − Δt_i",
            "t_vi = t_i − b_i",
            "q_A = Δt_u/Σ(1/U_j)/1000",
        ),
        assumptions=(
            ("All effects have the same area and pass the same heat. That is the usual first guess."),
            (
                "The vapour of one effect condenses in the next at the boiling point of water; its superheat is "
                "not used."
            ),
        ),
        limitations=(
            (
                "The heat differs somewhat between effects because of the feed temperature. Correct the split "
                "with the areas that follow from the balances."
            ),
            (
                "The static head and the pressure loss of the vapour lines take a further part of the difference "
                "in every effect."
            ),
        ),
        sources=(NPTEL_EVAPORATOR_DESIGN,),
        related=(
            "mechanical/D-2106",
            "mechanical/D-2001",
            "mechanical/D-1203",
        ),
        formula=_formula,
    )
)
