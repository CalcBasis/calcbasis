"""mechanical/D-3301 — heat balance of a crystallizer."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, COMPANION_CRYSTALS, IF97, latent_heat, positive

CALC_ID = "mechanical/D-3301"


def _formula(v, ctx):
    cooling = v["feed_flow"] * v["feed_heat"] / 1000.0 * (v["feed_temperature"] - v["final_temperature"]) / 3600.0
    crystals = v["crystal_flow"] * v["heat_of_crystallization"] / 3600.0
    evaporation = v["water_evaporated"] * latent_heat(v["final_temperature"]) / 3600.0
    duty = cooling + crystals + v["stirrer_power"] - evaporation
    out = {
        "heat_removed": duty,
        "solution_heat": cooling,
        "crystallization_heat": crystals,
        "evaporation_heat": evaporation,
        "adiabatic_evaporation": max(cooling + crystals + v["stirrer_power"], 0.0)
        * 3600.0
        / latent_heat(v["final_temperature"]),
    }
    if duty < 0.0:
        ctx.warn("heating_needed", "The evaporation takes more heat than is set free: the crystallizer must be heated.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat duty of a crystallizer",
        version="1.0.1",
        summary=(
            "Heat to be taken out of a crystallizer, or put in: cooling of the solution, heat of crystallization, "
            "stirrer power and evaporation. With the water that would have to evaporate to do without a cooler."
        ),
        keywords=(
            "crystallizer heat balance",
            "heat of crystallization",
            "crystallizer cooling duty",
            "vacuum crystallizer evaporation",
            "enthalpy of crystallization",
            "结晶器热负荷",
            "结晶热",
            "结晶器冷却量",
            "真空结晶",
            "热量衡算",
        ),
        inputs=(
            positive("feed_flow", "Mass flow of the feed solution.", "kg/h", "F"),
            positive("feed_heat", "Specific heat of the solution.", "J/(kg*K)", "c_F"),
            Param(
                "feed_temperature", "Temperature of the feed.", unit="degC", symbol="t_F", hard_min=0.0, hard_max=340.0
            ),
            Param(
                "final_temperature",
                "Temperature in the crystallizer.",
                unit="degC",
                symbol="t_P",
                hard_min=0.01,
                hard_max=340.0,
            ),
            Param("crystal_flow", "Crystals formed, see mechanical/D-3001.", unit="kg/h", symbol="C", hard_min=0.0),
            Param(
                "heat_of_crystallization",
                "Heat set free per kg of crystals; negative for a salt that takes up heat when it crystallizes.",
                unit="kJ/kg",
                symbol="h_c",
                hard_min=-5000.0,
                hard_max=5000.0,
            ),
            Param(
                "water_evaporated",
                "Water that evaporates.",
                unit="kg/h",
                symbol="W",
                required=False,
                default=0.0,
                default_reason="cooling in a closed vessel",
                hard_min=0.0,
            ),
            Param(
                "stirrer_power",
                "Power of stirrer and pump that ends up in the slurry.",
                unit="kW",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="small against the other heats",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("heat_removed", "Heat to be taken out; negative when heat must be added.", "kW", "q"),
            Output("solution_heat", "Heat from cooling the feed.", "kW", "q_F"),
            Output("crystallization_heat", "Heat of crystallization.", "kW", "q_c"),
            Output("evaporation_heat", "Heat the evaporation takes.", "kW", "q_v"),
            Output(
                "adiabatic_evaporation",
                "Water that would evaporate without any cooler or heater; 0 if the feed is too cold for it.",
                "kg/h",
                "W_a",
            ),
        ),
        formulas=(
            "q_F = F·c_F·(t_F − t_P)/(3.6·10⁶)",
            "q_c = C·h_c/3600, q_v = W·r(t_P)/3600",
            "q = q_F + q_c + P − q_v",
            "W_a = 3600·(q_F + q_c + P)/r(t_P)",
        ),
        assumptions=(
            (
                "The feed is cooled first and crystallizes at the final temperature, so its specific heat holds "
                "for the whole feed. The vapour takes the latent heat of water at the final temperature."
            ),
        ),
        limitations=(
            (
                "The heat of crystallization is close to the heat of solution with the sign changed, taken near "
                "saturation. Tables often give it for very dilute solutions."
            ),
            ("When water evaporates, the yield rises too: use the same amount in mechanical/D-3001."),
        ),
        sources=(
            COMPANION_CRYSTALS,
            BALANCE,
            IF97,
        ),
        related=(
            "mechanical/D-3001",
            "mechanical/D-3201",
            "mechanical/V-9001",
        ),
        formula=_formula,
    )
)
