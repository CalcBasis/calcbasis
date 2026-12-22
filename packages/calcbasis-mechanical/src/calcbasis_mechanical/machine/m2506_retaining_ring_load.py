"""mechanical/M-2506 — axial load capacity of a retaining ring and its groove."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-2506"
DISHING = Source(
    title="Groove, shoulder and dishing of a retaining ring",
    license_status="own_derivation",
    note="The force passes from the machine part through the ring to the wall of the groove. The wall is pressed, the shoulder beside the "
    "groove is bent and sheared, and the distance between the two forces turns the section of the ring by an angle ψ. A ring of the "
    "thickness s that is turned by ψ resists with F·h = π·E·s³/6·ln(r_a/r_i)·ψ and has the stress E·ψ·s/(2·r_i) at its inner edge.",
)


def _formula(v, ctx):
    nominal, groove, width, thick = v["diameter"], v["groove_diameter"], v["ring_width"], v["ring_thickness"]
    outside = v["position"] == "shaft"
    depth = (nominal - groove) / 2.0 if outside else (groove - nominal) / 2.0
    if depth <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the groove has no depth.",
            hint="On a shaft the groove is smaller than the shaft, in a bore it is larger than the bore.",
        )
    if width <= depth:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ring, {width:g} mm wide, disappears in a groove {depth:g} mm deep.",
            hint="ring_width is the radial width of the ring.",
        )
    inner, outer = (groove / 2.0, groove / 2.0 + width) if outside else (groove / 2.0 - width, groove / 2.0)
    if inner <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ring is wider than the radius of the groove.",
            hint="ring_width is the radial width of the ring.",
        )
    if v["chamfer"] >= width - depth:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the part does not touch the ring outside its chamfer of {v['chamfer']:g} mm.",
            hint="Put a sharp-edged washer between the part and the ring.",
        )
    force = v["axial_force"] * 1e3
    area = math.pi / 4.0 * abs(nominal**2 - groove**2)
    pressure = force / area
    line = force / (math.pi * groove)
    shoulder = v["shoulder_length"]
    bending, shear = 3.0 * line * depth / shoulder**2, line / shoulder
    root = math.sqrt(bending**2 + 3.0 * shear**2)
    lever = depth / 2.0 + v["chamfer"]
    stiffness = math.pi * v["elastic_modulus"] * thick**3 / 6.0 * math.log(outer / inner)
    dish = force * lever / stiffness
    ring = v["elastic_modulus"] * dish * thick / (2.0 * inner)
    out = {
        "groove_pressure": pressure,
        "shoulder_stress": root,
        "ring_stress": ring,
        "dish_angle": math.degrees(dish),
        "axial_give": dish * lever,
        "lever_arm": lever,
        "groove_area": area,
    }
    capacities = []
    if v["part_yield"] is not None:
        limit = v["part_yield"] / v["safety_factor"]
        out["groove_capacity"] = force * limit / pressure / 1e3
        out["shoulder_capacity"] = force * limit / root / 1e3
        capacities += [out["groove_capacity"], out["shoulder_capacity"]]
    if v["ring_yield"] is not None:
        out["ring_capacity"] = force * v["ring_yield"] / v["safety_factor"] / ring / 1e3
        capacities.append(out["ring_capacity"])
    if capacities:
        out["utilization"] = 100.0 * v["axial_force"] / min(capacities)
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The axial force is above the smallest capacity.")
    if shoulder < 3.0 * depth:
        ctx.warn("short_shoulder", "The shoulder beside the groove is shorter than three times the groove depth.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Retaining ring axial load capacity",
        version="1.0.0",
        summary="Axial load that groove, shoulder and ring of a circlip carry on a shaft or in a bore, with the effect of a chamfer.",
        keywords=(
            "circlip load capacity",
            "retaining ring axial load",
            "snap ring groove strength",
            "groove pressure circlip",
            "ring dishing",
            "circlip chamfer",
            "挡圈承载力",
            "轴用挡圈",
            "孔用挡圈",
            "卡簧承载",
            "挡圈沟槽强度",
        ),
        inputs=(
            Param(
                "position",
                "shaft: ring in a groove of the shaft; bore: ring in a groove of the bore.",
                kind="choice",
                choices=("shaft", "bore"),
                default="shaft",
                default_reason="ring on a shaft",
            ),
            positive("diameter", "Diameter of the shaft or the bore.", "mm", "d_1"),
            positive("groove_diameter", "Diameter of the groove.", "mm", "d_2"),
            positive("ring_width", "Mean radial width of the ring.", "mm", "b"),
            positive("ring_thickness", "Thickness of the ring.", "mm", "s"),
            positive(
                "shoulder_length", "Length of the shoulder between groove and end of the shaft or bore.", "mm", "n"
            ),
            Param(
                "chamfer",
                "Chamfer, corner radius or gap of the part that presses on the ring.",
                unit="mm",
                symbol="g",
                default=0.0,
                default_reason="part with a sharp edge",
                hard_min=0.0,
            ),
            positive("axial_force", "Axial force on the ring.", "kN", "F"),
            MODULUS,
            optional("part_yield", "Yield strength of the grooved part.", "MPa", "R_e"),
            optional("ring_yield", "Allowable stress of the ring before it stays dished.", "MPa", "R_r"),
            positive(
                "safety_factor",
                "Safety on both strengths.",
                None,
                "S",
                required=False,
                default=1.0,
                default_reason="capacity without margin",
            ),
        ),
        outputs=(
            Output("groove_pressure", "Pressure on the wall of the groove.", "MPa", "p_N"),
            Output("shoulder_stress", "Equivalent stress at the root of the shoulder.", "MPa", "σ_n"),
            Output("ring_stress", "Stress of the dished ring at its inner edge.", "MPa", "σ_r"),
            Output("groove_capacity", "Load at which the wall of the groove yields.", "kN", "F_N"),
            Output("shoulder_capacity", "Load at which the shoulder yields.", "kN", "F_n"),
            Output("ring_capacity", "Load at which the ring stays dished.", "kN", "F_R"),
            Output("utilization", "Axial force over the smallest capacity.", "percent", "U"),
            Output("dish_angle", "Angle by which the ring is dished.", "deg", "ψ"),
            Output("axial_give", "Axial movement of the part.", "mm", "f"),
            Output("lever_arm", "Distance between the two forces on the ring.", "mm", "h"),
            Output("groove_area", "Area of the wall of the groove.", "mm**2", "A_N"),
        ),
        formulas=(
            "t = |d_1 − d_2|/2, A_N = π/4·|d_1² − d_2²|, p_N = F/A_N",
            "q = F/(π·d_2), σ_b = 3·q·t/n², τ = q/n, σ_n = √(σ_b² + 3·τ²)",
            "h = t/2 + g, ψ = 6·F·h/(π·E·s³·ln(r_a/r_i)), f = ψ·h",
            "σ_r = E·ψ·s/(2·r_i); shaft: r_i = d_2/2, r_a = r_i + b; bore: r_a = d_2/2, r_i = r_a − b",
            "F_N = F·R_e/(S·p_N), F_n = F·R_e/(S·σ_n), F_R = F·R_r/(S·σ_r)",
        ),
        assumptions=(
            "The groove force acts in the middle of its depth, the part presses at the edge of its chamfer.",
            "The ring counts as closed; the opening and the lugs are left out.",
        ),
        limitations=(
            "DIN 471, DIN 472 and the ring makers' tables were not read; their capacities come partly from tests and can differ.",
            "Static load only. For pulsating load the notch at the groove decides.",
            "A rounded corner of the groove or a worn edge lets the ring climb out earlier.",
        ),
        sources=(DISHING,),
        related=("mechanical/M-2511", "mechanical/M-2507", "mechanical/M-2508"),
        formula=_formula,
    )
)
