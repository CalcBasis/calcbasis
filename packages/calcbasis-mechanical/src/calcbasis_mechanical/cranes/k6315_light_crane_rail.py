"""mechanical/K-6315 — hanger distance of a light crane rail."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6315"


def _formula(v, ctx):
    load, wheels = v["load"], v["wheel_distance"]
    line = v["rail_mass"] / 1000.0 * GRAVITY
    bend = v["elastic_modulus"] * v["inertia"] * 0.01  # kN·m²
    limit = v["permissible_stress"] * v["section_modulus"] / 1000.0  # kN·m

    def shares(span):
        """Moment and deflection for a load of 1 kN, then for the own weight."""
        near = (span / 2.0 - wheels / 4.0) ** 2 / span if wheels < 2.0 * span else 0.0
        moment = max(near if wheels <= span * (2.0 - math.sqrt(2.0)) else 0.0, span / 8.0)
        side = (span - wheels) / 2.0
        pair = side * (3.0 * span**2 - 4.0 * side**2) / 48.0 if side > 0.0 else 0.0
        return moment, line * span**2 / 8.0, max(pair, span**3 / 96.0) / bend, 5.0 * line * span**4 / (384.0 * bend)

    def strong(span):
        a, b, _, _ = shares(span)
        return a * load + b <= limit

    def stiff(span):
        _, _, c, d = shares(span)
        return c * load + d <= span / v["deflection_ratio"]

    def longest(good):
        low, high = 0.0, 0.01
        while good(high):
            low, high = high, 2.0 * high
        for _ in range(100):
            mid = 0.5 * (low + high)
            if good(mid):
                low = mid
            else:
                high = mid
        return low

    by_stress, by_sag = longest(strong), longest(stiff)
    out = {"stress_span": by_stress, "sag_span": by_sag, "longest_span": min(by_stress, by_sag)}
    span = v["span"]
    if span is not None:
        a, b, c, d = shares(span)
        out |= {
            "moment": a * load + b,
            "stress": (a * load + b) / v["section_modulus"] * 1000.0,
            "deflection": (c * load + d) * 1000.0,
            "largest_load": max(min((limit - b) / a, (span / v["deflection_ratio"] - d) / c), 0.0),
            "hanger_load": load / 2.0 * (1.0 + max(1.0 - wheels / span, 0.0)) + line * span,
        }
        if span > out["longest_span"] * (1.0 + 1e-9):
            ctx.warn("span_too_long", "The hangers are farther apart than stress or deflection allow.")
    end = v["end_length"]
    if end > 0.0:
        out["end_moment"] = load / 2.0 * (end + max(end - wheels, 0.0)) + line * end**2 / 2.0
        if out["end_moment"] > limit * (1.0 + 1e-9):
            ctx.warn("end_too_long", "The free end bends the rail more than its strength allows.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Light crane rail: distance of the hangers",
        version="1.0.0",
        summary="Largest distance of the hangers of a light crane rail for a trolley with two pairs of wheels, from stress and deflection, with the largest load, the hanger load and the free end of the rail.",
        keywords=(
            "light crane system rail hanger spacing",
            "workstation crane track span",
            "enclosed track crane allowable span",
            "aluminium crane rail span for load",
            "轻型 悬挂 轨道 吊点 间距",
            "组合式 悬挂 起重机 轨道 跨距",
            "KBK 轨道 吊点 间距",
            "柔性 吊 轨道 允许 载荷",
        ),
        inputs=(
            positive("load", "Force on the trolley from load, hoist and trolley, with the lifting factor.", "kN", "P"),
            optional_zero(
                "wheel_distance",
                "Distance of the two wheel pairs of the trolley, or of two trolleys on a load bar.",
                "m",
                "e",
                "one point",
            ),
            positive("rail_mass", "Mass of the rail for each metre.", "kg/m", "q"),
            positive("inertia", "Second moment of area of the rail.", "cm**4", "I"),
            positive("section_modulus", "Smallest section modulus of the rail.", "cm**3", "W"),
            positive("permissible_stress", "Permissible bending stress.", "MPa", "σ_a"),
            positive(
                "deflection_ratio",
                "Limit of span over deflection, such as 350 or 500, from your code or the maker.",
                None,
                "λ",
            ),
            positive("span", "Distance of the hangers to check.", "m", "a", required=False),
            optional_zero("end_length", "Free end of the rail past the last hanger.", "m", "c", "no free end"),
            Param(
                "elastic_modulus",
                "Elastic modulus. About 70 GPa for aluminium.",
                unit="GPa",
                symbol="E",
                default=210.0,
                default_reason="steel rail",
                hard_min=1.0,
                hard_max=400.0,
            ),
        ),
        outputs=(
            Output("longest_span", "Largest distance of the hangers.", "m", "a_m"),
            Output("stress_span", "Largest distance from the stress.", "m", "a_1"),
            Output("sag_span", "Largest distance from the deflection.", "m", "a_2"),
            Output("largest_load", "Largest trolley force for the distance a.", "kN", "P_m"),
            Output("moment", "Bending moment for the distance a.", "kN*m", "M"),
            Output("stress", "Bending stress for the distance a.", "MPa", "σ"),
            Output("deflection", "Deflection for the distance a.", "mm", "f"),
            Output("hanger_load", "Largest load on one hanger.", "kN", "R"),
            Output("end_moment", "Bending moment at the last hanger from the free end.", "kN*m", "M_c"),
        ),
        formulas=(
            "M = P·(a/2 − e/4)²/a + q·g·a²/8, e ≤ 0.586·a",
            "M = P·a/8 + q·g·a²/8, e > 0.586·a",
            "f = max[P·b·(3·a² − 4·b²)/(48·E·I), P·a³/(96·E·I)] + 5·q·g·a⁴/(384·E·I), b = (a − e)/2",
            "σ = M/W, a_1: M(a_1) = σ_a·W, a_2: f(a_2) = a_2/λ",
            "a_m = min(a_1, a_2), P_m: M = σ_a·W or f = a/λ",
            "R = P·(2 − e/a)/2 + q·g·a, e < a",
            "M_c = P·(2·c − e)/2 + q·g·c²/2, e < c",
        ),
        assumptions=(
            "Each length of rail rests freely between two hangers. A rail that runs through bends less.",
            "Both wheel pairs carry the same load.",
            "The deflection is taken with the trolley in the middle or with one wheel pair in the middle.",
        ),
        limitations=(
            "Wheels inside a hollow rail also bend its lips. Only the tables of the maker cover that.",
            "Side forces, twist and the joints between rail lengths are left out.",
            "Keep joints close to the hangers.",
            "The hangers and the ceiling need their own check.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-3212",
            "mechanical/K-8104",
            "mechanical/K-3412",
        ),
        formula=_formula,
    )
)
