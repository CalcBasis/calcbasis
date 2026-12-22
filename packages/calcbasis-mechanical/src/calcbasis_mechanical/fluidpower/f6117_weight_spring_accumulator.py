"""mechanical/F-6117 — weight-loaded and spring-loaded accumulators."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-6117"

G = 9.80665

PLUNGER = Source(
    title="CalcBasis derivation: plunger under a weight or a spring",
    license_status="own_derivation",
    note="Pressure from the balance at the plunger; the energy is the pressure times the volume, added up over the stroke.",
)


def _formula(v, ctx):
    area = math.pi * v["plunger_diameter"] ** 2 / 400.0  # cm²
    stroke = v["stroke"]
    if v["load_kind"] == "weight":
        if v["mass"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a weight needs mass.", hint="Mass of weight and plunger.")
        low = high = G * v["mass"] / (10.0 * area)
    else:
        if v["spring_rate"] is None or v["preload_force"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a spring needs spring_rate and preload_force.",
                hint="The preload is the force of the spring with the plunger at its lower stop.",
            )
        low = v["preload_force"] / (10.0 * area)
        high = (v["preload_force"] + v["spring_rate"] * stroke) / (10.0 * area)
    volume = area * stroke / 10000.0  # L
    energy = 0.1 * volume * (low + high) / 2.0  # kJ
    out = {
        "lowest_pressure": low,
        "highest_pressure": high,
        "oil_volume": volume,
        "energy": energy,
    }
    if v["flow"] is not None:
        out["discharge_time"] = 60.0 * volume / v["flow"]
        out["mean_power"] = energy / out["discharge_time"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Weight-loaded and spring-loaded accumulators: pressure, volume and energy",
        version="1.0.0",
        summary=(
            "Pressure, oil volume and stored energy of an accumulator whose plunger carries a weight or a spring, "
            "with the time and power of its discharge."
        ),
        keywords=(
            "weight loaded accumulator",
            "spring loaded accumulator",
            "dead weight accumulator",
            "gravity accumulator",
            "重锤式蓄能器",
            "弹簧式蓄能器",
            "重力蓄能器",
            "弹簧蓄能器压力",
        ),
        inputs=(
            Param(
                "load_kind",
                "weight: the pressure stays the same. spring: it falls as the oil goes out.",
                kind="choice",
                choices=("weight", "spring"),
            ),
            positive("plunger_diameter", "Diameter of plunger or piston.", "mm", "D"),
            positive("stroke", "Stroke of the plunger.", "mm", "s"),
            positive("mass", "Weight with the plunger.", "kg", "m", required=False),
            positive("spring_rate", "Rate of the spring.", "N/mm", "c", required=False),
            Param(
                "preload_force",
                "Force of the spring when the accumulator is empty.",
                unit="N",
                symbol="F_0",
                required=False,
                hard_min=0.0,
            ),
            positive("flow", "Flow taken out.", "L/min", "Q", required=False),
        ),
        outputs=(
            Output("highest_pressure", "Pressure when full.", "bar", "p_2"),
            Output("lowest_pressure", "Pressure just before empty.", "bar", "p_1"),
            Output("oil_volume", "Oil stored.", "L", "V"),
            Output("energy", "Energy stored.", "kJ", "E"),
            Output("discharge_time", "Time until empty.", "s", "t"),
            Output("mean_power", "Mean power of the discharge.", "kW", "P"),
        ),
        formulas=(
            "A = π·D²/4, V = A·s",
            "weight: p_1 = p_2 = m·g/A",
            "spring: p_1 = F_0/A, p_2 = (F_0 + c·s)/A",
            "E = V·(p_1 + p_2)/2",
            "t = V/Q, P = E/t",
        ),
        assumptions=(
            ("The plunger moves without friction, and the weight moves slowly."),
            ("The spring follows a straight line."),
        ),
        limitations=(
            ("Friction of the seal raises the pressure while filling and lowers it while emptying."),
            ("When the flow stops suddenly, a heavy weight causes a pressure peak: see mechanical/F-8203."),
        ),
        sources=(PLUNGER,),
        related=(
            "mechanical/F-6101",
            "mechanical/F-6103",
            "mechanical/F-8203",
            "mechanical/F-3010",
        ),
        formula=_formula,
    )
)
