"""mechanical/F-2109 — radial forces of an external gear pump."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, Source, register

from ._common import pressure
from ._oil import positive

CALC_ID = "mechanical/F-2109"

GEAR_LOAD = Source(
    title="CalcBasis derivation: pressure around a gear of an external gear pump and the force between the teeth",
    license_status="own_derivation",
    note="The pressure is summed as a vector along the edge of the gear: none over the suction side, an even rise along the "
    "casing, full pressure from the outlet to the contact of the teeth on the pitch circle. The turning moment of the "
    "same pressure on the driven gear gives the force between the teeth.",
)


def _formula(v, ctx):
    tip, roll = v["tip_diameter"] / 2.0, v["centre_distance"] / 2.0  # mm
    start = math.radians(v["suction_angle"])
    end = 2.0 * math.pi - math.radians(v["delivery_angle"])
    load = v["pressure_difference"] / 10.0 * v["gear_width"]  # N per mm of edge
    span = end - start
    # the even rise along the casing and the full pressure from its end to the contact point, added up
    force_x = -load * tip * (math.cos(end) - math.cos(start)) / span
    force_y = -load * (tip * (math.sin(end) - math.sin(start)) / span - roll)
    moment = load * (tip**2 - roll**2) / 2.0  # N·mm on each gear
    tooth = moment / roll
    apart = tooth * math.tan(math.radians(v["pressure_angle"]))
    driver = math.hypot(force_x - apart, force_y - tooth)
    driven = math.hypot(force_x - apart, force_y + tooth)
    out = {
        "pressure_force": math.hypot(force_x, force_y) / 1000.0,
        "tooth_force": math.hypot(tooth, apart) / 1000.0,
        "force_on_driver": driver / 1000.0,
        "force_on_driven": driven / 1000.0,
        "force_figure": driven / (load * v["tip_diameter"]),
        "shaft_torque": 2.0 * moment / 1000.0,
    }
    if v["bearing_diameter"] is not None and v["bearing_length"] is not None:
        out["bearing_pressure"] = max(driver, driven) / 2.0 / (v["bearing_diameter"] * v["bearing_length"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="External gear pump: radial force on gears and bearings",
        version="1.0.0",
        summary=(
            "Radial force that the pressure around the gears and the force between the teeth put on the driving "
            "and the driven gear of an external gear pump or motor, and the mean pressure in the plain bearings."
        ),
        keywords=(
            "gear pump radial force",
            "gear pump bearing load",
            "gear pump shaft load",
            "pressure around the gear",
            "gear pump bearing pressure",
            "齿轮泵径向力",
            "齿轮泵 轴承载荷",
            "径向不平衡力",
            "从动齿轮受力",
            "齿轮泵轴承比压",
        ),
        inputs=(
            pressure(
                "pressure_difference", "Pressure difference between outlet and inlet.", "Δp", hard_min_exclusive=True
            ),
            positive("tip_diameter", "Tip diameter of the gears.", "mm", "d_a"),
            positive(
                "centre_distance", "Distance of the two shafts, equal to the pitch diameter in operation.", "mm", "a"
            ),
            positive("gear_width", "Width of the gears.", "mm", "b"),
            Param(
                "suction_angle",
                "Angle over which the suction pressure reaches around the gear, from the line of centres.",
                unit="deg",
                symbol="φ_s",
                hard_min=0.0,
                hard_max=180.0,
            ),
            Param(
                "delivery_angle",
                "Angle over which the full outlet pressure reaches around the gear, from the line of centres.",
                unit="deg",
                symbol="φ_d",
                hard_min=0.0,
                hard_max=360.0,
            ),
            Param(
                "pressure_angle",
                "Pressure angle of the gears in operation.",
                unit="deg",
                symbol="α",
                required=False,
                default=20.0,
                default_reason="standard gears",
                hard_min=0.0,
                hard_max=45.0,
            ),
            positive(
                "bearing_diameter", "Bore of the plain bearings, for the bearing pressure.", "mm", "d_L", required=False
            ),
            positive("bearing_length", "Length of one plain bearing.", "mm", "b_L", required=False),
        ),
        checks=(
            Check(
                "gears_mesh",
                "hard",
                "The tip diameter must be larger than the centre distance.",
                lambda v: v["tip_diameter"] > v["centre_distance"],
                hint="Both gears are equal and mesh with each other.",
            ),
            Check(
                "angles_fit",
                "hard",
                "Suction and delivery angle together must leave a part of the casing for the seal.",
                lambda v: v["suction_angle"] + v["delivery_angle"] < 360.0,
                hint="Both angles start at the line of centres.",
            ),
        ),
        outputs=(
            Output("pressure_force", "Force of the pressure on each gear.", "kN", "F_p"),
            Output("tooth_force", "Force between the teeth.", "kN", "F_z"),
            Output("force_on_driver", "Radial force on the driving gear.", "kN", "F_1"),
            Output("force_on_driven", "Radial force on the driven gear.", "kN", "F_2"),
            Output("force_figure", "Force on the driven gear over pressure, width and tip diameter.", "1", "k_F"),
            Output("shaft_torque", "Torque at the drive shaft without losses.", "N*m", "T"),
            Output(
                "bearing_pressure",
                "Mean pressure in the more heavily loaded bearings, two for each gear.",
                "MPa",
                "p_L",
            ),
        ),
        formulas=(
            "r_a = d_a/2, r_w = a/2, φ_e = 2π − φ_d, q = Δp·b",
            "F_x = −q·r_a·(cos φ_e − cos φ_s)/(φ_e − φ_s)",
            "F_y = −q·[r_a·(sin φ_e − sin φ_s)/(φ_e − φ_s) − r_w]",
            "F_p = √(F_x² + F_y²)",
            "F_t = q·(r_a² − r_w²)/(2·r_w), F_z = F_t/cos α",
            "F_1 = √[(F_x − F_t·tan α)² + (F_y − F_t)²]",
            "F_2 = √[(F_x − F_t·tan α)² + (F_y + F_t)²]",
            "T = 2·F_t·r_w, p_L = max(F_1, F_2)/(2·d_L·b_L)",
        ),
        assumptions=(
            ("Two equal gears; the teeth touch at the pitch point."),
            ("The pressure rises evenly along the casing between the two angles."),
            ("The force is shared evenly by the two bearings of each gear."),
        ),
        limitations=(
            (
                "When the shafts bend towards the suction side, the gears seal only close to the inlet and the "
                "full pressure reaches further round: enter a larger delivery angle for the worst case."
            ),
            ("Trapped oil between the teeth and the changing point of contact add a pulsation."),
        ),
        sources=(GEAR_LOAD,),
        related=(
            "mechanical/F-2101",
            "mechanical/F-2003",
            "mechanical/F-2011",
        ),
        formula=_formula,
    )
)
