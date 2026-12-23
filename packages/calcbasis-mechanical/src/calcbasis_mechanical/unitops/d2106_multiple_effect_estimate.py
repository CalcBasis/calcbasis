"""mechanical/D-2106 — quick estimate of a multiple effect evaporator."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import NPTEL_EVAPORATOR_DESIGN, latent_heat, positive, scope_error, share

CALC_ID = "mechanical/D-2106"


def _formula(v, ctx):
    feed, xf, xp, n = v["feed_flow"], v["feed_fraction"], v["product_fraction"], v["effects"]
    if not xf < xp:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the product must hold more solute than the feed.",
            hint="Check whether the two fractions were swapped.",
        )
    useful = v["steam_temperature"] - v["condenser_temperature"] - v["total_rise"]
    if useful <= 0.0:
        raise scope_error(CALC_ID, "no temperature difference is left for the effects.", "Take fewer effects.")
    water = feed * (1.0 - xf / xp)
    each = water / n
    mean = 0.5 * (v["steam_temperature"] + v["condenser_temperature"])
    economy = n * v["economy_per_effect"]
    out = {
        "water_evaporated": water,
        "product_flow": feed - water,
        "steam_flow": water / economy,
        "steam_economy": economy,
        "effect_evaporation": each,
        "difference_per_effect": useful / n,
        "condenser_duty": each * latent_heat(v["condenser_temperature"]) / 3600.0,
    }
    if v["heat_transfer_coefficient"] is not None:
        area = each * latent_heat(mean) / 3.6 / (v["heat_transfer_coefficient"] * useful / n)
        out["effect_area"] = area
        out["total_area"] = n * area
    if useful / n < 5.0:
        ctx.warn("small_difference", "Less than 5 °C is left for each effect: the heating surface becomes very large.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Quick estimate of a multiple effect evaporator",
        version="1.0.0",
        summary=(
            "First numbers for an evaporator with several effects: water evaporated, live steam, area and "
            "condenser duty, taking the same evaporation in every effect. For comparing the number of effects "
            "before a full balance."
        ),
        keywords=(
            "multiple effect evaporator estimate",
            "number of effects",
            "steam economy multiple effect",
            "evaporator steam saving",
            "evaporator area estimate",
            "condenser duty evaporator",
            "多效蒸发估算",
            "效数",
            "生蒸汽用量",
            "多效蒸汽经济性",
            "蒸发器面积估算",
        ),
        inputs=(
            positive("feed_flow", "Mass flow of the feed solution.", "kg/h", "F"),
            share("feed_fraction", "Mass fraction of the solute in the feed.", "x_F"),
            share("product_fraction", "Mass fraction of the solute in the concentrate.", "x_P"),
            positive("effects", "Number of effects.", "1", "n", whole=True, hard_max=20.0),
            Param(
                "steam_temperature",
                "Temperature of the saturated live steam.",
                unit="degC",
                symbol="t_S",
                hard_min=0.0,
                hard_max=340.0,
            ),
            Param(
                "condenser_temperature",
                "Boiling temperature of water at the pressure of the last effect.",
                unit="degC",
                symbol="t_C",
                hard_min=0.0,
                hard_max=340.0,
            ),
            Param(
                "total_rise",
                "Sum of the boiling point rises in all effects.",
                unit="delta_degC",
                symbol="Δt_b",
                required=False,
                default=0.0,
                default_reason="a dilute solution boils like water",
                hard_min=0.0,
            ),
            positive(
                "heat_transfer_coefficient",
                "Mean overall heat transfer coefficient of the effects.",
                "W/(m**2*K)",
                "U",
                required=False,
            ),
            positive(
                "economy_per_effect",
                "Water evaporated per live steam and effect.",
                "1",
                "e_1",
                required=False,
                default=0.8,
                default_reason="usual value of steam heated effects",
                hard_max=1.2,
            ),
        ),
        outputs=(
            Output("water_evaporated", "Water evaporated in all effects.", "kg/h", "V"),
            Output("product_flow", "Mass flow of the concentrate.", "kg/h", "L"),
            Output("steam_flow", "Live steam.", "kg/h", "S"),
            Output("steam_economy", "Water evaporated per live steam.", "1", "e_s"),
            Output("effect_evaporation", "Water evaporated in each effect.", "kg/h", "V_1"),
            Output("difference_per_effect", "Mean temperature difference in each effect.", "delta_degC", "Δt_1"),
            Output("effect_area", "Heating surface of each effect.", "m**2", "A_1"),
            Output("total_area", "Heating surface of all effects.", "m**2", "A"),
            Output("condenser_duty", "Heat of the vapour from the last effect.", "kW", "q_C"),
        ),
        formulas=(
            "V = F·(1 − x_F/x_P), L = F − V, V_1 = V/n",
            "e_s = n·e_1, S = V/e_s",
            "Δt_1 = (t_S − t_C − Δt_b)/n",
            "A_1 = V_1·r(t_m)/(3.6·U·Δt_1), t_m = (t_S + t_C)/2, A = n·A_1",
            "q_C = V_1·r(t_C)/3600",
        ),
        assumptions=(("Every effect evaporates the same amount and passes the latent heat of that vapour."),),
        limitations=(
            (
                "A rough estimate for comparisons. The economy depends on the feed temperature: a cold feed "
                "lowers it, a feed that flashes raises it."
            ),
            (
                "Each effect needs about as much area as a single effect over the whole difference, so the total "
                "area grows with the number of effects while the steam falls."
            ),
        ),
        sources=(NPTEL_EVAPORATOR_DESIGN,),
        related=(
            "mechanical/D-2101",
            "mechanical/D-2001",
        ),
        formula=_formula,
    )
)
