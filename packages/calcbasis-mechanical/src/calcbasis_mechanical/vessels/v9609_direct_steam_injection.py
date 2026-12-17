"""mechanical/V-9609 — heating a liquid by direct steam injection."""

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

CALC_ID = "mechanical/V-9609"

BALANCE = Source(
    title="Heat and mass balance of steam condensing into a liquid (thermodynamics), with steam properties "
    "from IAPWS-IF97 as implemented in mechanical/P-123",
    license_status="public_domain",
    note="Injected steam condenses and its condensate stays in the liquid at the final temperature, so each "
    "kilogram gives up h_steam − h_w(T2), where h_steam = h_f + x·h_fg at the steam pressure and h_w(T2) is "
    "the enthalpy of liquid water at the final temperature. Steam flow = liquid flow × c_p × (T2 − T1) / "
    "(h_steam − h_w(T2)). Textbook balance; steam table values are those of mechanical/P-123.",
)


def _formula(v, ctx):
    p = v["steam_pressure"] / 1000.0
    if not P_SAT_MIN <= p <= P_SAT_MAX:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steam pressure is outside the saturation range covered (0.6117 kPa to 16.53 MPa).",
            hint="steam_pressure is the absolute pressure of the steam at the injector.",
        )
    t1, t2 = v["inlet_temperature"], v["outlet_temperature"]
    t_sat = saturation_temperature(p)
    if t2 <= t1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final temperature ({t2:g} °C) is not above the initial temperature ({t1:g} °C).",
            hint="Steam injection only heats.",
        )
    if t2 + T0 >= t_sat:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the final temperature ({t2:g} °C) is not below the "
            f"saturation temperature of the steam ({t_sat - T0:.1f} °C), so the steam cannot condense.",
            hint="Raise the steam pressure or lower the final temperature.",
        )
    state = saturation_state(t_sat, p)
    h_steam = state["liquid"]["h"] + v["dryness_fraction"] * state["h_fg"]
    h_final = region1(t2 + T0, p)["h"]
    heat = h_steam - h_final  # kJ/kg
    duty = v["liquid_flow"] * v["specific_heat"] * (t2 - t1) / 1000.0  # kW
    steam = duty / heat  # kg/s
    return {
        "steam_flow": steam * 3600.0,
        "heat_duty": duty,
        "outlet_flow": v["liquid_flow"] + steam,
        "dilution": steam / v["liquid_flow"],
        "heat_per_mass": heat,
        "steam_saturation_temperature": t_sat - T0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Direct steam injection heating",
        version="1.0.0",
        summary=(
            "Steam needed to heat a stream of water or a water-like liquid by injecting steam into it, with "
            "the duty, the flow leaving including the condensate, and the dilution."
        ),
        keywords=(
            "direct steam injection",
            "steam sparging",
            "live steam heating",
            "steam consumption",
            "condensate dilution",
            "直接蒸汽加热",
            "蒸汽直接注入",
            "蒸汽喷射加热",
            "蒸汽耗量",
            "稀释",
        ),
        inputs=(
            Param(
                "liquid_flow",
                "Mass flow of the liquid to be heated (for a batch, the mass divided by the heating time).",
                unit="kg/s",
                symbol="ṁ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_heat",
                "Mean specific heat of the liquid between the two temperatures.",
                unit="J/(kg*K)",
                symbol="c_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Liquid temperature before heating.",
                unit="degC",
                symbol="T_1",
                hard_min=0.0,
                hard_max=340.0,
            ),
            Param(
                "outlet_temperature",
                "Liquid temperature after heating.",
                unit="degC",
                symbol="T_2",
                hard_min=0.0,
                hard_max=340.0,
            ),
            Param(
                "steam_pressure",
                "Absolute pressure of the steam at the injector.",
                unit="kPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dryness_fraction",
                "Dryness fraction of the steam: 1 for dry saturated steam, typically 0.95 to 0.98 from a boiler "
                "without superheat. No default.",
                symbol="x",
                hard_min=0.5,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("steam_flow", "Steam to inject.", "kg/h", "ṁ_s"),
            Output("heat_duty", "Heat taken up by the liquid.", "kW", "Q"),
            Output("outlet_flow", "Liquid leaving, condensate included.", "kg/s", "ṁ_2"),
            Output("dilution", "Condensate added per unit of liquid.", "1", "ṁ_s/ṁ"),
            Output("heat_per_mass", "Heat given up per kilogram of steam.", "kJ/kg", "Δh", intermediate=True),
            Output(
                "steam_saturation_temperature",
                "Saturation temperature of the steam.",
                "degC",
                "T_sat",
                intermediate=True,
            ),
        ),
        formulas=(
            "Q = ṁ·c_p·(T_2 − T_1)",
            "ṁ_s = Q/(h_f + x·h_fg − h_w(T_2))",
            "ṁ_2 = ṁ + ṁ_s",
        ),
        assumptions=(
            "All the steam condenses; the condensate leaves with the liquid at the final temperature and has "
            "the enthalpy of water; no heat loss.",
        ),
        limitations=(
            "Saturated or wet steam only; heat losses, the heat capacity of the vessel in a batch, and the "
            "pressure needed at the injector are not included.",
            "The liquid is diluted by the condensate: check that the process accepts it.",
        ),
        sources=(BALANCE,),
        related=("mechanical/V-9310", "mechanical/P-123", "mechanical/V-9001", "mechanical/V-9602"),
        formula=_formula,
    )
)
