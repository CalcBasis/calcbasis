"""mechanical/F-3009 — pressure a cylinder needs to accelerate or brake a mass."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import BORE, MECHANICS, ROD, ROD_FITS, areas, efficiency, exactly_one, pressure
from ._oil import positive

CALC_ID = "mechanical/F-3009"

ESPOSITO_CYLINDERS = Source(
    title="Worked examples of chapter 6, Hydraulic cylinders and cushioning devices, of A. Esposito, Fluid Power with "
    "Applications",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_With_Applications_by_A._Esposito/"
    "Chapter_6_Hydraulic_Cylinders_and_Cushioning_Devices.ipynb",
    note="Example 6.4 (lifting and accelerating a weight) was read in the companion notebook; the book itself was "
    "not read.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, ("time", "distance"), "Give the time or the distance over which the speed changes.")
    change = v["speed_change"]
    if given == "time":
        time = v["time"]
        acceleration, distance = change / time, change * time * 500.0
    else:
        distance = v["distance"]
        acceleration = change**2 / (2.0 * distance / 1000.0)
        time = change / acceleration
    a1, a2, _ = areas(v["bore_diameter"], v["rod_diameter"])
    drive, back = (a1, a2) if v["direction"] == "extend" else (a2, a1)
    inertia = v["mass"] * acceleration / 1000.0
    total = inertia + v["steady_load"]
    eta = v["cylinder_efficiency"]
    return {
        "working_pressure": 100.0 * total / (eta * drive) + v["back_pressure"] * back / drive,
        "inertia_pressure": 100.0 * inertia / (eta * drive),
        "total_force": total,
        "inertia_force": inertia,
        "acceleration": acceleration,
        "ramp_time": time,
        "ramp_distance": distance,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic cylinder pressure to accelerate a load",
        version="1.0.0",
        summary=(
            "Pressure a cylinder needs to bring a mass up to speed in a given time or distance, on top of the steady "
            "load and the back pressure. The acceleration is taken as constant. The inertia part alone also tells "
            "how much pressure has to be added or braked when the speed changes."
        ),
        keywords=(
            "acceleration",
            "inertia load",
            "acceleration pressure",
            "cylinder pressure",
            "ramp time",
            "moving mass",
            "加速压力",
            "惯性负载",
            "惯性力",
            "启动压力",
            "液压缸",
        ),
        inputs=(
            BORE,
            ROD,
            positive("mass", "Mass that is moved, with the piston and rod if they matter.", "kg", "m"),
            positive("speed_change", "Change of the speed, from rest the final speed.", "m/s", "v"),
            positive("time", "Time of the change. Give this or the distance.", "s", "t", required=False),
            positive(
                "distance",
                "Distance covered while accelerating from rest. Give this or the time.",
                "mm",
                "s",
                required=False,
            ),
            Param(
                "direction",
                "extend: the pressure acts on the piston side; retract: on the rod side.",
                kind="choice",
                choices=("extend", "retract"),
                required=False,
                default="extend",
                default_reason="a cylinder that pushes the load",
            ),
            Param(
                "steady_load",
                "Load that is there without acceleration: weight, friction and process force.",
                unit="kN",
                symbol="F_L",
                required=False,
                default=0.0,
                default_reason="level movement without friction",
                hard_min=0.0,
            ),
            pressure(
                "back_pressure",
                "Gauge pressure on the outlet side.",
                "p_b",
                required=False,
                default=0.0,
                default_reason="outlet side open to the tank",
            ),
            efficiency(
                "cylinder_efficiency",
                "Hydromechanical efficiency of the cylinder.",
                "η",
                required=False,
                default=1.0,
                default_reason="theoretical force without seal friction",
            ),
        ),
        outputs=(
            Output("working_pressure", "Pressure needed on the driving side.", "bar", "p"),
            Output("inertia_pressure", "Part of the pressure for the acceleration.", "bar", "p_a"),
            Output("total_force", "Force of the cylinder while accelerating.", "kN", "F"),
            Output("inertia_force", "Force for the acceleration.", "kN", "F_a"),
            Output("acceleration", "Acceleration.", "m/s**2", "a"),
            Output("ramp_time", "Time of the change.", "s", "t"),
            Output("ramp_distance", "Distance covered from rest.", "mm", "s"),
        ),
        formulas=(
            "a = v/t or a = v²/(2·s)",
            "F_a = m·a, F = F_a + F_L",
            "p = F/(η·A) + p_b·A_b/A",
            "p_a = F_a/(η·A)",
            "t = v/a, s = v·t/2",
        ),
        assumptions=(
            "Constant acceleration, starting from rest when the distance is used.",
            "A is the driven area and A_b the area on the outlet side.",
        ),
        limitations=(
            "The compressibility of the oil, which makes a heavy load swing, is not included.",
            "The mass of the oil in the lines is not included.",
        ),
        checks=(ROD_FITS,),
        sources=(MECHANICS, ESPOSITO_CYLINDERS),
        related=("mechanical/F-3002", "mechanical/F-3003"),
        formula=_formula,
    )
)
