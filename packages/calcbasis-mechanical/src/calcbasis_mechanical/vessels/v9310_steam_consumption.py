"""mechanical/V-9310 — steam consumption and condensate flow of a steam-heated exchanger."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p123_steam_properties import (
    P_SAT_MAX,
    P_SAT_MIN,
    T0,
    region1,
    saturation_state,
    saturation_temperature,
)

CALC_ID = "mechanical/V-9310"

BALANCE = Source(
    title="Heat balance of condensing steam (thermodynamics), with saturation properties from IAPWS-IF97 as "
    "implemented in mechanical/P-123",
    license_status="public_domain",
    note="Each kilogram of steam of dryness x that condenses at the steam-space pressure gives up x·h_fg; "
    "condensate that is cooled below saturation before it leaves gives up the difference of liquid "
    "enthalpy as well. Steam flow = duty / heat given up per kilogram. The latent heat is taken at the "
    "pressure in the steam space of the exchanger, after the control valve, not at the boiler pressure. "
    "The steam table values are those of mechanical/P-123 (IAPWS-IF97 regions 1, 2 and 4).",
)


def _formula(v, ctx):
    p = v["steam_pressure"] / 1000.0  # MPa
    if not P_SAT_MIN <= p <= P_SAT_MAX:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steam pressure is outside the saturation range covered (0.6117 kPa to 16.53 MPa).",
            hint="steam_pressure is the absolute pressure in the steam space.",
        )
    t_sat = saturation_temperature(p)
    state = saturation_state(t_sat, p)
    x, sub = v["dryness_fraction"], v["condensate_subcooling"]
    heat = x * state["h_fg"]  # kJ/kg
    liquid = state["liquid"]
    out = {"saturation_temperature": t_sat - T0, "latent_heat": state["h_fg"]}
    if sub:
        if t_sat - sub < T0 + 0.01:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a subcooling of {sub:g} K would take the condensate below freezing.",
                hint="condensate_subcooling is the temperature drop of the condensate below saturation.",
            )
        liquid = region1(t_sat - sub, p)
        heat += state["liquid"]["h"] - liquid["h"]
    flow = v["heat_duty"] / heat  # kg/s
    out.update(
        steam_flow=flow * 3600.0,
        heat_per_mass=heat,
        condensate_volume_flow=flow * liquid["v"] * 3.6e6,
        condensate_temperature=t_sat - T0 - (sub or 0.0),
    )
    if x < 0.9:
        ctx.warn(
            "wet_steam",
            f"A dryness fraction of {x:g} is low for heating steam: fit a separator and trap the supply line.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steam consumption and condensate flow of a steam heater",
        version="1.0.0",
        summary=(
            "Steam flow needed for a heat duty when the steam condenses at a given pressure, from the latent "
            "heat at that pressure, the dryness of the steam and any subcooling of the condensate; also the "
            "condensate flow for sizing the trap and return line."
        ),
        keywords=(
            "steam consumption",
            "steam flow for heating",
            "condensate load",
            "latent heat",
            "steam heater",
            "steam trap load",
            "蒸汽耗量",
            "蒸汽用量",
            "冷凝水量",
            "蒸汽加热",
            "汽化潜热",
        ),
        inputs=(
            Param(
                "heat_duty",
                "Heat to be delivered to the process, including any heat loss to be covered (mechanical/V-9001).",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steam_pressure",
                "Absolute pressure in the steam space of the exchanger (after the control valve).",
                unit="kPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dryness_fraction",
                "Dryness fraction of the steam entering: 1 for dry saturated steam, typically 0.95 to 0.98 "
                "from a boiler without superheat. No default.",
                symbol="x",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "condensate_subcooling",
                "Temperature drop of the condensate below saturation before it leaves the exchanger (optional; "
                "left out, the condensate leaves at saturation, as with a float trap).",
                unit="delta_degC",
                symbol="ΔT_sub",
                required=False,
                hard_min=0.0,
                hard_max=300.0,
            ),
        ),
        outputs=(
            Output("steam_flow", "Steam consumption, equal to the condensate mass flow.", "kg/h", "m_s"),
            Output("condensate_volume_flow", "Volume flow of the condensate at its leaving temperature.", "L/h", "V_c"),
            Output("saturation_temperature", "Saturation temperature at the steam pressure.", "degC", "T_s"),
            Output("latent_heat", "Latent heat of condensation at the steam pressure.", "kJ/kg", "h_fg"),
            Output("heat_per_mass", "Heat given up by each kilogram of steam.", "kJ/kg", "q"),
            Output(
                "condensate_temperature", "Temperature of the condensate leaving.", "degC", "T_c", intermediate=True
            ),
        ),
        formulas=(
            "q = x·h_fg + (h_f − h_c)",
            "m_s = Q/q",
            "V_c = m_s·v_c",
        ),
        assumptions=(
            "Saturated (or wet) steam condensing at constant pressure; no superheat.",
            "Steady duty. Flash steam formed after the trap is not counted (mechanical/P-415).",
        ),
        limitations=(
            "Start-up loads are higher: the metal and the cold product have to be heated first "
            "(mechanical/P-417 for steam mains, mechanical/V-9602 for batch heating).",
            "Superheated supply steam gives slightly more heat per kilogram than this; the difference is "
            "usually a few per cent and is on the safe side for the steam supply.",
        ),
        sources=(BALANCE,),
        related=("mechanical/P-123", "mechanical/V-9001", "mechanical/P-415", "mechanical/P-417", "mechanical/V-9301"),
        formula=_formula,
    )
)
