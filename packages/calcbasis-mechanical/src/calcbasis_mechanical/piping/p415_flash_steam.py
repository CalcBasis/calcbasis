"""mechanical/P-415 — flash steam from condensate let down to a lower pressure."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p123_steam_properties import (
    IF97,
    P_SAT_MAX,
    P_SAT_MIN,
    T0,
    T_TRIPLE,
    region1,
    saturation_state,
    saturation_temperature,
)

CALC_ID = "mechanical/P-415"

BALANCE = Source(
    title="Energy balance of adiabatic flashing",
    license_status="own_derivation",
    note="Throttling keeps the enthalpy constant, so h_1 = h_f2 + x·h_fg2 and the flash fraction is "
    "x = (h_1 − h_f2)/h_fg2. Enthalpies are from IAPWS-IF97 (mechanical/P-123).",
)


def _formula(v, ctx):
    p1, p2 = v["upstream_pressure"] / 1000.0, v["flash_pressure"] / 1000.0
    for p in (p1, p2):
        if p < P_SAT_MIN or p > P_SAT_MAX:
            raise CalcError(
                "out_of_scope",
                "A pressure is outside the saturation range covered (0.6117 kPa to 16.53 MPa absolute).",
                hint="Both pressures are absolute.",
            )
    if p2 > p1:
        raise CalcError(
            "invalid_value",
            "The flash pressure is above the upstream pressure.",
            hint="Flashing happens when condensate goes to a lower pressure; both pressures are absolute.",
        )
    t_sat1 = saturation_temperature(p1)
    t_c = v["condensate_temperature"]
    if t_c is None:
        h1 = saturation_state(t_sat1, p1)["liquid"]["h"]
    else:
        temp = t_c + T0
        if temp < T_TRIPLE or temp > t_sat1 + 1e-9:
            raise CalcError(
                "invalid_value",
                f"The condensate temperature must lie between 0.01 °C and the saturation temperature at the "
                f"upstream pressure ({t_sat1 - T0:.1f} °C).",
                hint="Leave condensate_temperature out for saturated condensate.",
            )
        h1 = region1(min(temp, t_sat1), p1)["h"]
    t_sat2 = saturation_temperature(p2)
    sat2 = saturation_state(t_sat2, p2)
    x = (h1 - sat2["liquid"]["h"]) / sat2["h_fg"]
    if x <= 0.0:
        x = 0.0
        ctx.warn(
            "no_flashing",
            "The condensate is at or below the saturation temperature of the flash pressure, so none of it flashes.",
        )
    out = {
        "flash_fraction": x * 100.0,
        "upstream_enthalpy": h1,
        "flash_liquid_enthalpy": sat2["liquid"]["h"],
        "flash_evaporation_enthalpy": sat2["h_fg"],
        "flash_temperature": t_sat2 - T0,
    }
    flow = v["condensate_flow"]
    if flow is not None:
        out["flash_steam_flow"] = x * flow
        out["remaining_condensate_flow"] = (1.0 - x) * flow
        out["flash_steam_volume_flow"] = x * flow * sat2["vapour"]["v"]
    return out


def _pressure(name, text, symbol):
    return Param(name, text, unit="kPa", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Flash steam from condensate",
        version="1.0.0",
        summary=(
            "Fraction of hot condensate that flashes to steam when it is let down to a lower pressure, from "
            "the enthalpy balance x = (h_1 − h_f2)/h_fg2 with IAPWS-IF97 properties; with a condensate flow "
            "it also gives the flash steam mass and volume flow and the remaining condensate."
        ),
        keywords=(
            "flash steam",
            "condensate flashing",
            "flash vessel",
            "flash steam percentage",
            "steam trap discharge",
            "闪蒸蒸汽量",
            "凝结水闪蒸",
            "闪蒸罐",
        ),
        inputs=(
            _pressure("upstream_pressure", "Absolute pressure of the condensate before let-down.", "p_1"),
            _pressure("flash_pressure", "Absolute pressure in the flash vessel or condensate line.", "p_2"),
            Param(
                "condensate_temperature",
                "Temperature of the condensate before let-down. Optional: saturated condensate at the "
                "upstream pressure is assumed when omitted.",
                unit="degC",
                symbol="T_1",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "condensate_flow",
                "Mass flow of condensate before let-down. Optional.",
                unit="kg/h",
                symbol="ṁ",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("flash_fraction", "Mass fraction of the condensate that flashes.", "percent", "x"),
            Output("flash_steam_flow", "Mass flow of flash steam.", "kg/h", "ṁ_s"),
            Output("remaining_condensate_flow", "Mass flow of condensate left.", "kg/h", "ṁ_c"),
            Output("flash_steam_volume_flow", "Volume flow of flash steam at the flash pressure.", "m**3/h", "Q_s"),
            Output("flash_temperature", "Saturation temperature at the flash pressure.", "degC", "T_2"),
            Output("upstream_enthalpy", "Enthalpy of the condensate before let-down.", "kJ/kg", "h_1"),
            Output("flash_liquid_enthalpy", "Saturated liquid enthalpy at the flash pressure.", "kJ/kg", "h_f2"),
            Output("flash_evaporation_enthalpy", "Latent heat at the flash pressure.", "kJ/kg", "h_fg2"),
        ),
        formulas=(
            "x = (h_1 − h_f2)/h_fg2",
            "ṁ_s = x·ṁ",
            "ṁ_c = (1 − x)·ṁ",
            "Q_s = ṁ_s·v_g2",
        ),
        assumptions=(
            "Adiabatic let-down with no work and negligible kinetic energy: enthalpy is conserved.",
            "The flash steam is dry saturated and the remaining condensate is saturated at the flash pressure.",
            "Without a condensate temperature, the condensate is saturated liquid at the upstream pressure.",
        ),
        limitations=(
            "Heat loss from the line or vessel reduces the flash steam; it is not included.",
            "Live steam blown through traps adds to the vapour flow and is not included.",
            "Pressures from 0.6117 kPa to 16.53 MPa absolute.",
            "Sizing of the flash vessel and of the two-phase condensate line is not covered "
            "(mechanical/P-423 gives a homogeneous two-phase pressure drop).",
        ),
        sources=(BALANCE, IF97),
        related=("mechanical/P-123", "mechanical/P-423", "mechanical/P-414"),
        formula=_formula,
    )
)
