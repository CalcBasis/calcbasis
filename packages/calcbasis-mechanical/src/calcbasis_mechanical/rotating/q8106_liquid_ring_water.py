"""mechanical/Q-8106 — seal water of a liquid ring vacuum pump."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..piping.p122_water_properties import density, vapour_pressure
from ._common import BALANCE, DALTON, WATER, scope_error

CALC_ID = "mechanical/Q-8106"


C_WATER = 4.186  # kJ/(kg·K)


def _formula(v, ctx):
    heat = (v["shaft_power"] + v["condensed_vapour"] / 3600.0 * v["heat_of_condensation"]) * (1.0 - v["gas_heat_share"])
    capacity = density(v["supply_temperature"]) * C_WATER / 3600.0  # kW per m³/h and K
    hot = v["supply_temperature"] + v["temperature_rise"]
    fresh = heat / (capacity * v["temperature_rise"])
    ring = fresh if v["ring_flow"] is None else v["ring_flow"]
    steam = vapour_pressure(hot)
    if steam >= v["suction_pressure"]:
        raise scope_error(
            CALC_ID,
            f"the liquid would boil at the inlet: its vapour pressure is {steam:.4g} kPa.",
            "Allow a smaller rise of the temperature, use colder water or put an ejector in front.",
        )
    out = {
        "heat": heat,
        "fresh_water": fresh,
        "ring_outlet_temperature": hot,
        "vapour_pressure": steam,
    }
    if ring < fresh * (1.0 - 1e-9):
        ctx.warn(
            "ring_too_small",
            "The service liquid of the maker is less than the fresh water for this rise: the liquid gets warmer.",
        )
    else:
        out["recirculated"] = ring - fresh
        out["ring_inlet_temperature"] = hot - heat / (capacity * ring)
    base = v["suction_pressure"] - vapour_pressure(v["reference_temperature"])
    if base <= 0.0:
        raise scope_error(CALC_ID, "the liquid boils even at the reference temperature.", "Check the suction pressure.")
    factor = (v["suction_pressure"] - steam) / base
    out["speed_factor"] = factor
    if v["pumping_speed"] is not None:
        out["corrected_speed"] = factor * v["pumping_speed"]
    if factor < 0.7:
        ctx.warn("much_loss", "The warm liquid costs more than 30 % of the pumping speed.")
    if steam > 0.7 * v["suction_pressure"]:
        ctx.warn(
            "cavitation", "The liquid is close to boiling at the inlet, which wears the impeller: bleed some gas in."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seal water of a liquid ring vacuum pump",
        version="1.0.0",
        summary="Seal water that a liquid ring pump or compressor needs from its heat balance, with the power, the vapour that condenses in the ring, the make-up with a partial recirculation, and the loss of pumping speed when the water is warm.",
        keywords=(
            "liquid ring pump seal water",
            "service liquid",
            "water ring vacuum pump",
            "make-up water",
            "partial recirculation",
            "水环真空泵",
            "液环泵",
            "工作液",
            "密封水量",
            "补充水",
        ),
        inputs=(
            Param("shaft_power", "Shaft power.", unit="kW", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "condensed_vapour",
                "Vapour that condenses in the pump.",
                unit="kg/hour",
                symbol="m_c",
                required=False,
                default=0.0,
                default_reason="dry gas",
                hard_min=0.0,
            ),
            Param(
                "heat_of_condensation",
                "Heat of condensation.",
                unit="kJ/kg",
                symbol="r",
                required=False,
                default=2450.0,
                default_reason="water near 25 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gas_heat_share",
                "Share of the heat that leaves with the gas and through the casing.",
                symbol="s_g",
                required=False,
                default=0.0,
                default_reason="all heat to the liquid",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "supply_temperature",
                "Temperature of the fresh water.",
                unit="degC",
                symbol="t_f",
                hard_min=1.0,
                hard_max=80.0,
            ),
            Param(
                "temperature_rise",
                "Rise of the temperature of the liquid in the pump.",
                unit="K",
                symbol="ΔT",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=40.0,
            ),
            Param(
                "ring_flow",
                "Flow of service liquid that the maker asks for.",
                unit="m**3/h",
                symbol="Q_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_pressure",
                "Absolute pressure at the inlet.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reference_temperature",
                "Liquid temperature for which the catalogue gives the pumping speed.",
                unit="degC",
                symbol="t_0",
                required=False,
                default=15.0,
                default_reason="usual in catalogues",
                hard_min=1.0,
                hard_max=80.0,
            ),
            Param(
                "pumping_speed",
                "Pumping speed in the catalogue.",
                unit="m**3/h",
                symbol="S_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("heat", "Heat that the liquid takes up.", "kW", "P_w"),
            Output("fresh_water", "Fresh water that carries this heat away.", "m**3/h", "Q_f"),
            Output("recirculated", "Liquid that may be used again, beyond the fresh water.", "m**3/h", "Q_u"),
            Output(
                "ring_inlet_temperature", "Temperature of the mixed liquid at the inlet of the ring.", "degC", "t_i"
            ),
            Output("ring_outlet_temperature", "Temperature of the liquid that leaves.", "degC", "t_o"),
            Output("vapour_pressure", "Vapour pressure of the leaving liquid.", "kPa", "p_v"),
            Output("speed_factor", "Pumping speed over that of the catalogue.", "1", "k_t"),
            Output("corrected_speed", "Pumping speed for dry gas with this liquid.", "m**3/h", "S"),
        ),
        formulas=(
            "P_w = (P + m_c·r)·(1 − s_g)",
            "without recirculation: Q_f = P_w/(ρ·c·ΔT)",
            "with ring flow: ΔT_r = P_w/(ρ·c·Q_r), Q_f = P_w/(ρ·c·ΔT), t_i = t_f + ΔT − ΔT_r",
            "k_t = [p_1 − p_v(t_o)]/[p_1 − p_v(t_0)]",
        ),
        assumptions=(
            "The liquid is water and leaves the pump at one temperature.",
            "Dry gas is saturated with vapour at the temperature of the leaving liquid, which takes up part of the swept volume.",
        ),
        limitations=(
            "The correction of the pumping speed is the theoretical one for dry gas; makers give curves that fall less.",
            "With vapour in the gas the cold liquid condenses it and the pump draws more; this gain is not counted.",
        ),
        sources=(
            BALANCE,
            DALTON,
            WATER,
        ),
        related=(
            "mechanical/Q-8303",
            "mechanical/Q-8301",
            "mechanical/Q-8310",
            "mechanical/Q-8306",
        ),
        formula=_formula,
    )
)
