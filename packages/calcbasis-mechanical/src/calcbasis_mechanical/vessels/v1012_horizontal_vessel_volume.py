"""mechanical/V-1012 — liquid volume in a partly filled horizontal vessel, and the level for a volume."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v1011_head_geometry import CROWN_RADIUS, HEAD_DEPTH, INSIDE_DIAMETER, KNUCKLE_RADIUS, Head, make_head

CALC_ID = "mechanical/V-1012"

HEADS = ("flat", "hemispherical", "ellipsoidal", "torispherical")

GEOMETRY = Source(
    title="Geometry of a partly filled horizontal cylinder with dished heads (circular segment; segment of a "
    "spheroid; numerical integration for torispherical heads)",
    license_status="public_domain",
    note="Cylinder: segment area of a circle times the length. The two ellipsoidal or hemispherical heads "
    "together form a spheroid, whose partial volume is that of a sphere scaled by the ratio of head depth to "
    "radius. Torispherical heads are integrated numerically along the axis, each cross-section being a "
    "circle filled to a segment. On 2026-12-16 the results were compared with the open-source fluids library "
    "(C. Bell, MIT licence), functions V_horiz_ellipsoidal and V_horiz_torispherical; they agree to six "
    "digits or better.",
    url="https://github.com/CalebBell/fluids",
)

TANGENT_LENGTH = Param(
    "tangent_length",
    "Length of the cylindrical shell between the tangent lines of the two heads, including straight flanges.",
    unit="mm",
    symbol="L_t",
    hard_min=0.0,
)
LIQUID_LEVEL = Param(
    "liquid_level",
    "Liquid height above the lowest point inside the vessel. Give this or liquid_volume, not both.",
    unit="mm",
    symbol="h_l",
    required=False,
    hard_min=0.0,
)
LIQUID_VOLUME = Param(
    "liquid_volume",
    "Liquid volume in the vessel, to find the level. Give this or liquid_level, not both.",
    unit="m**3",
    symbol="V_l",
    required=False,
    hard_min=0.0,
)
OUTPUTS = (
    Output("liquid_volume_result", "Liquid volume in the vessel.", "m**3", "V"),
    Output("liquid_level_result", "Liquid height above the lowest point inside the vessel.", "mm", "h"),
    Output("total_volume", "Volume of the full vessel.", "m**3", "V_t"),
    Output("fill_fraction", "Liquid volume as a fraction of the full volume.", "1", "f"),
)


def segment_area(radius: float, depth: float) -> float:
    """Area of a circle of the given radius filled to the given depth from its lowest point."""
    if depth <= 0.0 or radius <= 0.0:
        return 0.0
    if depth >= 2.0 * radius:
        return math.pi * radius * radius
    return radius * radius * math.acos((radius - depth) / radius) - (radius - depth) * math.sqrt(
        depth * (2.0 * radius - depth)
    )


def _simpson(f, a: float, b: float, n: int = 2000) -> float:
    if b <= a:
        return 0.0
    step = (b - a) / n
    total = f(a) + f(b)
    for i in range(1, n):
        total += f(a + i * step) * (4.0 if i % 2 else 2.0)
    return total * step / 3.0


def heads_volume(head: Head, level: float) -> float:
    """Liquid volume in the two heads of a horizontal vessel filled to the given level."""
    r0 = head.r0
    if head.shape == "flat":
        return 0.0
    if head.shape in ("hemispherical", "ellipsoidal"):
        return math.pi * head.depth * level * level * (3.0 * r0 - level) / (3.0 * r0)
    # Torispherical: integrate the filled segment of each circular cross-section, in the angle of each arc.
    k, crown = head.knuckle, head.crown
    c = r0 - k

    def filled(rho: float) -> float:
        return segment_area(rho, level - (r0 - rho))

    phi0 = math.asin(head.knuckle_height / k)
    knuckle = _simpson(lambda phi: filled(c + k * math.cos(phi)) * k * math.cos(phi), 0.0, phi0)
    theta = math.pi / 2.0 - phi0
    cap = _simpson(lambda psi: filled(crown * math.sin(psi)) * crown * math.sin(psi), 0.0, theta)
    return 2.0 * (knuckle + cap)


def solve_level(volume_at, target: float, top: float) -> float:
    """Level at which the monotonic function volume_at reaches target, by bisection."""
    low, high = 0.0, top
    for _ in range(200):
        mid = 0.5 * (low + high)
        if volume_at(mid) < target:
            low = mid
        else:
            high = mid
        if high - low <= 1e-12 * top:
            break
    return 0.5 * (low + high)


def level_or_volume(v, calc_id: str) -> tuple[float | None, float | None]:
    level, volume = v["liquid_level"], v["liquid_volume"]
    if (level is None) == (volume is None):
        raise CalcError(
            "missing_input" if level is None else "invalid_value",
            f"{calc_id}: give exactly one of liquid_level and liquid_volume.",
            hint="Give the level to get the volume, or the volume to get the level.",
        )
    return level, None if volume is None else volume * 1e9


def finish(volume_at, level, volume, top: float, calc_id: str) -> dict:
    total = volume_at(top)
    if level is not None:
        if level > top * (1 + 1e-12):
            raise CalcError(
                "invalid_value",
                f"{calc_id}: the liquid level of {level:g} mm is above the top of the vessel at {top:g} mm.",
                hint="The level is measured from the lowest point inside the vessel.",
            )
        level = min(level, top)
        volume = volume_at(level)
    else:
        if volume > total * (1 + 1e-12):
            raise CalcError(
                "invalid_value",
                f"{calc_id}: the liquid volume is larger than the vessel volume of {total * 1e-9:.6g} m³.",
                hint="Check the units of the volume.",
            )
        volume = min(volume, total)
        level = solve_level(volume_at, volume, top)
    return {
        "liquid_volume_result": volume * 1e-9,
        "liquid_level_result": level,
        "total_volume": total * 1e-9,
        "fill_fraction": volume / total,
    }


def _formula(v, ctx):
    head = make_head(v["head_shape"], v, CALC_ID)
    r0, length = head.r0, v["tangent_length"]
    if length == 0.0 and head.shape == "flat":
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a vessel with flat heads needs a tangent length above zero.",
            hint="Give the length of the cylindrical shell.",
        )
    level, volume = level_or_volume(v, CALC_ID)

    def volume_at(h: float) -> float:
        return length * segment_area(r0, h) + heads_volume(head, h)

    return finish(volume_at, level, volume, 2.0 * r0, CALC_ID)


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal vessel partial volume and level",
        version="1.0.0",
        summary=(
            "Liquid volume in a horizontal cylindrical vessel filled to a given level, or the level for a "
            "given volume, with flat, hemispherical, ellipsoidal or torispherical heads; also the full volume "
            "and the fill fraction."
        ),
        keywords=(
            "horizontal tank volume",
            "partial volume",
            "tank strapping",
            "liquid level to volume",
            "horizontal vessel capacity",
            "dished head partial volume",
            "卧式容器充装体积",
            "卧罐液位体积",
            "卧式储罐容积",
            "液位换算",
        ),
        inputs=(
            INSIDE_DIAMETER,
            TANGENT_LENGTH,
            Param("head_shape", "Shape of the two heads (both the same).", kind="choice", choices=HEADS),
            HEAD_DEPTH,
            CROWN_RADIUS,
            KNUCKLE_RADIUS,
            LIQUID_LEVEL,
            LIQUID_VOLUME,
        ),
        outputs=OUTPUTS,
        formulas=(
            "V_cyl = L_t·[R²·arccos((R − h)/R) − (R − h)·√(2·R·h − h²)], R = D/2",
            "V_heads = π·a·h²·(3·R − h)/(3·R)   (two ellipsoidal heads of depth a; hemispherical with a = R)",
            "V_heads = 2·∫ A_seg(ρ(x), h − R + ρ(x)) dx   (torispherical, by numerical integration)",
            "V = V_cyl + V_heads, f = V/V_t",
        ),
        assumptions=(
            "The vessel axis is level and both heads are the same.",
            "Inside dimensions; the liquid level is measured from the lowest point inside the shell.",
        ),
        limitations=(
            "No slope, no internals, nozzles or boots.",
            "Conical heads are not offered for a horizontal vessel.",
            "Torispherical heads are integrated numerically, accurate to about six digits.",
        ),
        sources=(GEOMETRY,),
        related=("mechanical/V-1013", "mechanical/V-1011", "mechanical/P-331"),
        formula=_formula,
    )
)
