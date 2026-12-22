"""mechanical/F-9210 — time to fill or empty an air tank through a valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import KELVIN, gauge
from ._oil import ATMOSPHERE, positive
from .f9201_pneumatic_valve_flow import ISO6358_PREVIEW, MATHWORKS_ISO6358, T_REF

CALC_ID = "mechanical/F-9210"

TANK = Source(
    title="CalcBasis derivation: ideal gas in a tank at constant temperature with the flow equations of ISO 6358",
    license_status="own_derivation",
    note="Both parts, with choked and with subsonic flow, are integrated in closed form.",
)
EPJ_TANK = Source(
    title="Paper on charging and discharging of an air tank through a valve (EPJ Web of Conferences 25, 01096)",
    publisher="EDP Sciences",
    license_status="method_cited",
    year=2012,
    url="https://www.epj-conferences.org/articles/epjconf/pdf/2012/07/epjconf_EFM2011_01096.pdf",
    note="Read for the same model: ideal gas at constant temperature with the choked and the subsonic flow of ISO 6358.",
)


def _charge(p1: float, start: float, end: float, b: float) -> float:
    """Integral of dp/(p1·ψ) from start to end at a constant supply pressure p1."""
    limit = b * p1
    total = max(0.0, min(end, limit) - start) / p1
    if end > limit:

        def angle(p: float) -> float:
            return math.asin(min(1.0, (p / p1 - b) / (1.0 - b)))

        total += (1.0 - b) * (angle(end) - angle(max(start, limit)))
    return total


def _discharge(p2: float, start: float, end: float, b: float) -> float:
    """Integral of dp/(p·ψ) from end to start against a constant pressure p2."""
    limit = p2 / b if b > 0.0 else math.inf
    total = math.log(start / max(end, limit)) if start > limit else 0.0
    if end < limit:
        # x = p2/p = b + (1 − b)·sin θ turns the integral into (1 − b)·dθ/x
        def angle(p: float) -> float:
            return math.asin(min(1.0, max(0.0, (p2 / p - b) / (1.0 - b))))

        a, z = angle(min(start, limit)), angle(end)
        steps = 200
        width = (z - a) / steps
        for i in range(steps + 1):
            weight = 1.0 if i in (0, steps) else (4.0 if i % 2 else 2.0)
            total += weight * width / 3.0 * (1.0 - b) / (b + (1.0 - b) * math.sin(a + i * width))
    return total


def _formula(v, ctx):
    patm, b = v["atmospheric_pressure"], v["critical_pressure_ratio"]
    start, end, other = (v[n] + patm for n in ("start_pressure", "end_pressure", "outside_pressure"))
    filling = v["process"] == "fill"
    if filling != (end > start) or end == start:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the end pressure must be {'above' if filling else 'below'} the start pressure to "
            f"{v['process']} the tank. No result is returned.",
            hint="Check that the two pressures were not swapped.",
        )
    if (filling and end > other) or (not filling and end < other):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the tank cannot get past the pressure on the other side of the valve.",
            hint="outside_pressure is the supply pressure when filling and the outlet pressure when emptying.",
        )
    heat = math.sqrt((v["air_temperature"] + KELVIN) / T_REF)
    constant = v["tank_volume"] / (v["sonic_conductance"] * heat)  # s
    time = constant * (_charge(other, start, end, b) if filling else _discharge(other, start, end, b))
    out = {
        "time": time,
        "free_air": v["tank_volume"] * abs(end - start) / heat**2,
        "time_constant": constant,
    }
    if b > 0.0:
        out["critical_tank_pressure"] = (b * other if filling else other / b) - patm
    if filling:
        out["time_without_heat"] = time / 1.4
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Time to fill or empty a compressed air tank through a valve",
        version="1.0.0",
        summary=(
            "Time in which an air tank reaches a wanted pressure when it is filled from a supply or emptied through a "
            "valve or a tube with known sonic conductance C and critical pressure ratio b, with the free air that "
            "flows."
        ),
        keywords=(
            "tank filling time",
            "tank charging time",
            "tank discharge time",
            "blowdown time",
            "receiver filling",
            "exhaust time",
            "ISO 6358",
            "储气罐充气时间",
            "放气时间",
            "容器充气",
            "排气时间",
            "气罐放气",
        ),
        inputs=(
            Param(
                "process",
                "fill: from a supply into the tank. empty: from the tank to a lower pressure.",
                kind="choice",
                choices=("fill", "empty"),
            ),
            positive("tank_volume", "Volume of the tank with its pipes.", "L", "V"),
            gauge("start_pressure", "Pressure in the tank at the start.", "p_a"),
            gauge("end_pressure", "Pressure in the tank at the end.", "p_e"),
            gauge(
                "outside_pressure",
                "Pressure on the other side of the valve: the supply when filling, the outlet when emptying (0 into "
                "the open).",
                "p_o",
            ),
            positive(
                "sonic_conductance",
                "Sonic conductance C of valve and tubes together, in dm³/(s·bar), which is L/(s·bar).",
                "L/(s*bar)",
                "C",
            ),
            Param(
                "critical_pressure_ratio",
                "Critical pressure ratio b, between 0 and 1.",
                symbol="b",
                hard_min=0.0,
                hard_max=0.99,
                soft_max=0.53,
                range_reason="0.528 is the value of an ideal nozzle; valves lie below it",
            ),
            Param(
                "air_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="reference temperature of ISO 6358",
                hard_min=-KELVIN,
                hard_min_exclusive=True,
                soft_min=-40.0,
                soft_max=100.0,
                range_reason="unusual for compressed air; check the unit",
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("time", "Time at constant temperature.", "s", "t"),
            Output("time_without_heat", "Time to fill when no heat gets out, the lower limit.", "s", "t_ad"),
            Output("free_air", "Free air (20 °C, 1 bar) that flows.", "L", "V_n"),
            Output(
                "critical_tank_pressure",
                "Gauge pressure in the tank at which the flow turns from choked to subsonic.",
                "bar",
                "p_c",
            ),
            Output("time_constant", "Volume over conductance.", "s", "τ", intermediate=True),
        ),
        formulas=(
            "τ = V/(C·1 bar·√(T/T_0)), T_0 = 293.15 K, absolute pressures below",
            "fill, p ≤ b·p_o: t = τ·Δp/p_o",
            "fill, p > b·p_o: t = τ·(1 − b)·Δ arcsin[(p/p_o − b)/(1 − b)]",
            "empty, p ≥ p_o/b: t = τ·ln(p_a/p_e)",
            "empty, p < p_o/b: t = τ·∫(1 − b)·dθ/[b + (1 − b)·sin θ], p_o/p = b + (1 − b)·sin θ",
            "t_ad = t/1.4, V_n = V·|p_e − p_a|/1 bar·T_0/T",
        ),
        assumptions=(
            "The air in the tank keeps its temperature, and the supply its pressure.",
            "Ideal gas.",
        ),
        limitations=(
            "A fast change heats or cools the air: the pressure then reaches its value earlier and drifts back "
            "afterwards.",
            "The last bit up to the pressure of the supply takes long; aim a little below it.",
        ),
        sources=(TANK, EPJ_TANK, MATHWORKS_ISO6358, ISO6358_PREVIEW),
        related=("mechanical/F-9201", "mechanical/F-9303", "mechanical/F-9504", "mechanical/P-419"),
        formula=_formula,
    )
)
