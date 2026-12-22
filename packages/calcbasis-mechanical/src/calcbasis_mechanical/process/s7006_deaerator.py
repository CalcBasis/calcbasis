"""mechanical/S-7006 — steam demand and storage of a deaerator."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p123_steam_properties import (
    IF97,
    P_SAT_MAX,
    P_SAT_MIN,
    T0,
    region1,
    saturation_state,
    saturation_temperature,
)
from ._common import DEAERATOR, MECHANICS, positive, share

CALC_ID = "mechanical/S-7006"


def _formula(v, ctx):
    p, ps = v["deaerator_pressure"] / 1000.0, v["steam_pressure"] / 1000.0
    if not (P_SAT_MIN <= p < ps <= P_SAT_MAX):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steam pressure must be above the deaerator pressure, both between 0.6117 kPa and "
            "16.53 MPa absolute. No result is returned.",
            hint="Both pressures are absolute; add the atmospheric pressure to a gauge reading.",
        )
    hot = saturation_temperature(p)
    state = saturation_state(hot, p)
    steam = v["steam_enthalpy"]
    if steam is None:
        steam = saturation_state(saturation_temperature(ps), ps)["vapour"]["h"]
    if steam <= state["liquid"]["h"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the steam must hold more heat than the hot water.",
            hint="Check the unit of steam_enthalpy; saturated steam has about 2700 kJ/kg.",
        )
    share = v["condensate_share"]
    entries = [(1.0 - share, v["makeup_temperature"])]
    if share > 0.0:
        if v["condensate_temperature"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: condensate_temperature is missing.",
                hint="Give the temperature of the returned condensate, or a condensate_share of 0.",
            )
        entries.append((share, v["condensate_temperature"]))
    if any(t + T0 > hot + 1e-9 for _, t in entries):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the incoming water is hotter than the {hot - T0:.1f} °C of the deaerator. "
            "No result is returned.",
            hint="Hot condensate flashes; use mechanical/S-2304 for that.",
        )
    cold = sum(x * region1(t + T0, max(p, 0.101325))["h"] for x, t in entries)
    water = v["feedwater_flow"]
    vent = v["vent_share"] * water
    need = (water * state["liquid"]["h"] + vent * state["vapour"]["h"] - (water + vent) * cold) / (steam - cold)
    inlet = water + vent - need
    stored = water / 60.0 * v["storage_time"] * state["liquid"]["v"]
    if v["storage_time"] < 10.0:
        ctx.warn("little_storage", "Deaerators usually store water for 10 to 20 minutes.")
    return {
        "steam_flow": need,
        "steam_per_water": need / water,
        "vent_flow": vent,
        "makeup_flow": (1.0 - share) * inlet,
        "condensate_flow": share * inlet,
        "water_temperature": hot - T0,
        "stored_volume": stored,
        "tank_volume": stored / v["usable_share"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Deaerator steam demand and stored water",
        version="1.0.0",
        summary=(
            "Heating steam of a pressurised deaerator from the heat balance of make-up water, returned condensate "
            "and vent, and the volume of the stored water below it. Water and steam properties after IAPWS-IF97."
        ),
        keywords=(
            "deaerator steam demand",
            "deaerator water storage",
            "deaerator heat balance",
            "boiler feedwater storage",
            "boiler feedwater deaerator",
            "除氧器",
            "除氧器耗汽量",
            "除氧器蒸汽耗量",
            "除氧水箱容积",
            "给水箱容积",
            "热力除氧",
        ),
        inputs=(
            positive("feedwater_flow", "Hot water that leaves for the boiler.", "kg/h", "W"),
            positive("deaerator_pressure", "Absolute pressure in the deaerator.", "kPa", "p_d"),
            positive("steam_pressure", "Absolute pressure of the heating steam.", "kPa", "p_s"),
            positive("steam_enthalpy", "Enthalpy of the steam if it is not saturated.", "kJ/kg", "h_g", required=False),
            Param(
                "makeup_temperature",
                "Temperature of the make-up water.",
                unit="degC",
                symbol="t_m",
                hard_min=1.0,
                hard_max=200.0,
            ),
            Param(
                "condensate_share",
                "Condensate as a share of the incoming water, 0 to 1.",
                unit="1",
                symbol="x_c",
                required=False,
                default=0.0,
                default_reason="make-up water only",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "condensate_temperature",
                "Temperature of the condensate.",
                unit="degC",
                symbol="t_c",
                required=False,
                hard_min=1.0,
                hard_max=300.0,
            ),
            Param(
                "vent_share",
                "Steam that leaves through the vent, over the feedwater. Usual are 0.0005 to 0.002.",
                unit="1",
                symbol="x_v",
                required=False,
                default=0.001,
                default_reason="1 kg per 1000 kg, within the usual 0.5 to 2",
                hard_min=0.0,
                hard_max=0.1,
            ),
            positive(
                "storage_time",
                "Time for which the tank can feed the boiler.",
                "min",
                "t_s",
                required=False,
                default=15.0,
                default_reason="the middle of the usual 10 to 20 minutes",
            ),
            share(
                "usable_share",
                "Usable water as a share of the volume of the tank.",
                "x_u",
                required=False,
                default=1.0,
                default_reason="volume of the water alone",
            ),
        ),
        outputs=(
            Output("steam_flow", "Heating steam.", "kg/h", "W_s"),
            Output("steam_per_water", "Heating steam over feedwater.", "1", "x_s"),
            Output("vent_flow", "Steam lost through the vent.", "kg/h", "W_v"),
            Output("makeup_flow", "Make-up water.", "kg/h", "W_m"),
            Output("condensate_flow", "Returned condensate.", "kg/h", "W_c"),
            Output("water_temperature", "Temperature of the hot water.", "degC", "t_d"),
            Output("stored_volume", "Water stored.", "m**3", "V_s"),
            Output("tank_volume", "Volume of the storage tank.", "m**3", "V_t"),
        ),
        formulas=(
            "h_i = (1 − x_c)·h(t_m) + x_c·h(t_c); all properties from IAPWS-IF97",
            "W_v = x_v·W",
            "W_s = [W·h_l + W_v·h_v − (W + W_v)·h_i]/(h_s − h_i), h_s = h_g or saturated steam at p_s",
            "W_m = (1 − x_c)·(W + W_v − W_s), W_c = x_c·(W + W_v − W_s), x_s = W_s/W",
            "t_d = boiling temperature at p_d",
            "V_s = W·t_s·v_l, V_t = V_s/x_u",
        ),
        assumptions=(
            ("The water leaves at the boiling temperature, and the vent carries dry steam."),
            ("No heat is lost to the surroundings."),
        ),
        limitations=(
            ("Air that leaves with the vent is not counted."),
            ("Whether the oxygen content is reached depends on trays, sprays and the supplier's design."),
            ("The pump below needs height for its NPSH, because the water boils; see mechanical/S-7004."),
        ),
        sources=(
            DEAERATOR,
            IF97,
            MECHANICS,
        ),
        related=(
            "mechanical/S-7004",
            "mechanical/S-2304",
            "mechanical/P-415",
        ),
        formula=_formula,
    )
)
