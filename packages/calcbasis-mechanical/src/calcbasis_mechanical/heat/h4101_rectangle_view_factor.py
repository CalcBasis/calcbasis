"""mechanical/H-4101 — view factor of parallel and perpendicular rectangles."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error
from ._radiation import AHTT_VIEW

CALC_ID = "mechanical/H-4101"


def parallel(x: float, y: float) -> float:
    p, q = math.hypot(1.0, x), math.hypot(1.0, y)
    logarithm = math.log(p) + math.log(q) - math.log(math.hypot(1.0, x, y))
    rest = x * q * math.atan(x / q) + y * p * math.atan(y / p) - x * math.atan(x) - y * math.atan(y)
    return 2.0 / (math.pi * x * y) * (logarithm + rest)


def perpendicular(w: float, h: float) -> float:
    a, b = w * w, h * h
    s = a + b
    arcs = w * math.atan(1.0 / w) + h * math.atan(1.0 / h) - math.sqrt(s) * math.atan(1.0 / math.sqrt(s))
    logarithm = (
        math.log1p(a * b / (1.0 + s))
        + a * (math.log(a / s) + math.log1p(b / (1.0 + a)))
        + b * (math.log(b / s) + math.log1p(a / (1.0 + b)))
    )
    return (arcs + logarithm / 4.0) / (math.pi * w)


def _formula(v, ctx):
    a, b = v["width"], v["length"]
    side = {"parallel": "distance", "perpendicular": "height"}
    wanted, other = side[v["arrangement"]], side["perpendicular" if v["arrangement"] == "parallel" else "parallel"]
    if v[wanted] is None or v[other] is not None:
        raise CalcError(
            "missing_input" if v[wanted] is None else "invalid_value",
            f"{CALC_ID}: {v['arrangement']} rectangles need {wanted}, not {other}.",
            hint="distance belongs to parallel, height to perpendicular rectangles.",
        )
    ratios = (a / v[wanted], b / v[wanted]) if wanted == "distance" else (b / a, v[wanted] / a)
    if not all(1e-3 <= r <= 1e3 for r in ratios):
        raise scope_error(CALC_ID, "the sides differ by more than 1000 times.", "The formula would lose its digits.")
    if wanted == "distance":
        factor, second = parallel(*ratios), a * b
    else:
        factor, second = perpendicular(*ratios), a * v[wanted]
    return {
        "view_factor": factor,
        "view_factor_back": factor * a * b / second,
        "to_rest": 1.0 - factor,
        "area_1": a * b / 1e6,
        "area_2": second / 1e6,
        "exchange_area": factor * a * b / 1e6,
    }


register(
    Calculation(
        id=CALC_ID,
        name="View factor between parallel or perpendicular rectangles",
        version="1.0.0",
        summary=(
            "Share of the radiation leaving one rectangle that reaches another: two equal rectangles facing each "
            "other, or two that meet at a right angle along a common edge, with the factor back: walls and floor "
            "of rooms, ovens and furnaces."
        ),
        keywords=(
            "view factor parallel rectangles",
            "view factor perpendicular rectangles",
            "configuration factor adjacent walls",
            "shape factor floor to wall",
            "angle factor rectangles",
            "角系数 平行矩形",
            "角系数 垂直矩形",
            "相邻墙面角系数",
            "辐射角系数",
            "形状系数 矩形",
        ),
        inputs=(
            Param(
                "arrangement",
                "Equal rectangles opposite each other, or two at a right angle with a common edge.",
                kind="choice",
                choices=("parallel", "perpendicular"),
            ),
            positive("width", "First side of the rectangles; for perpendicular ones the common edge.", "mm", "a"),
            positive(
                "length",
                "Second side of the parallel rectangles, or that of rectangle 1 away from the edge.",
                "mm",
                "b",
            ),
            positive("distance", "Distance of the parallel rectangles.", "mm", "s", required=False),
            positive("height", "Side of rectangle 2 away from the common edge.", "mm", "c", required=False),
        ),
        outputs=(
            Output("view_factor", "View factor from rectangle 1 to rectangle 2.", "1", "F_12"),
            Output("view_factor_back", "View factor from rectangle 2 to rectangle 1.", "1", "F_21"),
            Output("to_rest", "Share that leaves rectangle 1 for all other directions.", "1", "F_1r"),
            Output("area_1", "Area of rectangle 1.", "m**2", "A_1"),
            Output("area_2", "Area of rectangle 2.", "m**2", "A_2"),
            Output("exchange_area", "Exchange area A_1·F_12.", "m**2", "S_12"),
        ),
        formulas=(
            "parallel: X = a/s, Y = b/s",
            (
                "F_12 = 2/(π·X·Y)·{ln √[(1 + X²)·(1 + Y²)/(1 + X² + Y²)] + X·√(1 + Y²)·arctan(X/√(1 + Y²)) + Y·√(1 + "
                "X²)·arctan(Y/√(1 + X²)) − X·arctan X − Y·arctan Y}"
            ),
            "perpendicular: W = b/a, H = c/a, S = W² + H²",
            (
                "F_12 = 1/(π·W)·{W·arctan(1/W) + H·arctan(1/H) − √S·arctan(1/√S) + ¼·ln[(1 + W²)·(1 + H²)/(1 + "
                "S)·(W²·(1 + S)/((1 + W²)·S))^(W²)·(H²·(1 + S)/((1 + H²)·S))^(H²)]}"
            ),
            "F_21 = F_12·A_1/A_2, F_1r = 1 − F_12, S_12 = A_1·F_12",
        ),
        assumptions=("Both surfaces are diffuse and nothing stands between them.",),
        limitations=(
            (
                "Rectangles that are shifted or do not share the whole edge: split them and add A·F, as in example "
                "10.2 of the source."
            ),
            "Distances far above 1000 times the sides, or far below 1/1000, lose digits.",
        ),
        sources=(AHTT_VIEW,),
        related=(
            "mechanical/H-4102",
            "mechanical/H-4104",
            "mechanical/H-4004",
            "mechanical/H-4005",
        ),
        formula=_formula,
    )
)
