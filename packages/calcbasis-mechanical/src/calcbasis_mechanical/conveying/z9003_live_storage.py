"""mechanical/Z-9003 — live capacity of a stockpile over reclaim openings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import REPOSE, bisect, scope_error

CALC_ID = "mechanical/Z-9003"


NODES = (0.1834346424956498, 0.5255324099163290, 0.7966664774136267, 0.9602898564975363)
WEIGHTS = (0.3626837833783620, 0.3137066458778873, 0.2223810344533745, 0.1012285362903763)


def _gauss(f, low: float, high: float) -> float:
    half, middle = (high - low) / 2.0, (high + low) / 2.0
    return half * sum(w * (f(middle - half * x) + f(middle + half * x)) for x, w in zip(NODES, WEIGHTS, strict=True))


def _graded(f, low: float, high: float, parts: int = 6) -> float:
    """Integral of a function with a kink or root at either end: pieces shrink towards both ends."""
    if high <= low:
        return 0.0
    cuts = [0.0] + [0.5 * 0.25 ** (parts - i) for i in range(parts + 1)]
    cuts += [1.0 - c for c in reversed(cuts[:-1])]
    return sum(_gauss(f, low + (high - low) * a, low + (high - low) * b) for a, b in zip(cuts, cuts[1:], strict=False))


def _live(rise: float, draw: float, openings: list[float], limit: float) -> float:
    """Volume over the craters of a pile of height 1; only openings with x >= 0 are walked, by symmetry."""

    def strip(x: float, x0: float) -> float:
        def left(y: float) -> float:
            return 1.0 - rise * math.hypot(x, y) - draw * math.hypot(x - x0, y)

        if left(0.0) <= 0.0:
            return 0.0
        edge = bisect(lambda y: -left(y), 0.0, 1.0 / rise)
        return 2.0 * _graded(left, 0.0, edge)

    total = 0.0
    for x0 in openings:
        near = max(0.0, x0 - limit)
        far = x0 + limit if x0 < max(openings) else 1.0 / rise
        # ends of the crater on the middle line
        near = max(near, (draw * x0 - 1.0) / (draw - rise)) if draw > rise else near
        far = min(far, (1.0 + draw * x0) / (rise + draw))
        total += _graded(lambda x, x0=x0: strip(x, x0), near, x0) + _graded(lambda x, x0=x0: strip(x, x0), x0, far)
    return 2.0 * total


def _formula(v, ctx):
    rise, draw = math.tan(math.radians(v["repose_angle"])), math.tan(math.radians(v["drawdown_angle"]))
    height, count = v["height"], int(v["openings"])
    whole = math.pi / (3.0 * rise**2)
    if count == 1:
        share = (rise / (rise + draw)) ** 2
    else:
        if v["spacing"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: spacing is needed.", hint="Give the distance of the openings."
            )
        gap = v["spacing"] / height
        if gap * (count - 1) / 2.0 >= 1.0 / rise:
            raise scope_error(CALC_ID, "the outer openings lie outside the pile.", "Reduce number or spacing.")
        places = [gap * (i - (count - 1) / 2.0) for i in range(count)]
        share = _live(rise, draw, [x for x in places if x >= -1e-12 * gap], gap / 2.0) / whole
    total = whole * height**3 * v["bulk_density"] / 1000.0
    return {
        "live_mass": share * total,
        "live_volume": share * whole * height**3,
        "total_mass": total,
        "dead_mass": (1.0 - share) * total,
        "live_share": share,
        "crater_diameter": 2.0 * height / (rise + draw),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Live capacity of a stockpile over reclaim openings",
        version="1.0.0",
        summary="Material of a conical pile that flows out by itself through one opening below the middle or through several in a row, and what stays as dead stock.",
        keywords=(
            "live storage",
            "dead stock",
            "reclaim tunnel",
            "drawdown angle",
            "surge pile",
            "活堆",
            "死料",
            "地下出料口",
            "卸料角",
            "有效容量",
        ),
        inputs=(
            Param(
                "repose_angle",
                "Angle of repose of the pile.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=80.0,
            ),
            Param(
                "drawdown_angle",
                "Angle of the crater that is left above an opening.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
            ),
            Param("height", "Height of the pile.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "openings",
                "Number of openings in a row through the middle.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one opening in the middle",
                hard_min=1.0,
                whole=True,
                hard_max=25.0,
            ),
            Param(
                "spacing",
                "Distance between openings, evenly placed about the middle.",
                unit="m",
                symbol="e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("live_mass", "Mass that flows out by itself.", "t", "M_l"),
            Output("live_volume", "Its volume.", "m**3", "V_l"),
            Output("total_mass", "Mass of the pile.", "t", "M"),
            Output("dead_mass", "Mass that stays.", "t", "M_d"),
            Output("live_share", "Live share of the pile.", "1", "λ"),
            Output("crater_diameter", "Diameter of the crater above an opening in the middle of the pile.", "m", "D_c"),
        ),
        formulas=(
            "V_l = ∫ max(0, H − ρ_0·tan α − tan β·min_i ρ_i) dA",
            "one opening: λ = (tan α/(tan α + tan β))²",
            "D_c = 2·H/(tan α + tan β), M = ρ·π·H³/(3·tan² α)",
        ),
        assumptions=(
            "The openings lie at ground level and are small against the pile.",
            "The crater above each opening is a cone; material slides in from above until its slope is left.",
        ),
        limitations=(
            "Cohesive, wet or frozen material leaves steep craters or pipes: the live share is then much smaller. Give the drawdown angle that was seen on the plant.",
            "A dozer can push the dead stock to the openings.",
        ),
        sources=(REPOSE,),
        related=(
            "mechanical/Z-9001",
            "mechanical/Z-9002",
            "mechanical/Z-7106",
        ),
        formula=_formula,
    )
)
