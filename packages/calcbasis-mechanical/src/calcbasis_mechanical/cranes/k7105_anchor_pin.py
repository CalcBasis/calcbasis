"""mechanical/K-7105 — storm anchor pin of a rail crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import STATICS, positive

CALC_ID = "mechanical/K-7105"


def _formula(v, ctx):
    width, plate = v["pin_diameter"], v["plate_thickness"]
    edge = v["edge_distance"]
    if edge is not None and edge <= width / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hole cuts through the edge of the plate.",
            hint="Measure the edge distance from the middle of the hole.",
        )
    force = v["uneven_factor"] * v["storm_force"] / v["pins"]
    out = v["gap"] + plate / 2.0
    moment = force * out / 1000.0
    rear = force * out / v["guide_distance"]
    front = force + rear
    shear = max(force, rear)
    bending = 32.0 * moment * 1e6 / (math.pi * width**3)
    mean = 4.0 * shear * 1000.0 / (math.pi * width**2)
    result = {
        "pin_force": force,
        "pin_moment": moment,
        "bending_stress": bending,
        "shear_stress": mean,
        "largest_shear": 4.0 / 3.0 * mean,
        "equivalent_stress": math.sqrt(bending**2 + 3.0 * mean**2),
        "front_guide": front,
        "rear_guide": rear,
        "plate_pressure": force * 1000.0 / (width * plate),
    }
    if edge is not None:
        result["plate_shear"] = force * 1000.0 / (2.0 * (edge - width / 2.0) * plate)
    if v["yield_strength"] is not None:
        result["pin_safety"] = v["yield_strength"] / result["equivalent_stress"]
        if v["safety"] is not None and result["pin_safety"] < v["safety"]:
            ctx.warn("too_little_safety", "The safety of the pin against yielding is below the asked value.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Storm anchor pin of a rail crane",
        version="1.0.0",
        summary="Shear, bending and pressure of the pins that lock a parked crane to anchor plates in the ground, the loads on the pin guides, and the shear of the plate edge.",
        keywords=(
            "crane storm anchor pin shear bending",
            "gantry crane stowage pin",
            "anchor plate hole pressure crane",
            "起重机 锚定销 受剪 受弯",
            "锚定装置 插销 强度",
            "锚定板 孔 承压",
        ),
        inputs=(
            positive("storm_force", "Force along the rail that all pins hold together.", "kN", "F_s"),
            positive("pins", "Number of pins.", None, "n"),
            positive(
                "uneven_factor",
                "Factor for uneven share between the pins.",
                None,
                "k",
                default=1.0,
                default_reason="even share",
            ),
            positive("pin_diameter", "Diameter of the pin.", "mm", "d"),
            positive("gap", "Lower guide of the pin above the anchor plate.", "mm", "s"),
            positive("plate_thickness", "Thickness of the anchor plate.", "mm", "t"),
            positive("guide_distance", "Distance between the two guides of the pin on the crane.", "mm", "a"),
            positive("edge_distance", "Middle of the hole to the edge of the plate.", "mm", "e", required=False),
            positive("yield_strength", "Yield strength of the pin.", "MPa", "R_e", required=False),
            positive("safety", "Safety that you ask for.", None, "ν", required=False),
        ),
        outputs=(
            Output("pin_force", "Force of one pin.", "kN", "F"),
            Output("pin_moment", "Moment in the pin at the lower guide.", "kN*m", "M"),
            Output("bending_stress", "Bending stress there.", "MPa", "σ_b"),
            Output("shear_stress", "Largest mean shear stress in the pin.", "MPa", "τ"),
            Output("largest_shear", "Shear stress in the middle of the pin.", "MPa", "τ_max"),
            Output("equivalent_stress", "Bending and mean shear together.", "MPa", "σ_v"),
            Output("pin_safety", "Yield strength over this stress.", "1", "ν_p"),
            Output("front_guide", "Load of the lower guide.", "kN", "R_1"),
            Output("rear_guide", "Load of the upper guide.", "kN", "R_2"),
            Output("plate_pressure", "Pressure between pin and plate.", "MPa", "p"),
            Output("plate_shear", "Shear stress in the plate edge ahead of the pin.", "MPa", "τ_p"),
        ),
        formulas=(
            "F = k·F_s/n, c = s + t/2, M = F·c",
            "R_2 = F·c/a, R_1 = F + R_2",
            "σ_b = 32·M/(π·d³), τ = 4·max(F, R_2)/(π·d²), τ_max = 4/3·τ",
            "σ_v = √(σ_b² + 3·τ²), ν_p = R_e/σ_v",
            "p = F/(d·t), τ_p = F/[2·(e − d/2)·t]",
        ),
        assumptions=(
            "The pin slides in two guides on the crane and sticks out into the plate, which presses at half its thickness.",
            "Bending and shear are added at one point, which is on the safe side.",
        ),
        limitations=(
            "The crane can move by the play in the hole before the pin holds. It then hits the pin.",
            "The anchor bolts of the plate and the ground need their own check.",
            "Pins do not hold a crane that wants to tip. Use tie-downs against uplift.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-7101", "mechanical/K-7106", "mechanical/K-1401", "mechanical/K-6003"),
        formula=_formula,
    )
)
