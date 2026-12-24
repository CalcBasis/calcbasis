"""mechanical/H-4102 — view factors of two coaxial discs and the wall between them."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import positive, scope_error
from ._radiation import AHTT_VIEW

CALC_ID = "mechanical/H-4102"


def _formula(v, ctx):
    r1, h = v["diameter_1"] / 2000.0, v["height"] / 1000.0
    r2 = v["diameter_2"] / 2000.0 if v["diameter_2"] is not None else r1
    if not all(1e-4 <= r / h <= 1e4 for r in (r1, r2)):
        raise scope_error(
            CALC_ID, "diameter and height differ by more than 20000 times.", "The formula would lose its digits."
        )
    # F_12 = 2·r_2²/(S + √(S² − 4·r_1²·r_2²)) with S = r_1² + r_2² + h²; the root is written as a product.
    total = r1**2 + r2**2 + h**2
    root = math.hypot(h, r1 - r2) * math.hypot(h, r1 + r2)
    common = 2.0 / (total + root)
    wall = math.pi * (r1 + r2) * math.hypot(h, r1 - r2)
    ahead, back = common * r2**2, common * r1**2

    def rest(p, q):  # 1 − F from the disc of radius p to that of radius q, without a difference of near numbers
        gap = p * p - q * q
        near = root + gap if gap >= 0.0 else h * h * (h * h + 2.0 * (p * p + q * q)) / (root - gap)
        return (h * h + near) / (total + root)

    rest_1, rest_2 = rest(r1, r2), rest(r2, r1)
    to_1, to_2 = math.pi * r1**2 * rest_1 / wall, math.pi * r2**2 * rest_2 / wall
    return {
        "disc_1_to_2": ahead,
        "disc_2_to_1": back,
        "disc_1_to_wall": rest_1,
        "disc_2_to_wall": rest_2,
        "wall_to_disc_1": to_1,
        "wall_to_disc_2": to_2,
        "wall_to_wall": max(1.0 - to_1 - to_2, 0.0),
        "wall_area": wall,
    }


register(
    Calculation(
        id=CALC_ID,
        name="View factors of two coaxial discs and the cylinder or cone between them",
        version="1.0.0",
        summary=(
            "All view factors in a cylinder or truncated cone: between the two ends, from the ends to the side "
            "wall, from the wall to the ends and to itself. For round furnaces, crucibles, heaters with a shade, "
            "ducts and drilled holes."
        ),
        keywords=(
            "view factor coaxial discs",
            "view factor cylinder side to base",
            "configuration factor truncated cone",
            "view factor parallel disks",
            "radiation inside a cylinder",
            "角系数 同轴圆盘",
            "角系数 圆柱侧面",
            "圆台角系数",
            "平行圆盘角系数",
            "圆筒内辐射",
        ),
        inputs=(
            positive("diameter_1", "Diameter of end 1.", "mm", "D_1"),
            positive("diameter_2", "Diameter of end 2; that of end 1 for a cylinder.", "mm", "D_2", required=False),
            positive("height", "Distance of the ends.", "mm", "H"),
        ),
        outputs=(
            Output("disc_1_to_2", "From end 1 to end 2.", "1", "F_12"),
            Output("disc_2_to_1", "From end 2 to end 1.", "1", "F_21"),
            Output("disc_1_to_wall", "From end 1 to the wall.", "1", "F_1w"),
            Output("disc_2_to_wall", "From end 2 to the wall.", "1", "F_2w"),
            Output("wall_to_disc_1", "From the wall to end 1.", "1", "F_w1"),
            Output("wall_to_disc_2", "From the wall to end 2.", "1", "F_w2"),
            Output("wall_to_wall", "From the wall to itself.", "1", "F_ww"),
            Output("wall_area", "Area of the wall.", "m**2", "A_w"),
        ),
        formulas=(
            "R_1 = D_1/(2·H), R_2 = D_2/(2·H), X = 1 + (1 + R_2²)/R_1²",
            "F_12 = ½·[X − √(X² − 4·(R_2/R_1)²)], F_21 = F_12·(D_1/D_2)²",
            "F_1w = 1 − F_12, F_2w = 1 − F_21",
            "A_w = π·(D_1 + D_2)/2·√(H² + (D_1 − D_2)²/4)",
            "F_w1 = A_1·F_1w/A_w, F_w2 = A_2·F_2w/A_w, F_ww = 1 − F_w1 − F_w2",
        ),
        assumptions=(
            "All surfaces are diffuse; the ends are flat, parallel and on one axis.",
            "Nothing stands inside.",
        ),
        limitations=("An open end counts as a black disc with the temperature behind it.",),
        sources=(AHTT_VIEW,),
        related=(
            "mechanical/H-4101",
            "mechanical/H-4004",
            "mechanical/H-4005",
        ),
        formula=_formula,
    )
)
