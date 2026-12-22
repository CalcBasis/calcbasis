"""mechanical/F-8112 — prefill valve of a press."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import pressure
from ._oil import positive
from ._throttle import rated_drop, rated_flow

G = 9.80665

CALC_ID = "mechanical/F-8112"

PREFILL = Source(
    title="CalcBasis derivation: ram that draws its oil through a prefill valve",
    license_status="own_derivation",
    note="Continuity at the ram and the energy balance from the oil level in the tank to the cylinder.",
)


def _formula(v, ctx):
    area = math.pi / 4.0 * v["ram_diameter"] ** 2 / 100.0  # cm²
    demand = 6.0 * area * v["approach_speed"]  # L/min
    through = demand - v["pump_flow"]
    if through <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pump fills the ram alone: no prefill valve is needed. No result is returned.",
            hint="Compare pump_flow with the flow of the ram at approach speed.",
        )
    head = v["tank_pressure"] + v["density"] * G * v["oil_level_height"] / 1e5  # bar
    drop = v["rated_pressure_drop"] * (through / v["rated_flow"]) ** 2
    inside = head - drop
    least = -v["allowed_vacuum"]
    room = head - least
    if room <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the oil stands too low: even without flow the pressure is below the allowed one. No result is "
            "returned.",
            hint="Raise the tank above the ram or pressurize it.",
        )
    if inside < least - 1e-9:
        ctx.warn(
            "ram_is_not_filled",
            "The pressure in the ram falls too low: air comes out of the oil and pressing starts late.",
        )
    greatest = v["rated_flow"] * math.sqrt(room / v["rated_pressure_drop"])
    out = {
        "ram_flow": demand,
        "valve_flow": through,
        "valve_drop": drop,
        "ram_pressure": inside,
        "needed_rated_flow": through * math.sqrt(v["rated_pressure_drop"] / room),
        "greatest_speed": (greatest + v["pump_flow"]) / (6.0 * area),
        "holding_back_force": -inside * area / 100.0,
        "pressing_speed": 1000.0 * v["pump_flow"] / (6.0 * area),
    }
    if v["press_force"] is not None:
        out["pressing_pressure"] = 100.0 * v["press_force"] / area
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Press prefill valve: filling flow, valve size and pressure in the ram",
        version="1.0.0",
        summary=(
            "Flow that a press ram draws through its prefill valve during the fast approach, the pressure left in "
            "the ram, the rated flow the valve needs so that the oil column does not break, and the highest "
            "approach speed."
        ),
        keywords=(
            "prefill valve size",
            "press fast approach filling",
            "ram cavitation during approach",
            "suction valve press",
            "prefill flow",
            "充液阀",
            "充液阀通径",
            "压机快降充液",
            "主缸吸空",
            "快速下行",
        ),
        inputs=(
            positive("ram_diameter", "Diameter of the ram or piston that is filled.", "mm", "D"),
            positive("approach_speed", "Speed of the fast approach.", "m/s", "v"),
            rated_flow("Rated flow of the prefill valve at the pressure drop below."),
            rated_drop("Pressure drop at the rated flow; add that of a filling line."),
            Param(
                "oil_level_height",
                "Height of the oil level above the ram; negative when the tank stands lower.",
                unit="m",
                symbol="h",
                required=False,
                default=0.0,
                default_reason="level with the ram",
                soft_min=-10.0,
                soft_max=20.0,
                range_reason="tanks stand on or next to the press; check the unit",
            ),
            pressure(
                "tank_pressure",
                "Gauge pressure of the air in the tank.",
                "p_T",
                required=False,
                default=0.0,
                default_reason="vented tank",
            ),
            Param(
                "allowed_vacuum",
                "Vacuum allowed in the ram, as a positive number below the atmosphere.",
                unit="bar",
                symbol="p_V",
                required=False,
                default=0.2,
                default_reason="reserve against air release, an assumption",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "pump_flow",
                "Flow of the pump into the ram.",
                unit="L/min",
                symbol="Q_P",
                required=False,
                default=0.0,
                default_reason="all oil through the prefill valve",
                hard_min=0.0,
            ),
            positive("press_force", "Pressing force, to get the pressure.", "kN", "F", required=False),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("valve_flow", "Flow through the prefill valve.", "L/min", "Q_F"),
            Output("ram_flow", "Flow the ram takes up.", "L/min", "Q_K"),
            Output("needed_rated_flow", "Rated flow the valve needs.", "L/min", "Q_Nw"),
            Output("valve_drop", "Pressure drop of the valve.", "bar", "Δp"),
            Output("ram_pressure", "Gauge pressure in the ram; negative is a vacuum.", "bar", "p_K"),
            Output("greatest_speed", "Highest approach speed with this valve.", "m/s", "v_max"),
            Output("holding_back_force", "Force of the vacuum against the approach; negative helps it.", "kN", "F_V"),
            Output("pressing_speed", "Speed after the valve has closed, with the pump alone.", "mm/s", "v_P"),
            Output("pressing_pressure", "Pressure at the pressing force.", "bar", "p"),
        ),
        formulas=(
            "A = π·D²/4, Q_K = A·v, Q_F = Q_K − Q_P",
            "Δp = Δp_N·(Q_F/Q_N)²",
            "p_K = p_T + ρ·g·h − Δp",
            "Q_Nw = Q_F·√[Δp_N/(p_T + ρ·g·h + p_V)]",
            "v_max = {Q_N·√[(p_T + ρ·g·h + p_V)/Δp_N] + Q_P}/A",
            "F_V = −p_K·A, v_P = Q_P/A, p = F/A",
        ),
        assumptions=(
            (
                "Steady approach and turbulent flow in the valve; the speed of the oil at the level in the tank "
                "is small."
            ),
        ),
        limitations=(
            ("Speeding up the oil in a long filling line needs pressure of its own."),
            ("Before the return stroke the pressed oil must be let down slowly: see mechanical/F-8103."),
        ),
        sources=(PREFILL,),
        related=(
            "mechanical/F-8103",
            "mechanical/F-4002",
            "mechanical/F-2007",
            "mechanical/F-3003",
        ),
        formula=_formula,
    )
)
