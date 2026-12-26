"""mechanical/N-2206 — load of outdoor air through leaks."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    NPTEL_LOADS,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    humidity_from,
    missing,
    volume,
)

CALC_ID = "mechanical/N-2206"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    ti, wi = humidity_from(CALC_ID, v, "room_", pressure)
    to, wo = humidity_from(CALC_ID, v, "outdoor_", pressure)
    out = {}
    if (v["air_changes"] is None) == (v["test_flow"] is None):
        raise missing(CALC_ID, "give either air changes or the leakage of a test.", "Leave the other one out.")
    if v["air_changes"] is not None:
        flow = v["air_changes"] * v["volume"]
    else:
        drive = v["wind_pressure"] + v["stack_pressure"] + v["fan_pressure"]
        out["pressure_difference"] = drive
        if drive <= 0.0:
            ctx.warn("no_inflow", "The pressure indoors is not below that outdoors: no air enters.")
        flow = v["test_flow"] * (max(drive, 0.0) / v["test_pressure"]) ** v["exponent"]
    mass = 1000.0 * flow / 3600.0 / volume(to, wo, pressure)  # g/s
    sensible = mass * (1.006 + 1.86 * wo) * (to - ti)
    latent = mass * (wo - wi) * (2501.0 + 1.86 * ti)
    return {
        **out,
        "flow": flow,
        "total": sensible + latent,
        "sensible": sensible,
        "latent": latent,
        "resulting_changes": flow / v["volume"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Outdoor air through leaks: flow by air changes or pressure, and its load",
        version="1.0.0",
        summary=(
            "Outdoor air that leaks into a room or building, from air changes or from the pressures of wind, warm "
            "air and ventilation over the leaks, with the sensible and latent load."
        ),
        keywords=(
            "infiltration load",
            "air change method",
            "crack method pressure difference",
            "air leakage cooling load",
            "building pressurization",
            "渗透风量",
            "换气次数法",
            "渗透冷负荷",
            "缝隙法",
            "漏风负荷",
        ),
        inputs=(
            Param(
                "volume",
                "Volume of the room or building.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_changes",
                "Air changes per hour by leaks: about 0.2 to 0.5 for tight, 2 for leaky buildings.",
                unit="1/h",
                symbol="n_a",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "test_flow",
                "Leakage at the test pressure, for the pressure method, see mechanical/N-3401.",
                unit="m**3/h",
                symbol="L_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "test_pressure",
                "Pressure of the test.",
                unit="Pa",
                symbol="p_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=50.0,
                default_reason="usual pressure of a blower door",
            ),
            Param(
                "exponent",
                "Exponent of the leaks.",
                symbol="n_e",
                hard_min=0.4,
                hard_max=1.0,
                default=0.65,
                default_reason="usual for buildings",
            ),
            Param(
                "wind_pressure",
                "Pressure of the wind on the leaks, outdoors above indoors.",
                unit="Pa",
                symbol="Δp_w",
                hard_min=-1000.0,
                hard_max=1000.0,
                default=0.0,
                default_reason="no wind",
            ),
            Param(
                "stack_pressure",
                "Pressure by the difference of temperature, outdoors above indoors.",
                unit="Pa",
                symbol="Δp_s",
                hard_min=-1000.0,
                hard_max=1000.0,
                default=0.0,
                default_reason="low building",
            ),
            Param(
                "fan_pressure",
                "Pressure by the ventilation, negative when the building is kept above the pressure outdoors.",
                unit="Pa",
                symbol="Δp_b",
                hard_min=-1000.0,
                hard_max=1000.0,
                default=0.0,
                default_reason="balanced ventilation",
            ),
            *air_inputs("room_", "air in the room", "_i"),
            *air_inputs("outdoor_", "outdoor air", "_o"),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("flow", "Outdoor air that enters.", "m**3/h", "L_i"),
            Output("total", "Load of this air; negative in winter.", "W", "Q_i"),
            Output("sensible", "Sensible part.", "W", "Q_s"),
            Output("latent", "Latent part.", "W", "Q_l"),
            Output("pressure_difference", "Pressure over the leaks.", "Pa", "Δp"),
            Output("resulting_changes", "Air changes per hour.", "1/h", "n_r"),
        ),
        formulas=(
            "L_i = n_a·V_r",
            "Δp = Δp_w + Δp_s + Δp_b",
            "L_i = L_t·(Δp/p_t)^n_e, 0 for Δp ≤ 0",
            "m_a = ρ_o·L_i/3600",
            "Q_s = 1000·m_a·(1.006 + 1.86·W_o)·(t_o − t_i)",
            "Q_l = 1000·m_a·(W_o − W_i)·(2501 + 1.86·t_i)",
            "Q_i = Q_s + Q_l, n_r = L_i/V_r",
        ),
        assumptions=(
            "ρ_o is the mass of dry air per volume of outdoor air.",
            "All leaks see the same pressure.",
        ),
        limitations=(
            (
                "Real leaks lie on several sides: air enters on one and leaves on the other, so only part of the "
                "leaks takes air in."
            ),
            "Air through open doors is not included.",
            "For heating to the Chinese code see mechanical/N-2003.",
        ),
        sources=(
            NPTEL_LOADS,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-2003",
            "mechanical/N-3401",
            "mechanical/N-2110",
        ),
        formula=_formula,
    )
)
