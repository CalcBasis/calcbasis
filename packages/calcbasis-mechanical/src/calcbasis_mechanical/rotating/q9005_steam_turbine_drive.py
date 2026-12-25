"""mechanical/Q-9005 — steam flow of a turbine that drives a machine."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p123_steam_properties import region1, region2, saturation_state, saturation_temperature
from ._common import BALANCE, KELVIN, STEAM_TABLES, bisect, scope_error

CALC_ID = "mechanical/Q-9005"


def _formula(v, ctx):
    p1, p2 = v["inlet_pressure"] / 1000.0, v["exhaust_pressure"] / 1000.0
    start = v["inlet_temperature"] + KELVIN
    if p2 >= p1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the exhaust pressure must be below the inlet pressure.",
            hint="Give absolute pressures.",
        )
    if start <= saturation_temperature(p1):
        raise scope_error(
            CALC_ID,
            "the steam before the turbine would be wet or liquid.",
            "Give superheated steam, or check the pressure.",
        )
    if start < 623.15 and p1 > 16.529 or start < 863.15 and p1 > 1000.0:
        raise scope_error(
            CALC_ID, "the state lies outside the range of the steam tables.", "Check pressure and temperature."
        )
    first = region2(start, p1)
    boiling = saturation_temperature(p2)
    ends = saturation_state(boiling, p2)
    liquid, dry = ends["liquid"], ends["vapour"]

    def superheated(key, value):
        """State at the exhaust pressure with this entropy or enthalpy above the dry one."""
        return bisect(lambda t: region2(t, p2)[key] - value, boiling, start)

    def wet(key, value):
        return (value - liquid[key]) / (dry[key] - liquid[key])

    if first["s"] >= dry["s"]:
        ideal = region2(superheated("s", first["s"]), p2)["h"]
    else:
        ideal = liquid["h"] + wet("s", first["s"]) * ends["h_fg"]
    drop = first["h"] - ideal
    used = v["isentropic_efficiency"] * drop
    final = first["h"] - used
    if final >= dry["h"]:
        quality, end = 1.0, superheated("h", final)
    else:
        quality, end = wet("h", final), boiling
    if used < 1.0:
        raise scope_error(CALC_ID, "the steam gives hardly any work.", "Raise the pressure difference.")
    flow = 3600.0 * v["shaft_power"] / (v["mechanical_efficiency"] * used)
    out = {
        "steam_flow": flow,
        "steam_rate": flow / v["shaft_power"],
        "isentropic_drop": drop,
        "enthalpy_drop": used,
        "exhaust_enthalpy": final,
        "exhaust_quality": quality,
        "exhaust_temperature": end - KELVIN,
    }
    if quality < 0.88:
        ctx.warn(
            "wet_exhaust", "More than 12 % of the exhaust is water, which erodes the last blades: use hotter steam."
        )
    if v["return_temperature"] is not None:
        if v["return_temperature"] + KELVIN > boiling:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the condensate would be hotter than the exhaust.",
                hint="Check the temperature.",
            )
        out["exhaust_heat"] = flow / 3600.0 * (final - region1(v["return_temperature"] + KELVIN, p2)["h"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steam flow of a turbine that drives a machine",
        version="1.0.0",
        summary="Steam that a back pressure or condensing turbine needs to drive a pump, fan or compressor, from the steam before and behind it and its efficiency, with the state of the exhaust and the heat that is left for heating or for the condenser.",
        keywords=(
            "steam turbine drive",
            "steam rate",
            "back pressure turbine",
            "condensing turbine",
            "steam consumption",
            "汽轮机驱动",
            "汽耗率",
            "背压式汽轮机",
            "凝汽式汽轮机",
            "耗汽量",
        ),
        inputs=(
            Param(
                "shaft_power",
                "Power that the driven machine needs.",
                unit="kW",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_pressure",
                "Absolute pressure of the steam before the turbine.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=16529.0,
            ),
            Param(
                "inlet_temperature",
                "Temperature of the steam before the turbine.",
                unit="degC",
                symbol="t_1",
                hard_min=50.0,
                hard_max=800.0,
            ),
            Param("exhaust_pressure", "Absolute pressure behind the turbine.", unit="kPa", symbol="p_2", hard_min=1.0),
            Param(
                "isentropic_efficiency",
                "Isentropic efficiency of the turbine.",
                symbol="η_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "mechanical_efficiency",
                "Efficiency of bearings and gear.",
                symbol="η_m",
                required=False,
                default=1.0,
                default_reason="losses in the isentropic efficiency",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "return_temperature",
                "Temperature of the condensate that comes back, for the heat.",
                unit="degC",
                symbol="t_c",
                required=False,
                hard_min=0.01,
                hard_max=200.0,
            ),
        ),
        outputs=(
            Output("steam_flow", "Steam flow.", "kg/hour", "m"),
            Output("steam_rate", "Steam per energy at the shaft.", "kg/(kW*hour)", "d"),
            Output("isentropic_drop", "Fall of the enthalpy without losses.", "kJ/kg", "Δh_s"),
            Output("enthalpy_drop", "Fall of the enthalpy in the turbine.", "kJ/kg", "Δh"),
            Output("exhaust_enthalpy", "Enthalpy of the exhaust steam.", "kJ/kg", "h_2"),
            Output("exhaust_quality", "Share of vapour in the exhaust, 1 when dry.", "1", "x_2"),
            Output("exhaust_temperature", "Temperature of the exhaust.", "degC", "t_2"),
            Output("exhaust_heat", "Heat of the exhaust above the returning condensate.", "kW", "Q_2"),
        ),
        formulas=(
            "Δh_s = h_1 − h(p_2, s_1), Δh = η_s·Δh_s",
            "m = P/(η_m·Δh), d = m/P",
            "h_2 = h_1 − Δh, x_2 = (h_2 − h')/(h'' − h')",
            "Q_2 = m·(h_2 − h_c)",
        ),
        assumptions=(
            "All steam passes the whole turbine; there is no extraction.",
            "The velocities at inlet and outlet are small.",
        ),
        limitations=(
            "Single stage turbines for drives reach only a third to a half of the ideal drop; take the efficiency from the maker.",
            "At part load the throttle valve lowers the pressure before the blades and the steam rate grows.",
        ),
        sources=(
            STEAM_TABLES,
            BALANCE,
        ),
        related=(
            "mechanical/P-123",
            "mechanical/Q-9001",
            "mechanical/P-414",
        ),
        formula=_formula,
    )
)
