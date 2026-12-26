"""mechanical/Y-3401 — laser cutting speed from the heat balance."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import HEAT, one_of, scope_error

CALC_ID = "mechanical/Y-3401"


def _formula(v, ctx):
    rise = v["melting_temperature"] - v["start_temperature"]
    if rise < 0.0:
        raise scope_error(CALC_ID, "the plate is hotter than its melting point.", "Check the temperatures.")
    heat = v["specific_heat"] * rise + 1000.0 * (v["melting_heat"] + v["evaporated_share"] * v["evaporation_heat"])
    energy = v["density"] * heat / 1.0e9
    if energy <= 0.0:
        raise scope_error(CALC_ID, "no heat is needed to melt this metal.", "Check temperatures and latent heat.")
    kept = 1.0 - v["loss_share"]
    if kept <= 0.0:
        raise scope_error(CALC_ID, "all the power is lost, so nothing melts.", "Lower the share of the loss.")
    kerf = v["thickness"] * v["kerf_width"]
    if one_of(CALC_ID, v, ("power", "cutting_speed")) == "power":
        beam = v["power"]
        useful = (v["absorbed_share"] * beam + v["reaction_power"]) * kept
        speed = 60.0 * useful / (energy * kerf)
    else:
        speed = v["cutting_speed"]
        useful = energy * kerf * speed / 60.0
        beam = (useful / kept - v["reaction_power"]) / v["absorbed_share"]
        if beam <= 0.0:
            raise scope_error(CALC_ID, "the burning iron alone gives enough heat.", "Lower the reaction power.")
    return {
        "melting_energy": energy,
        "useful_power": useful,
        "cutting_speed": speed,
        "power": beam,
        "energy_per_length": 60.0 * beam / speed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Laser cutting speed from the heat balance",
        version="1.0.0",
        summary="Upper estimate of the speed of laser or plasma cutting from the power absorbed and the heat to warm, melt and partly evaporate the kerf, or the power for a wanted speed.",
        keywords=(
            "laser cutting speed",
            "fusion cutting",
            "kerf",
            "heat balance",
            "激光切割",
            "切割速度",
            "熔化切割",
            "切缝",
        ),
        inputs=(
            Param("thickness", "Thickness of the plate.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "kerf_width", "Mean width of the kerf.", unit="mm", symbol="w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "density", "Density of the metal.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "specific_heat",
                "Mean specific heat up to the melting point.",
                unit="J/kg/K",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "melting_temperature",
                "Melting temperature.",
                unit="degC",
                symbol="T_m",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "start_temperature",
                "Temperature of the plate.",
                unit="degC",
                symbol="T_0",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param("melting_heat", "Latent heat of melting.", unit="kJ/kg", symbol="L_m", hard_min=0.0),
            Param(
                "evaporation_heat",
                "Heat to bring melt to the boiling point and evaporate it.",
                unit="kJ/kg",
                symbol="L_v",
                required=False,
                default=0.0,
                default_reason="nothing evaporates",
                hard_min=0.0,
            ),
            Param(
                "evaporated_share",
                "Share of the kerf that evaporates.",
                symbol="x_v",
                required=False,
                default=0.0,
                default_reason="the gas blows out liquid metal",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "absorbed_share",
                "Share of the beam power that the kerf absorbs.",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "loss_share",
                "Share of the absorbed power that is conducted into the plate.",
                symbol="q_l",
                required=False,
                default=0.0,
                default_reason="fastest possible cut",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "reaction_power",
                "Heat from burning of iron in oxygen.",
                unit="kW",
                symbol="P_r",
                required=False,
                default=0.0,
                default_reason="inert gas",
                hard_min=0.0,
            ),
            Param(
                "power",
                "Power of the beam. Give this or cutting_speed.",
                unit="kW",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cutting_speed",
                "Cutting speed. Give this or power.",
                unit="m/min",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("melting_energy", "Heat for each volume of the kerf.", "J/mm**3", "e"),
            Output("useful_power", "Power that heats and melts the kerf.", "kW", "P_u"),
            Output("cutting_speed", "Cutting speed.", "m/min", "v"),
            Output("power", "Power of the beam.", "kW", "P"),
            Output("energy_per_length", "Beam energy per length of cut.", "J/mm", "E_l"),
        ),
        formulas=(
            "e = ρ·(c·(T_m − T_0) + L_m + x_v·L_v)",
            "P_u = (A·P + P_r)·(1 − q_l)",
            "v = P_u/(e·t·w)",
            "E_l = P/v",
        ),
        assumptions=(
            "The whole kerf is melted and blown out at the melting temperature.",
            "Heat, melting and losses are steady along the cut.",
        ),
        limitations=(
            "This is an upper estimate. Speed is also limited by blowing out the melt and by the quality of the edge.",
            "The absorbed share depends on wavelength, angle, thickness and metal; fit it to a known cut.",
            "With thin plate and high speed little heat is lost, with thick plate much of it.",
        ),
        sources=(HEAT,),
        related=(
            "mechanical/Y-3406",
            "mechanical/Y-3306",
        ),
        formula=_formula,
    )
)
