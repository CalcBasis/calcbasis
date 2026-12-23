"""mechanical/K-5203 — forces in the three rods of a mast tie."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero

CALC_ID = "mechanical/K-5203"


def _formula(v, ctx):
    rods = []
    for row in v["rods"]:
        dx, dy = row["wall_x"] - row["mast_x"], row["wall_y"] - row["mast_y"]
        size = math.hypot(dx, dy)
        if size < 1e-6:
            raise CalcError("invalid_value", f"{CALC_ID}: a rod has no length.", hint="Check its two ends.")
        rods.append((dx / size, dy / size, (row["mast_x"] * dy - row["mast_y"] * dx) / size, size))
    (a1, b1, c1, _), (a2, b2, c2, _), (a3, b3, c3, _) = rods
    whole = a1 * (b2 * c3 - b3 * c2) - a2 * (b1 * c3 - b3 * c1) + a3 * (b1 * c2 - b2 * c1)
    scale = max(abs(rod[2]) for rod in rods)
    if scale == 0.0 or abs(whole) < 1e-3 * scale:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the three rods meet in one point or run side by side, so they cannot hold the mast.",
            hint="Move one end so that the lines of the rods form a triangle.",
        )
    # A rod in tension pulls the mast to the wall: the sum of N·(a, b, c) and the loads is zero.
    inverse = (
        (b2 * c3 - b3 * c2, a3 * c2 - a2 * c3, a2 * b3 - a3 * b2),
        (b3 * c1 - b1 * c3, a1 * c3 - a3 * c1, a3 * b1 - a1 * b3),
        (b1 * c2 - b2 * c1, a2 * c1 - a1 * c2, a1 * b2 - a2 * b1),
    )
    force, twist = v["force"], v["torsion"]
    parts = [tuple(-value / whole for value in line) for line in inverse]
    envelope = [force * math.hypot(x, y) + twist * abs(t) for x, y, t in parts]
    largest = max(envelope)
    rod = envelope.index(largest)
    x, y, t = parts[rod]
    if v["force_angle"] is not None:
        turn = math.radians(v["force_angle"])
        fx, fy = force * math.cos(turn), force * math.sin(turn)
        now = [fx * x + fy * y + twist * t for x, y, t in parts]
        largest = max(abs(value) for value in now)
        return {
            "largest_force": largest,
            "largest_rod": 1.0 + [abs(value) for value in now].index(largest),
            "first_rod": now[0],
            "second_rod": now[1],
            "third_rod": now[2],
            "first_length": rods[0][3],
            "second_length": rods[1][3],
            "third_length": rods[2][3],
        }
    return {
        "largest_force": largest,
        "largest_rod": 1.0 + rod,
        "worst_angle": math.degrees(math.atan2(y, x)) % 180.0,
        "first_rod": envelope[0],
        "second_rod": envelope[1],
        "third_rod": envelope[2],
        "first_length": rods[0][3],
        "second_length": rods[1][3],
        "third_length": rods[2][3],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane tie rods: forces in three rods",
        version="1.0.0",
        summary="Forces in the three rods that tie a tower crane mast to a building, from the horizontal force and the torsion of the tie, for one direction or as the worst case over all directions.",
        keywords=(
            "tower crane tie rod force",
            "three rod wall tie tower crane",
            "tower crane anchorage frame bar force",
            "tie-in strut torsion",
            "塔吊 附着杆 内力",
            "三杆 附墙 扭矩",
            "附着杆 轴力 包络",
        ),
        inputs=(
            Param(
                "rods",
                "Three rows, one for each rod, with both ends seen from above. The middle of the mast is the origin.",
                kind="table",
                min_rows=3,
                max_rows=3,
                fields=(
                    Param("mast_x", "End at the mast, along the wall.", unit="m", symbol="x_m"),
                    Param("mast_y", "End at the mast, toward the wall.", unit="m", symbol="y_m"),
                    Param("wall_x", "End at the building, along the wall.", unit="m", symbol="x_w"),
                    Param("wall_y", "End at the building, toward the wall.", unit="m", symbol="y_w"),
                ),
            ),
            Param("force", "Horizontal force of the mast on this tie.", unit="kN", symbol="F", hard_min=0.0),
            optional_zero(
                "torsion", "Torsion of the mast on this tie, anticlockwise from above.", "kN*m", "T", "no torsion"
            ),
            Param(
                "force_angle",
                "Direction of the force, from along the wall toward the wall. Empty: worst case of all directions and both senses of torsion.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=-360.0,
                hard_max=360.0,
            ),
        ),
        outputs=(
            Output("largest_force", "Largest rod force by amount.", "kN", "N_max"),
            Output("largest_rod", "Rod with this force.", "1", "i"),
            Output(
                "worst_angle", "Direction of the force that loads this rod most, or the opposite one.", "deg", "φ_w"
            ),
            Output("first_rod", "Force in rod 1. For one direction tension is positive, else the amount.", "kN", "N_1"),
            Output("second_rod", "Force in rod 2, in the same way.", "kN", "N_2"),
            Output("third_rod", "Force in rod 3, in the same way.", "kN", "N_3"),
            Output("first_length", "Length of rod 1.", "m", "l_1"),
            Output("second_length", "Length of rod 2.", "m", "l_2"),
            Output("third_length", "Length of rod 3.", "m", "l_3"),
        ),
        formulas=(
            "l_i = √((x_w − x_m)² + (y_w − y_m)²), a_i = (x_w − x_m)/l_i, b_i = (y_w − y_m)/l_i, c_i = x_m·b_i − y_m·a_i",
            "Σ N_i·a_i = −F·cos φ, Σ N_i·b_i = −F·sin φ, Σ N_i·c_i = −T",
            "From these: N_i = F·(u_i·cos φ + v_i·sin φ) + T·t_i",
            "Worst case: N_i = F·√(u_i² + v_i²) + T·|t_i|, φ_w = arctan(v_i/u_i)",
        ),
        assumptions=(
            "The rods are straight, lie in one level and have hinges at both ends.",
            "The frame around the mast is stiff.",
        ),
        limitations=(
            "Only for three rods. Four rods share the force by their stiffness.",
            "In the worst case all rods show their own largest force. These do not act at the same time.",
            "Buckling of the rods, their pins, the anchors and the building are separate checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-5201", "mechanical/K-2401"),
        formula=_formula,
    )
)
