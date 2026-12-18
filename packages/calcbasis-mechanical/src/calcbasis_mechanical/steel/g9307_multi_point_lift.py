"""mechanical/G-9307 — vertical load at each lifting point of a multi-point lift, from the centre of gravity."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9307"

STATICS = Source(
    title="Statics of a rigid body hung from several points: vertical equilibrium and moments about two "
    "horizontal axes; plane distribution for more than three points",
    license_status="public_domain",
    note="Two points in line with the centre of gravity and three points not in line are statically "
    "determinate. With more points the shares depend on sling stiffness; the plane distribution "
    "R_i = a + b·x_i + c·y_i is the result for a rigid load on identical elastic slings.",
)


def point_loads(points: list[tuple[float, float]], cg: tuple[float, float], weight: float) -> list[float]:
    """Vertical load at each point for a rigid body on identical vertical springs."""
    n = len(points)
    mx = sum(x for x, _ in points) / n
    my = sum(y for _, y in points) / n
    rel = [(x - mx, y - my) for x, y in points]
    ex, ey = cg[0] - mx, cg[1] - my
    sxx = sum(x * x for x, _ in rel)
    syy = sum(y * y for _, y in rel)
    sxy = sum(x * y for x, y in rel)
    size = math.sqrt(max(sxx + syy, 0.0) / n)
    if size <= 1e-9:
        raise CalcError(
            "invalid_value",
            "All the lifting points are at the same place.",
            hint="Give at least two lifting points at different positions.",
        )
    det = sxx * syy - sxy**2
    if det > 1e-9 * (sxx + syy) ** 2:
        b = weight * (syy * ex - sxy * ey) / det
        c = weight * (sxx * ey - sxy * ex) / det
        return [weight / n + b * x + c * y for x, y in rel]
    # The points lie on one line: the centre of gravity must be on it too.
    angle = 0.5 * math.atan2(2.0 * sxy, sxx - syy)
    ux, uy = math.cos(angle), math.sin(angle)
    off = -ex * uy + ey * ux
    if abs(off) > 1e-6 * size:
        raise CalcError(
            "invalid_value",
            f"The lifting points lie on one line and the centre of gravity is {abs(off):.4g} mm off that "
            "line: the load would rotate about the line.",
            hint="Move the centre of gravity onto the line of the lifting points, or add a lifting point off the line.",
        )
    along = [x * ux + y * uy for x, y in rel]
    b = weight * (ex * ux + ey * uy) / sum(s * s for s in along)
    return [weight / n + b * s for s in along]


def _formula(v, ctx):
    points = [(row["x"], row["y"]) for row in v["points"]]
    for i, p in enumerate(points):
        for j in range(i):
            if math.dist(p, points[j]) <= 1e-9:
                raise CalcError(
                    "invalid_value",
                    f"Lifting points {j + 1} and {i + 1} are at the same place.",
                    hint="Enter each lifting point once.",
                )
    n = len(points)
    weight = v["load"] * v["dynamic_factor"]
    loads = point_loads(points, (v["cg_x"], v["cg_y"]), weight)
    loads = [0.0 if abs(r) < 1e-9 * weight else r for r in loads]
    report = round(v["report_point"])
    if not 1 <= report <= n:
        raise CalcError(
            "invalid_value",
            f"report_point is {report}, but the lifting points are numbered 1 to {n}.",
            hint="Give the row number of the lifting point in the points table.",
        )
    top, low = max(loads), min(loads)
    if low < 0.0:
        ctx.warn(
            "negative_point_load",
            "A lifting point gets a negative load: the centre of gravity lies outside the lifting points, "
            "that sling goes slack and the load will tilt until it finds a new balance.",
        )
    xs = sorted({round(x, 6) for x, _ in points})
    ys = sorted({round(y, 6) for _, y in points})
    out = {
        "point_load": loads[report - 1],
        "max_point_load": top,
        "max_load_point": float(loads.index(top) + 1),
        "min_point_load": low,
        "max_share": top / weight,
        "equal_share": weight / n,
        "unevenness": top / (weight / n),
        "factored_load": weight,
    }
    if n >= 4:
        ctx.warn(
            "indeterminate_lift",
            "With four or more lifting points the shares depend on sling lengths and stiffness. The plane "
            "distribution given here assumes identical slings and a rigid load; without an equalising "
            "arrangement, also design for the load carried by fewer points.",
        )
        centred = math.dist((v["cg_x"], v["cg_y"]), (sum(xs) / 2.0, sum(ys) / 2.0)) <= 1e-6 * (xs[-1] - xs[0])
        if n == 4 and len(xs) == 2 and len(ys) == 2 and centred:
            out["two_point_load"] = weight / 2.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Load at each lifting point of a multi-point lift",
        version="1.0.0",
        summary=(
            "Vertical load at each lifting point of a load lifted from two or more points, from the plan "
            "position of the points and of the centre of gravity. Two points in line with the centre of "
            "gravity and three points are solved by statics; for four or more points the plane distribution "
            "for a rigid load on identical slings is given. Returns the load at a chosen point, the largest "
            "and smallest point loads and how uneven the distribution is."
        ),
        keywords=(
            "lifting point load",
            "centre of gravity lift",
            "multi-point lift",
            "four point lift load distribution",
            "lifting lug reaction",
            "多点吊装",
            "吊点荷载分配",
            "吊点反力",
            "重心",
            "四点吊",
        ),
        inputs=(
            Param("load", "Weight lifted.", unit="kN", symbol="W", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "points",
                "Lifting points in plan, one per row, from any datum.",
                kind="table",
                min_rows=2,
                max_rows=12,
                fields=(
                    Param("x", "Plan coordinate x of the lifting point.", unit="mm"),
                    Param("y", "Plan coordinate y of the lifting point.", unit="mm"),
                ),
            ),
            Param(
                "cg_x", "Plan coordinate x of the centre of gravity, same datum as the points.", unit="mm", symbol="x_G"
            ),
            Param(
                "cg_y", "Plan coordinate y of the centre of gravity, same datum as the points.", unit="mm", symbol="y_G"
            ),
            Param(
                "report_point",
                "Row number of the lifting point whose load is reported.",
                symbol="i",
                whole=True,
                hard_min=1.0,
                default=1.0,
                default_reason="The first lifting point in the table is reported when none is chosen.",
            ),
            Param(
                "dynamic_factor",
                "Factor on the weight for dynamic effects during lifting.",
                symbol="φ",
                hard_min=1.0,
                default=1.0,
                default_reason="1.0 gives the static loads; the dynamic allowance depends on the crane, the "
                "lifting speed and the governing standard, so it is left to the user.",
            ),
        ),
        outputs=(
            Output("point_load", "Vertical load at the chosen lifting point.", "kN", "R_i"),
            Output("max_point_load", "Largest vertical load at any lifting point.", "kN", "R_max"),
            Output("max_load_point", "Row number of the lifting point with the largest load."),
            Output(
                "min_point_load",
                "Smallest vertical load at any lifting point; negative means a slack sling.",
                "kN",
                "R_min",
            ),
            Output("max_share", "Largest point load as a fraction of the factored weight.", "1", "R_max/(φ·W)"),
            Output("unevenness", "Largest point load divided by an equal share.", "1", "k"),
            Output(
                "two_point_load",
                "Load at each of two diagonally opposite points if they carry everything (four points at the "
                "corners of a rectangle with the centre of gravity at its centre).",
                "kN",
                "R_2",
            ),
            Output("equal_share", "Factored weight divided by the number of points.", "kN", intermediate=True),
            Output("factored_load", "Weight times the dynamic factor.", "kN", intermediate=True),
        ),
        formulas=(
            "Σ R_i = φ·W",
            "Σ R_i·x_i = φ·W·x_G",
            "Σ R_i·y_i = φ·W·y_G",
            "R_i = a + b·x_i + c·y_i",
        ),
        assumptions=(
            "The load is rigid and hangs level, and the point loads are vertical. Inclined slings add a "
            "horizontal component at each point: see G-9306.",
            "With four or more points the slings are taken as identical, which gives the plane distribution "
            "R_i = a + b·x_i + c·y_i; a, b and c follow from the three equilibrium equations.",
            "The two-point value is given only when the centre of gravity is at the centre of the rectangle.",
        ),
        limitations=(
            "The real shares in a lift from four or more points without equalising sheaves or a spreader "
            "depend on sling length tolerances and can differ greatly from the plane distribution.",
            "The height of the centre of gravity and the stability of the load against tilting are not considered.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-9306",),
        formula=_formula,
    )
)
