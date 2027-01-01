"""mechanical/A-6201 — rivets and bolts in shear and bearing (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, STRUCTURE, aa1967, compare, factor
from ._en1999 import EPS, bad, choice, load, need, outside, positive

CALC_ID = "mechanical/A-6201"


def _formula(v, ctx):
    size, kind = v["diameter"], v["fastener"]
    if kind == "bolt":
        effective = size
        shear_size = v["root_diameter"] or size
        if shear_size > size:
            raise bad("The root diameter is above the bolt diameter.", "Check root_diameter.")
    else:
        hole = need(v, "hole_diameter", "A rivet")
        if hole < size:
            raise bad("The hole is smaller than the rivet.", "Check hole_diameter.")
        effective = shear_size = min(hole, size * (1.04 if kind == "cold_rivet" else 1.07))
    n_u, n_y = factor("ultimate", v["structure"]), factor("yield", v["structure"])
    edge = v["edge_distance"] / size
    if edge < 1.5 * (1.0 - EPS):
        raise outside(CALC_ID, "the edge distance is below 1.5 diameters.", "Move the fastener away from the edge.")
    bearing_length = v["plate_thickness"] - 0.5 * v["countersink_depth"]
    if bearing_length <= 0.0:
        raise bad("Nothing is left of the plate for bearing.", "Check countersink_depth.")
    shear_stress = v["fastener_strength"] / (1.2 * n_u)
    bearing_stress = min(v["bearing_yield"] / n_y, v["bearing_ultimate"] / (1.2 * n_u)) * min(1.0, edge / 2.0)
    grip = v["grip"] / size
    long_grip = 0.5 + grip / 9.0 if grip > 4.5 else 1.0
    if kind != "bolt" and grip > 6.0:
        ctx.warn("long_rivet", "The grip is above six diameters. Take special care that the rivets fill the holes.")
    shear = shear_stress * v["shear_planes"] * pi / 4.0 * shear_size**2 / 1.0e3
    bearing = bearing_stress * effective * bearing_length / 1.0e3
    one = min(shear, bearing) / long_grip
    out = {
        "allowable_load": one * v["count"],
        "load_one": one,
        "shear_load": shear,
        "bearing_load": bearing,
        "shear_stress": shear_stress,
        "bearing_stress": bearing_stress,
        "effective_diameter": effective,
        "grip_factor": long_grip,
        "least_spacing": (2.5 if kind == "bolt" else 3.0) * size,
    }
    if v["load"] is not None:
        compare(ctx, out, v["load"], out["allowable_load"], "load")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium rivets and bolts in shear and bearing (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable load of aluminium rivets and bolts from shear of the fastener and bearing on the "
            "plate, with the reductions for short edge distance and long grip, by the 1967 US "
            "specification."
        ),
        keywords=(
            "aluminum rivet allowable load",
            "aluminum bolt shear bearing 1967",
            "2024-T4 bolt 6061-T6 allowable shear stress",
            "铝合金 美标 铆钉 螺栓 许用荷载",
            "铝铆钉 承压 边距 折减 美标",
        ),
        inputs=(
            choice("fastener", "Bolt, or rivet driven cold or hot.", "bolt", "cold_rivet", "hot_rivet"),
            positive("diameter", "Nominal diameter.", "mm", "D", metric_thread=True),
            positive("hole_diameter", "Rivets: diameter of the hole.", "mm", "D_h", required=False),
            positive(
                "root_diameter", "Bolts: root diameter, if threads lie in the shear plane.", "mm", "D_r", required=False
            ),
            positive(
                "fastener_strength",
                "Shear strength of the fastener material, such as 255 MPa (37 ksi) for 2024-T4 bolts.",
                "MPa",
                "F_su",
            ),
            positive(
                "shear_planes",
                "Shear planes through each fastener.",
                "1",
                "m",
                whole=True,
                hard_max=4,
                default=1,
                default_reason="Lap joint.",
            ),
            positive(
                "count",
                "Number of fasteners that share the load.",
                "1",
                "N",
                whole=True,
                default=1,
                default_reason="One fastener.",
            ),
            positive("plate_thickness", "Thickness of the plate in bearing; the thinner side of the joint.", "mm", "t"),
            load(
                "countersink_depth",
                "Depth of the countersink in this plate.",
                "mm",
                "c",
                default=0.0,
                default_reason="No countersink.",
            ),
            positive("bearing_yield", "Bearing yield strength of the plate.", "MPa", "F_by"),
            positive("bearing_ultimate", "Bearing strength of the plate.", "MPa", "F_bu"),
            positive(
                "edge_distance", "From the centre of the fastener to the edge in the direction of the load.", "mm", "e"
            ),
            positive("grip", "Total thickness that is clamped.", "mm", "G"),
            STRUCTURE,
            load("load", "Load on the joint.", "kN", "P", required=False),
        ),
        outputs=(
            Output("allowable_load", "Allowable load of all fasteners.", "kN", "P_a"),
            Output("load_one", "Allowable load of one fastener.", "kN", "P_1"),
            Output("utilization", "Load over allowable load; at most 1.", "1", "U"),
            Output("shear_load", "Value from shear of one fastener.", "kN", "P_s"),
            Output("bearing_load", "Value from bearing at one fastener.", "kN", "P_b"),
            Output("shear_stress", "Allowable shear stress.", "MPa", "F_s"),
            Output("bearing_stress", "Allowable bearing stress, with the edge distance.", "MPa", "F_b"),
            Output("effective_diameter", "Effective diameter for bearing.", "mm", "D_e"),
            Output("grip_factor", "Divisor for a long grip.", "1", "g"),
            Output("least_spacing", "Least distance between centres.", "mm", "s_min"),
        ),
        formulas=(
            "F_s = F_su/(1.2·n_u), P_s = F_s·m·π·D_s²/4",
            "F_b = min(F_by/n_y, F_bu/(1.2·n_u))·min(1, e/(2·D)), P_b = F_b·D_e·(t − c/2)",
            "rivets: D_s = D_e = D_h ≤ 1.04·D (cold), 1.07·D (hot); bolts: D_e = D, D_s = D or D_r",
            "G > 4.5·D: g = 0.5 + G/(9·D), otherwise g = 1",
            "P_1 = min(P_s, P_b)/g, P_a = N·P_1",
            "s_min = 2.5·D (bolts), 3·D (rivets)",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "The load goes through the centre of the group.",
        ),
        limitations=(
            AA_NOTE,
            "Tension in the fasteners is not covered.",
            "Also check the net section of the plates (A-6202).",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Sections 3.4.5 and 5.1", "Riveted and bolted connections."),),
        related=(
            "mechanical/A-6202",
            "mechanical/A-6208",
            "mechanical/A-6004",
            "mechanical/A-6101",
        ),
        formula=_formula,
    )
)
