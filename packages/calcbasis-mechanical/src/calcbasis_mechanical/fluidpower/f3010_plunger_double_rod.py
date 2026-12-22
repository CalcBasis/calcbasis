"""mechanical/F-3010 — plunger cylinder and double-rod cylinder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, NPTEL_CYLINDERS, efficiency, exactly_one, pressure
from ._oil import positive

CALC_ID = "mechanical/F-3010"


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, ("pressure", "load_force"), "The pressure gives the force, the load the pressure.")
    plunger = v["cylinder_type"] == "plunger"
    rod = math.pi * v["rod_diameter"] ** 2 / 400.0
    if plunger:
        area = rod
    else:
        if v["bore_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a double-rod cylinder needs bore_diameter.",
                hint="For a plunger cylinder only the diameter of the plunger counts.",
            )
        area = math.pi * v["bore_diameter"] ** 2 / 400.0 - rod
        if area <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the rod must be thinner than the bore. No result is returned.",
                hint="Check that bore and rod diameter were not swapped.",
            )
    back, eta = 0.0 if plunger else v["back_pressure"], v["cylinder_efficiency"]
    out = {"effective_area": area}
    if given == "pressure":
        if v["pressure"] <= back:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pressure is not above the back pressure, so there is no force.",
                hint="Check that the two pressures were not swapped.",
            )
        out["force"] = (v["pressure"] - back) * area * eta / 100.0
    else:
        out["pressure_needed"] = 100.0 * v["load_force"] / (area * eta) + back
    if v["flow"] is not None:
        out["speed"] = v["flow"] / (6.0 * area)
    if v["stroke"] is not None:
        out["oil_volume"] = area * v["stroke"] / 1e4
        if v["flow"] is not None:
            out["stroke_time"] = 60.0 * out["oil_volume"] / v["flow"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plunger cylinder and double-rod cylinder: force, pressure and speed",
        version="1.0.0",
        summary=(
            "Force or pressure, speed and oil volume of a plunger (ram) cylinder, where only the plunger diameter "
            "counts, and of a cylinder with a rod on both sides, which is as strong and as fast in both "
            "directions."
        ),
        keywords=(
            "plunger cylinder",
            "ram cylinder",
            "double rod cylinder",
            "through rod",
            "double-ended rod",
            "equal speed both directions",
            "柱塞缸",
            "双出杆缸",
            "双杆缸",
            "双活塞杆",
            "柱塞式油缸",
        ),
        inputs=(
            Param(
                "cylinder_type",
                "plunger: a ram pushed out by the oil. double_rod: a piston with the same rod on both sides.",
                kind="choice",
                choices=("plunger", "double_rod"),
            ),
            positive("rod_diameter", "Diameter of the plunger, or of the two rods.", "mm", "d"),
            positive("bore_diameter", "Bore of a double-rod cylinder.", "mm", "D", required=False),
            pressure("pressure", "Pressure in the cylinder, to get the force.", "p", required=False),
            positive("load_force", "Load, to get the pressure.", "kN", "F_L", required=False),
            pressure(
                "back_pressure",
                "Pressure on the other side of a double-rod piston.",
                "p_b",
                required=False,
                default=0.0,
                default_reason="return line without loss",
            ),
            efficiency(
                "cylinder_efficiency",
                "Efficiency for the friction of the seals.",
                "η",
                required=False,
                default=1.0,
                default_reason="friction left out",
            ),
            positive("flow", "Flow into the cylinder.", "L/min", "Q", required=False),
            positive("stroke", "Stroke.", "mm", "s", required=False),
        ),
        outputs=(
            Output("force", "Force of the cylinder.", "kN", "F"),
            Output("pressure_needed", "Pressure for the load.", "bar", "p"),
            Output("speed", "Speed at the flow.", "m/s", "v"),
            Output("oil_volume", "Oil for one stroke.", "L", "V"),
            Output("stroke_time", "Time for the stroke.", "s", "t"),
            Output("effective_area", "Area on which the oil acts.", "cm**2", "A"),
        ),
        formulas=(
            "plunger: A = π·d²/4",
            "double rod: A = π·(D² − d²)/4",
            "F = (p − p_b)·A·η",
            "p = F_L/(A·η) + p_b",
            "v = Q/A, V = A·s, t = V/Q",
        ),
        assumptions=(("Both rods of a double-rod cylinder have the same diameter."),),
        limitations=(
            ("A plunger cylinder only pushes; the load or a second cylinder has to bring it back."),
            ("Check a long plunger for buckling with mechanical/F-3202."),
        ),
        sources=(
            MECHANICS,
            NPTEL_CYLINDERS,
        ),
        related=(
            "mechanical/F-3001",
            "mechanical/F-3002",
            "mechanical/F-3011",
            "mechanical/F-3012",
        ),
        formula=_formula,
    )
)
