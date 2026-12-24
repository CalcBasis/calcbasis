"""mechanical/C-4608 — Moments of a round slab by elastic plate theory."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import not_negative, positive, zero
from ._round_plate import PLATE_THEORY, RoundPlate

CALC_ID = "mechanical/C-4608"
SCOPE = "Elastic theory of thin plates. It is not tied to one code. Regional codes may ask for other methods."


def _formula(v, ctx):
    a, nu = v["radius"], v["poisson_ratio"]
    column, small = v["column_load"], v["column_radius"]
    ring, middle = v["ring_load"], v["ring_radius"]
    if column > 0.0 and small is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: column_load needs column_radius.",
            hint="For a square column take the circle of the same area.",
        )
    if ring > 0.0 and middle is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: ring_load needs ring_radius.",
            hint="Radius of the middle line of the wall or of the columns.",
        )
    for name, value in (("column_radius", small), ("ring_radius", middle), ("support_radius", v["support_radius"])):
        if value is not None and value > a * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {name} is larger than the slab.",
                hint="All radii start at the middle of the slab, in m.",
            )
    even = v["even_load"] * math.pi * a * a
    total = column + ring + even
    if column + ring <= 0.0 and (v["support"] == "ground" or total <= 0.0):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: there is no load that bends the slab.",
            hint="An even load on even ground pressure bends nothing. Give column_load or ring_load.",
        )
    discs, rings = [], []
    if column > 0.0:
        discs.append((small, column))
    if ring > 0.0:
        rings.append((middle, ring))
    result = {}
    if v["support"] == "ground":
        discs.append((a, -(column + ring)))
        result["ground_pressure"] = total / (math.pi * a * a)
    else:
        hold = a if v["support_radius"] is None else v["support_radius"]
        if even > 0.0:
            discs.append((a, even))
        rings.append((hold, -total))
        result["support_reaction"] = total / (2.0 * math.pi * hold)
    plate = RoundPlate(a, nu, rings, discs)
    places = sorted({a * i / 400.0 for i in range(401)} | {r for r, _ in rings})
    values = [(r, *plate.moments(r)) for r in places]
    high = max(max(m, t) for _, m, t in values)
    low = min(min(m, t) for _, m, t in values)
    result["centre_moment"] = values[0][1]
    result["edge_hoop_moment"] = values[-1][2]
    result["largest_moment"], result["smallest_moment"] = max(high, 0.0), min(low, 0.0)
    result["largest_place"] = next(r for r, m, t in values if max(m, t) >= high - 1e-9 * max(abs(high), abs(low)))
    result["smallest_place"] = next(r for r, m, t in values if min(m, t) <= low + 1e-9 * max(abs(high), abs(low)))
    if v["place"] is not None:
        if v["place"] > a * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: place lies outside the slab.",
                hint="Give a radius from the middle of the slab.",
            )
        result["radial_moment"], result["hoop_moment"] = plate.moments(min(v["place"], a))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Moments of a round slab by elastic plate theory",
        version="1.0.0",
        summary="Radial and hoop moments of a round slab with an even load, a column in the middle and a round wall or ring of columns, on even ground pressure or on a ring support, from elastic plate theory.",
        keywords=(
            "round base slab bends",
            "how strongly does a round slab bend",
            "round slab",
            "circular plate",
            "circular footing",
            "ring load",
            "radial moment",
            "tangential moment",
            "tank foundation",
            "圆形板",
            "圆板弯矩",
            "圆形基础",
            "环形荷载",
            "径向弯矩",
            "环向弯矩",
            "薄板理论",
            "塔基础",
        ),
        inputs=(
            positive("radius", "Outer radius of the slab.", "m", "a"),
            Param(
                "support",
                "What carries the slab: ground with an even pressure, or a round wall or ring of piles.",
                kind="choice",
                choices=("ground", "ring"),
            ),
            positive(
                "support_radius",
                "Radius of the ring that carries the slab. Without it, the outer edge.",
                "m",
                "b",
                False,
            ),
            zero("column_load", "Load of a column in the middle.", "kN", "N_c", "no column in the middle"),
            positive("column_radius", "Radius of the circle on which this load acts.", "m", "c", False),
            zero(
                "ring_load",
                "Load of a round wall or of a ring of columns, for the whole ring.",
                "kN",
                "N_r",
                "no wall on the slab",
            ),
            positive("ring_radius", "Radius of its middle line.", "m", "r_w", False),
            zero("even_load", "Even load on the whole slab.", "kPa", "q", "no even load"),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the slab.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="concrete (GB/T 50010, 4.1.8)",
                hard_min=0.0,
                hard_max=0.5,
            ),
            not_negative("place", "Radius at which the moments are wanted.", "m", "r", False),
        ),
        outputs=(
            Output("centre_moment", "Moment in the middle in every direction, per metre.", "kN*m/m", "M_0"),
            Output("largest_moment", "Largest moment per metre with tension at the bottom.", "kN*m/m", "M_max"),
            Output("largest_place", "Radius where it acts.", "m", "r_max"),
            Output("smallest_moment", "Largest moment per metre with tension at the top, negative.", "kN*m/m", "M_min"),
            Output("smallest_place", "Radius where it acts.", "m", "r_min"),
            Output("edge_hoop_moment", "Hoop moment at the outer edge per metre.", "kN*m/m", "M_ta"),
            Output("radial_moment", "Radial moment at the given place per metre.", "kN*m/m", "M_r"),
            Output("hoop_moment", "Hoop moment at the given place per metre.", "kN*m/m", "M_t"),
            Output("ground_pressure", "Even ground pressure.", "kPa", "p"),
            Output("support_reaction", "Reaction of the ring per metre of its length.", "kN/m", "R"),
        ),
        formulas=(
            "ring load W at c: S = 0 for r ≤ c",
            "S = W/(8π)·(2·ln(r/c) − 1 + c²/r²), T = W/(8π)·(2·ln(r/c) + 1 − c²/r²)",
            "even load W on radius c, r ≤ c: S = W·r²/(16π·c²), T = 3·S",
            "r > c: S = W/(4π)·(ln(r/c) + c²/(4·r²)), T = W/(4π)·(ln(r/c) + 1 − c²/(4·r²))",
            "M_r = C − T − ν·S, M_t = C − S − ν·T, C from M_r(a) = 0",
            "p = (N_c + N_r)/(π·a²) + q, R = (N_c + N_r + q·π·a²)/(2π·b)",
        ),
        assumptions=(
            "The slab has the same thickness everywhere, a free edge and no hole.",
            "All loads are the same all round.",
            "The ground pressure is even. On stiff ground it gathers below the loads and the moments are smaller.",
        ),
        limitations=(
            SCOPE,
            "For a slab with an earthquake or wind moment use mechanical/C-4601.",
            "Check punching and shear around the column and the wall.",
            "Uneven ground pressure below a flexible slab: mechanical/C-5006.",
        ),
        sources=(PLATE_THEORY,),
        related=(
            "mechanical/C-4601",
            "mechanical/C-4602",
            "mechanical/C-5006",
            "mechanical/C-2003",
        ),
        formula=_formula,
    )
)
