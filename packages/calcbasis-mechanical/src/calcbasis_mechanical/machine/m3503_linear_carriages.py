"""mechanical/M-3503 — loads of the carriages of a linear guide."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._bearing import EXPONENT, iso_281
from ._strength import need, optional

CALC_ID = "mechanical/M-3503"
RIGID_TABLE = Source(
    title="Equilibrium of a rigid table on several equal carriages",
    license_status="own_derivation",
    note="The table stays flat, so the vertical loads of the carriages lie on a plane over their positions; the sideways loads "
    "follow a straight line along the rail. Six balance equations give the plane, the line and the drive force.",
)


def _plane(places, force: float, about_x: float, about_y: float) -> list[float] | None:
    """Loads c_0 + c_1·x + c_2·y with Σ = force, Σ·y = about_x, Σ·x = about_y; None if the layout cannot carry them."""
    n = len(places)
    mx, my = sum(p[0] for p in places) / n, sum(p[1] for p in places) / n
    dx, dy = [p[0] - mx for p in places], [p[1] - my for p in places]
    sxx, syy = sum(a * a for a in dx), sum(b * b for b in dy)
    sxy = sum(a * b for a, b in zip(dx, dy, strict=True))
    px, py = about_y - force * mx, about_x - force * my
    size = max(sxx, syy)
    det = sxx * syy - sxy**2
    if det > 1e-12 * size**2:
        c1, c2 = (px * syy - py * sxy) / det, (py * sxx - px * sxy) / det
    else:
        # All carriages on one line (or at one place): moments only along that line.
        ux, uy = (1.0, 0.0) if size == 0.0 else (math.sqrt(sxx / (sxx + syy)), math.sqrt(syy / (sxx + syy)))
        uy = math.copysign(uy, sxy) if sxy else uy
        along, across = px * ux + py * uy, py * ux - px * uy
        limit = 1e-9 * (abs(force) * (abs(mx) + abs(my) + math.sqrt(size)) + abs(about_x) + abs(about_y) + 1e-12)
        if abs(across) > limit or (size == 0.0 and abs(along) > limit):
            return None
        c1, c2 = (0.0, 0.0) if size == 0.0 else (along / (sxx + syy) * ux, along / (sxx + syy) * uy)
    return [force / n + c1 * a + c2 * b for a, b in zip(dx, dy, strict=True)]


def _formula(v, ctx):
    places = [(row["rail_position"], row["cross_position"]) for row in v["carriages"]]
    fx = fy = fz = mx = my = mz = 0.0
    for row in v["loads"]:
        x, y, z = row["x"], row["y"], row["z"]
        a, b, c = row["force_x"], row["force_y"], row["force_z"]
        fx, fy, fz = fx + a, fy + b, fz + c
        mx += y * c - z * b
        my += z * a - x * c
        mz += x * b - y * a
    drive = -fx
    my += v["drive_height"] * drive
    mz -= v["drive_offset"] * drive
    # The guide answers with −V (vertical) and −H (sideways): ΣV = F_z, ΣV·y = M_x, ΣV·x = −M_y, ΣH = F_y, ΣH·x = M_z.
    vertical = _plane(places, fz, mx, -my)
    sideways = _plane([(x, 0.0) for x, _ in places], fy, 0.0, mz)
    if vertical is None or sideways is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the carriages cannot carry the {'tilting' if vertical is None else 'turning'} moment by forces alone.",
            hint="Add a second carriage or a second rail; a single carriage would need moment ratings, which are not covered.",
        )
    total = [abs(a) + abs(b) for a, b in zip(vertical, sideways, strict=True)]
    worst = max(range(len(places)), key=lambda k: total[k])
    out = {
        "largest_load": total[worst],
        "critical_carriage": float(worst + 1),
        "vertical_load": vertical[worst],
        "side_load": sideways[worst],
        "largest_vertical_load": max(vertical, key=abs),
        "largest_lift_off": max(0.0, max(vertical)),
        "largest_side_load": max(abs(h) for h in sideways),
        "drive_force": drive,
    }
    if v["static_load_rating"] is not None and total[worst] > 0.0:
        out["static_safety"] = v["static_load_rating"] / total[worst]
        if out["static_safety"] < 1.0:
            ctx.warn("static_rating_exceeded", "The load of a carriage is above its static load rating.")
    if v["dynamic_load_rating"] is not None:
        need(CALC_ID, v, "the life", "rating_distance")
        if total[worst] > 0.0:
            out["life_distance"] = (
                v["rating_distance"] * (v["dynamic_load_rating"] / total[worst]) ** EXPONENT[v["bearing_type"]]
            )
    if out["largest_lift_off"] > 1e-9 * max(total):
        ctx.warn("carriage_lifts", "At least one carriage is pulled off the rail; it must be able to carry tension.")
    return out


def _signed(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, default=0.0, default_reason="zero")


register(
    Calculation(
        id=CALC_ID,
        name="Loads of linear guide carriages",
        version="1.0.0",
        summary="Vertical and sideways load of each carriage of a table on one or more rails under weights, cutting forces, inertia and "
        "drive force, with static safety and life of the worst carriage.",
        keywords=(
            "linear guide load",
            "linear carriage",
            "linear bearing block load",
            "profile rail guide",
            "ball rail life",
            "直线导轨载荷",
            "滑块受力",
            "导轨寿命",
            "直线导轨选型",
        ),
        inputs=(
            Param(
                "carriages",
                "Positions of the carriages, one row each. x runs along the rail, y across, z upwards.",
                kind="table",
                min_rows=1,
                max_rows=24,
                fields=(
                    _signed("rail_position", "Position along the rail.", "mm", "x_i"),
                    _signed("cross_position", "Position across the rail.", "mm", "y_i"),
                ),
            ),
            Param(
                "loads",
                "Forces on the table, one row each: weight (minus in z), working forces, inertia forces.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    _signed("x", "Point of the force along the rail.", "mm", "x_j"),
                    _signed("y", "Point of the force across the rail.", "mm", "y_j"),
                    _signed("z", "Height of the force above the carriages.", "mm", "z_j"),
                    _signed("force_x", "Force along the rail.", "kN", "F_xj"),
                    _signed("force_y", "Force across the rail.", "kN", "F_yj"),
                    _signed("force_z", "Vertical force, plus is upwards.", "kN", "F_zj"),
                ),
            ),
            _signed("drive_offset", "Position of the drive across the rail.", "mm", "y_D"),
            _signed("drive_height", "Height of the drive above the carriages.", "mm", "z_D"),
            optional("static_load_rating", "Static load rating of a carriage.", "kN", "C_0"),
            optional("dynamic_load_rating", "Dynamic load rating of a carriage.", "kN", "C"),
            optional(
                "rating_distance", "Distance that belongs to the dynamic load rating, from the catalogue.", "km", "L_0"
            ),
            Param(
                "bearing_type",
                "Balls or rollers, for the life exponent.",
                kind="choice",
                choices=("ball", "roller"),
                default="ball",
                default_reason="most profile rail guides run on balls",
            ),
        ),
        outputs=(
            Output("largest_load", "Largest sum of vertical and sideways load of a carriage.", "kN", "P"),
            Output("critical_carriage", "Row of the carriage with this load.", "1", "i_P"),
            Output("vertical_load", "Vertical force of the table on this carriage, plus is upwards.", "kN", "V"),
            Output("side_load", "Sideways force of the table on this carriage.", "kN", "H"),
            Output("largest_vertical_load", "Largest vertical force on any carriage, with its sign.", "kN", "V_max"),
            Output("largest_lift_off", "Largest force that lifts a carriage off the rail.", "kN", "V_up"),
            Output("largest_side_load", "Largest sideways load.", "kN", "H_max"),
            Output("drive_force", "Force of the drive on the table along the rail.", "kN", "F_D"),
            Output("static_safety", "Static load rating over largest load.", "1", "S_0"),
            Output("life_distance", "Running distance of the worst carriage.", "km", "L"),
        ),
        formulas=(
            "F_D = −ΣF_xj",
            "M_x = Σ(y_j·F_zj − z_j·F_yj), M_y = Σ(z_j·F_xj − x_j·F_zj) + z_D·F_D",
            "M_z = Σ(x_j·F_yj − y_j·F_xj) − y_D·F_D",
            "V_i = c_0 + c_1·x_i + c_2·y_i",
            "ΣV_i = ΣF_zj, ΣV_i·y_i = M_x, ΣV_i·x_i = −M_y",
            "H_i = h_0 + h_1·x_i, ΣH_i = ΣF_yj, ΣH_i·x_i = M_z",
            "P = max(|V_i| + |H_i|), S_0 = C_0/P, L = L_0·(C/P)^p",
            "p = 3 (ball), 10/3 (roller)",
        ),
        assumptions=(
            "The table and the rails are rigid and all carriages have the same stiffness.",
            "The carriages carry forces but no moments; sideways load is shared by all rails.",
            "The carriage has the same rating in all directions; vertical and sideways load are added, on the safe side.",
        ),
        limitations=(
            "Preload, misaligned rails and shocks are not included; add a load factor.",
            "Friction of the guide is not part of the drive force.",
            "Load ratings refer to different distances in different catalogues. Give the right one.",
        ),
        sources=(RIGID_TABLE, iso_281("5.3.1", "Life exponents 3 and 10/3 of ball and roller bearings.")),
        related=("mechanical/M-3106", "mechanical/M-3007"),
        formula=_formula,
    )
)
