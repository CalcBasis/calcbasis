"""mechanical/M-8007 — contact pressure between cam and roller or flat follower."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._cam import CONTACT
from ._contact import ALLOWABLE_PRESSURE, HERTZ, MATERIAL, effective_modulus, positive, rp1105

CALC_ID = "mechanical/M-8007"


def _formula(v, ctx):
    cam = v["cam_curvature"]
    if cam == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a cam with the radius zero is a sharp edge.",
            hint="Give the radius of curvature from mechanical/M-8003 or mechanical/M-8006; negative where the cam is hollow.",
        )
    total = 1.0 / cam + (2.0 / v["roller_diameter"] if v["roller_diameter"] is not None else 0.0)
    if total <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the follower does not fit into the hollow of the cam.",
            hint="A hollow cam needs a roller with a smaller radius than the hollow.",
        )
    normal = v["follower_force"] / math.cos(math.radians(v["pressure_angle"]))
    radius, modulus, width = 1.0 / total, effective_modulus(v), v["contact_width"]
    half = math.sqrt(8.0 * normal * radius / (math.pi * width * modulus))
    pressure = 2.0 * normal / (math.pi * half * width)
    result = {
        "max_pressure": pressure,
        "contact_force": normal,
        "side_force": normal * math.sin(math.radians(v["pressure_angle"])),
        "relative_radius": radius,
        "half_width": half,
        "line_load": normal / width,
    }
    limit = v["allowable_pressure"]
    if limit is not None:
        result["needed_width"] = width * (pressure / limit) ** 2
        result["allowable_force"] = v["follower_force"] * (limit / pressure) ** 2
        result["utilization"] = 100.0 * pressure / limit
        if pressure > limit * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", f"The pressure {pressure:.4g} MPa is above the allowable {limit:g} MPa.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Contact stress between cam and follower",
        version="1.0.0",
        summary=(
            "Hertz pressure between a cam and its roller or flat follower from the force along the follower, with side force, "
            "needed width and allowable force."
        ),
        keywords=(
            "cam contact stress",
            "cam roller pressure",
            "cam follower Hertz stress",
            "凸轮接触应力",
            "凸轮滚子接触",
            "凸轮赫兹应力",
        ),
        inputs=(
            positive("follower_force", "Force of the cam along the line of motion, see mechanical/M-8008.", "N", "F"),
            Param(
                "pressure_angle",
                "Pressure angle at the same position. Zero for a flat follower.",
                unit="deg",
                symbol="α",
                default=0.0,
                default_reason="flat follower or dwell",
                hard_min=0.0,
                hard_max=80.0,
            ),
            Param(
                "cam_curvature",
                "Radius of curvature of the cam at the contact; negative where the cam is hollow.",
                unit="mm",
                symbol="ρ_c",
            ),
            positive("roller_diameter", "Diameter of the roller. Leave out for a flat follower.", "mm", "D_r", False),
            positive("contact_width", "Width of the contact across the cam.", "mm", "b_w"),
            *MATERIAL,
            ALLOWABLE_PRESSURE,
        ),
        outputs=(
            Output("max_pressure", "Largest contact pressure.", "MPa", "p_0"),
            Output("contact_force", "Force square to the surface.", "N", "N"),
            Output("side_force", "Force on the guide of the follower.", "N", "F_q"),
            Output("relative_radius", "Relative radius of both curvatures.", "mm", "R"),
            Output("half_width", "Half width of the contact strip.", "mm", "b"),
            Output("line_load", "Force per width.", "N/mm", "q"),
            Output("needed_width", "Width at which the allowable pressure is reached.", "mm", "b_min"),
            Output("allowable_force", "Force along the follower at the allowable pressure.", "N", "F_zul"),
            Output("utilization", "Pressure over the allowable one.", "percent", "U"),
        ),
        formulas=(
            "N = F/cos α, F_q = N·sin α, q = N/b_w",
            "1/R = 1/ρ_c + 2/D_r, without 2/D_r for a flat follower",
            "2/E' = (1 − ν_1²)/E_1 + (1 − ν_2²)/E_2",
            "b = √(8·q·R/(π·E')), p_0 = 2·q/(π·b)",
            "b_min = b_w·(p_0/p_lim)², F_zul = F·(p_lim/p_0)²",
        ),
        assumptions=("The force spreads evenly over the width, so cam and roller are parallel.",),
        limitations=(
            "A tilted roller presses at its edge. Crowned rollers avoid this but have a higher pressure in the middle; see "
            "mechanical/M-1403.",
            "Check the places with the largest force and with the smallest radius separately.",
        ),
        sources=(CONTACT, HERTZ, rp1105("7.2, equation 44", "Read for the line contact and the effective modulus.")),
        related=("mechanical/M-8006", "mechanical/M-8008", "mechanical/M-1402"),
        formula=_formula,
    )
)
