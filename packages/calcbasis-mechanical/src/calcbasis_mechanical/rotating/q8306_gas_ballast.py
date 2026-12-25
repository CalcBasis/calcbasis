"""mechanical/Q-8306 — gas ballast and water vapour tolerance of a vacuum pump."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p122_water_properties import vapour_pressure
from ._common import DALTON, KELVIN, LEYBOLD, M_WATER, R_GAS, WATER, scope_error

CALC_ID = "mechanical/Q-8306"


def _formula(v, ctx):
    saturation, out_p = vapour_pressure(v["pump_temperature"]), v["exhaust_pressure"]
    if out_p < v["atmospheric_pressure"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the exhaust valve opens above the atmospheric pressure.",
            hint="Give an absolute pressure, for example 120 to 135 kPa.",
        )
    if saturation >= out_p:
        raise scope_error(
            CALC_ID, "the pump is so hot that water vapour cannot condense in it.", "No ballast is needed for water."
        )
    drying = v["atmospheric_pressure"] * saturation - out_p * v["ballast_vapour_pressure"]
    if drying <= 0.0:
        raise scope_error(
            CALC_ID, "the ballast air is too humid to carry vapour away.", "Use drier air or a warmer pump."
        )
    speed, gap = v["pumping_speed"], out_p - saturation
    pure = v["ballast_flow"] / speed * drying / gap
    limit = pure + saturation * v["gas_pressure"] / gap
    out = {
        "allowable_vapour_pressure": limit,
        "vapour_tolerance": pure,
        "vapour_capacity": limit * speed * M_WATER / (R_GAS * (v["inlet_temperature"] + KELVIN)),
        "saturation_pressure": saturation,
    }
    given = v["vapour_pressure"]
    if given is not None:
        out["needed_ballast"] = max(0.0, speed * (given * gap - saturation * v["gas_pressure"]) / drying)
        if given > limit * (1.0 + 1e-12):
            ctx.warn(
                "condensation",
                "Water condenses in the pump: give more ballast, let the pump warm up or put a condenser in front.",
            )
        if out["needed_ballast"] > 0.2 * speed:
            ctx.warn(
                "much_ballast",
                "The ballast exceeds a fifth of the pumping speed, more than such pumps usually offer: put a condenser in front.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas ballast and water vapour tolerance of a vacuum pump",
        version="1.0.0",
        summary="Highest vapour pressure at the inlet of an oil sealed or dry vacuum pump that does not condense inside it, from the pump temperature, the exhaust pressure and the gas ballast, with the vapour it carries away and the ballast a given vapour load needs.",
        keywords=(
            "gas ballast",
            "water vapour tolerance",
            "vapour condensation in vacuum pump",
            "water vapour capacity",
            "气镇",
            "水蒸气允许压力",
            "水蒸气抽除量",
            "真空泵进水",
        ),
        inputs=(
            Param(
                "pumping_speed",
                "Pumping speed at the inlet.",
                unit="m**3/h",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ballast_flow", "Flow of ballast air, at atmospheric pressure.", unit="m**3/h", symbol="B", hard_min=0.0
            ),
            Param(
                "pump_temperature",
                "Temperature at the exhaust valve of the pump.",
                unit="degC",
                symbol="t_p",
                hard_min=1.0,
                hard_max=200.0,
            ),
            Param(
                "exhaust_pressure",
                "Absolute pressure in the pump when the exhaust valve opens.",
                unit="kPa",
                symbol="p_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "atmospheric_pressure",
                "Atmospheric pressure.",
                unit="kPa",
                symbol="p_a",
                required=False,
                default=101.325,
                default_reason="standard atmosphere at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ballast_vapour_pressure",
                "Pressure of water vapour in the ballast air.",
                unit="kPa",
                symbol="p_b",
                required=False,
                default=0.0,
                default_reason="dry ballast",
                hard_min=0.0,
            ),
            Param(
                "gas_pressure",
                "Pressure of permanent gas at the inlet.",
                unit="kPa",
                symbol="p_g",
                required=False,
                default=0.0,
                default_reason="pure water vapour",
                hard_min=0.0,
            ),
            Param(
                "vapour_pressure",
                "Pressure of water vapour at the inlet, to check.",
                unit="kPa",
                symbol="p_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Temperature of the gas at the inlet, for the mass.",
                unit="degC",
                symbol="t_1",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "allowable_vapour_pressure",
                "Highest pressure of water vapour at the inlet with this gas.",
                "kPa",
                "p_max",
            ),
            Output("vapour_tolerance", "The same for pure water vapour (water vapour tolerance).", "kPa", "p_W"),
            Output("vapour_capacity", "Water that the pump carries away at the highest pressure.", "kg/hour", "m_W"),
            Output("saturation_pressure", "Vapour pressure of water at the pump temperature.", "kPa", "p_s"),
            Output("needed_ballast", "Ballast flow that the vapour pressure to check needs.", "m**3/h", "B_n"),
        ),
        formulas=(
            "p_max = {B/S·(p_a·p_s − p_e·p_b) + p_s·p_g}/(p_e − p_s)",
            "p_W: p_max with p_g = 0",
            "m_W = p_max·S·M_w/(R·T_1)",
            "B_n = S·[p_v·(p_e − p_s) − p_s·p_g]/(p_a·p_s − p_e·p_b)",
        ),
        assumptions=(
            "Ballast, gas and vapour have the same temperature when they mix, as in the source.",
            "All vapour that enters is compressed to the pressure at the exhaust valve.",
        ),
        limitations=(
            "A cold pump tolerates far less: let it run with ballast for half an hour before vapour comes.",
            "Solvents need their own vapour pressure and are not covered.",
            "Ballast raises the lowest pressure that the pump reaches.",
        ),
        sources=(
            LEYBOLD,
            DALTON,
            WATER,
        ),
        related=(
            "mechanical/Q-8310",
            "mechanical/Q-8301",
            "mechanical/D-2309",
        ),
        formula=_formula,
    )
)
