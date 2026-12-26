"""mechanical/Y-3206 — gap in electrochemical machining over time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FARADAY_CONSTANT, NPTEL_ECM, bisect, scope_error

CALC_ID = "mechanical/Y-3206"


def _formula(v, ctx):
    drive = v["voltage"] - v["overvoltage"]
    if drive <= 0.0:
        raise scope_error(CALC_ID, "the voltage does not cover the overvoltage.", "Raise the voltage.")
    # A/mm per volt over Ω·mm; g/mol / (C/mol) = g/(A·s); density in g/mm³; per minute
    constant = (
        60.0
        * v["current_efficiency"]
        * drive
        * v["equivalent_mass"]
        / (FARADAY_CONSTANT * v["density"] * 1.0e-6 * v["resistivity"])
    )
    start, time, feed = v["start_gap"], v["time"], v["feed_rate"]
    out = {"machining_constant": constant, "start_rate": constant / start}
    if feed == 0.0:
        gap = math.sqrt(start**2 + 2.0 * constant * time)
    else:
        steady = constant / feed
        first, elapsed = start / steady, feed * time / steady
        away = first - 1.0
        if abs(away) < 1e-12:
            gap, settled = steady, 0.0
        else:
            # y = ln(away/now) solves elapsed = away·(1 − e^(−y)) + y, which rises with y while the gap is positive
            share = bisect(lambda y: -away * math.expm1(-y) + y - elapsed, 0.0, elapsed + abs(away) + 1.0)
            gap = steady * (1.0 + away * math.exp(-share))
            goal = v["settled_share"] / 100.0
            wait = math.log(abs(away) / goal) if abs(away) > goal else 0.0
            settled = steady / feed * (-away * math.expm1(-wait) + wait)
        out |= {"steady_gap": steady, "settling_time": settled}
        if steady < 0.05:
            ctx.warn("short_circuit", "The steady gap is below 0.05 mm: a short circuit is likely; feed slower.")
    return out | {"gap": gap, "end_rate": constant / gap, "depth": feed * time + gap - start}


register(
    Calculation(
        id=CALC_ID,
        name="Gap in electrochemical machining over time",
        version="1.0.0",
        summary="Gap between tool and work in electrochemical machining after a time, with the tool standing still or fed at a constant rate, the steady gap, the depth dissolved and the time until the gap has settled.",
        keywords=(
            "electrochemical machining",
            "gap",
            "steady gap",
            "tool feed",
            "self regulating",
            "电解加工",
            "加工间隙",
            "平衡间隙",
            "阴极进给",
        ),
        inputs=(
            Param("start_gap", "Gap at the start.", unit="mm", symbol="h_0", hard_min=0.0, hard_min_exclusive=True),
            Param("time", "Time of machining.", unit="min", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "feed_rate",
                "Feed rate of the tool; 0 for a standing tool.",
                unit="mm/min",
                symbol="f",
                required=False,
                default=0.0,
                default_reason="standing tool",
                hard_min=0.0,
            ),
            Param(
                "voltage", "Voltage between tool and work.", unit="V", symbol="U", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("overvoltage", "Voltage lost at both electrodes.", unit="V", symbol="ΔU", hard_min=0.0),
            Param(
                "resistivity",
                "Resistivity of the electrolyte in the gap.",
                unit="ohm*mm",
                symbol="r_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "equivalent_mass",
                "Atomic mass over valency of the metal; mechanical/Y-3205 gives it for alloys.",
                unit="g/mol",
                symbol="M_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density", "Density of the metal.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "current_efficiency",
                "Share of the current that dissolves metal.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="no side reactions",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "settled_share",
                "Deviation from the steady gap that counts as settled.",
                unit="percent",
                symbol="q",
                required=False,
                default=5.0,
                default_reason="a common choice",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
        ),
        outputs=(
            Output("gap", "Gap after the time.", "mm", "h_1"),
            Output("steady_gap", "Gap that the process tends to.", "mm", "h_s"),
            Output("depth", "Depth dissolved from the work.", "mm", "s"),
            Output(
                "machining_constant", "Gap times the rate at which it grows with a standing tool.", "mm**2/min", "C"
            ),
            Output("start_rate", "Rate of dissolution at the start.", "mm/min", "v_0"),
            Output("end_rate", "Rate of dissolution at the end.", "mm/min", "v_1"),
            Output("settling_time", "Time until the gap is within the share of the steady gap.", "min", "t_s"),
        ),
        formulas=(
            "C = η·(U − ΔU)·M_e/(F·ρ·r_e)",
            "h_1 = √(h_0² + 2·C·t) without feed",
            "h_s = C/f",
            "f·t/h_s = (h_0 − h_1)/h_s + ln((h_0 − h_s)/(h_1 − h_s))",
        ),
        assumptions=("Even gap between parallel faces, with one resistivity and one overvoltage.",),
        limitations=(
            "Gas and heat change the resistivity along the gap.",
            "The oxide film of some metals keeps the current efficiency far below 1 at low current density.",
        ),
        sources=(NPTEL_ECM,),
        related=(
            "mechanical/Y-3205",
            "mechanical/Y-3207",
        ),
        formula=_formula,
    )
)
