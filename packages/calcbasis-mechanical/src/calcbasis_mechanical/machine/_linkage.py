"""Shared inputs, sources and geometry of the linkage calculations (M-81xx)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._drive import positive

FOUR_BAR = Source(
    title="Geometry of the four-bar linkage",
    license_status="own_derivation",
    note="The end of the crank and the fixed pivot of the output arm form a triangle with the coupler and the output arm. The "
    "cosine rule gives all angles. Speeds and accelerations follow from the first and second derivative of the closed "
    "vector loop. Checked against numerical derivatives of the position.",
)
SLIDER_CRANK = Source(
    title="Kinematics and statics of the slider crank",
    license_status="own_derivation",
    note="Exact geometry of crank and rod, without the usual series. Forces follow from the balance of the slider and from "
    "equal power at slider and crank. Checked against numerical derivatives of the position.",
)
LEVERS = Source(
    title="Statics of levers, wedges and toggles with Coulomb friction",
    license_status="own_derivation",
    note="Force and moment balance of the moving part. Friction in a pin shifts the force sideways by the friction coefficient "
    "times the pin radius; friction on a flat face tilts it by the friction angle.",
)

ASSEMBLY = Param(
    "assembly",
    "Which of the two ways the linkage is put together: open (coupler and output arm on one side) or crossed.",
    kind="choice",
    choices=("open", "crossed"),
    default="open",
    default_reason="the usual way to assemble a four-bar linkage",
)
CRANK = positive("crank_length", "Length of the driven crank between its pins.", "mm", "a")
COUPLER = positive("coupler_length", "Length of the coupler between its pins.", "mm", "b")
ROCKER = positive("output_length", "Length of the output arm between its pins.", "mm", "c")
FRAME = positive("frame_length", "Distance between the two fixed pivots.", "mm", "d")
FOUR_BARS = (CRANK, COUPLER, ROCKER, FRAME)
CRANK_ANGLE = Param(
    "crank_angle",
    "Angle of the crank, measured from the line that runs from its pivot to the pivot of the output arm.",
    unit="deg",
    symbol="φ",
    hard_min=-360.0,
    hard_max=360.0,
)
POINT = (
    positive("point_distance", "Distance of a point of the coupler from the crank pin.", "mm", "p", required=False),
    Param(
        "point_angle",
        "Angle of that point from the line between the coupler pins, positive counter-clockwise.",
        unit="deg",
        symbol="δ",
        default=0.0,
        default_reason="the point lies on the line between the pins",
        hard_min=-180.0,
        hard_max=180.0,
    ),
)


def bars(v: dict) -> tuple[float, float, float, float]:
    return v["crank_length"], v["coupler_length"], v["output_length"], v["frame_length"]


def turns(first: float, coupler: float, last: float, frame: float) -> bool:
    """True where the bar `first`, held by the frame, can turn all the way round."""
    slack = 1e-12 * (coupler + last)
    return abs(frame - first) >= abs(coupler - last) - slack and frame + first <= coupler + last + slack


def closes(calc_id: str, sides: tuple[float, float, float, float]) -> None:
    longest = max(sides)
    if longest >= sum(sides) - longest:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the longest bar ({longest:g} mm) is longer than the other three together.",
            hint=f"The longest bar has to stay below {sum(sides) - longest:g} mm.",
        )


def crank_limits(a: float, b: float, c: float, d: float) -> tuple[float, float]:
    """Smallest and largest angle of a crank that cannot turn round, between 0 and 180°, in radians."""
    low = 0.0 if abs(d - a) >= abs(b - c) else _arccos((a**2 + d**2 - (b - c) ** 2) / (2.0 * a * d))
    high = math.pi if a + d <= b + c else _arccos((a**2 + d**2 - (b + c) ** 2) / (2.0 * a * d))
    return low, high


def _arccos(value: float) -> float:
    return math.acos(min(1.0, max(-1.0, value)))


def solve(calc_id: str, v: dict) -> tuple[float, float, float]:
    """Crank, coupler and output angle in radians, all from the line of the fixed pivots."""
    a, b, c, d = bars(v)
    closes(calc_id, (a, b, c, d))
    phi = math.radians(v["crank_angle"])
    x, y = a * math.cos(phi), a * math.sin(phi)
    reach = math.hypot(d - x, y)
    if reach > (b + c) * (1.0 + 1e-12) or reach < abs(b - c) * (1.0 - 1e-12) or reach == 0.0:
        low, high = crank_limits(a, b, c, d)
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the linkage cannot be assembled at a crank angle of {v['crank_angle']:g}°.",
            hint=f"This crank does not turn round. It reaches angles between {math.degrees(low):.4g}° and "
            f"{math.degrees(high):.4g}° on either side of the line between the pivots.",
        )
    base = math.atan2(-y, d - x)
    side = _arccos((b**2 + reach**2 - c**2) / (2.0 * b * reach))
    theta = base + side if v["assembly"] == "open" else base - side
    psi = math.atan2(y + b * math.sin(theta), x + b * math.cos(theta) - d)
    return phi, theta, psi


def wrap(angle: float) -> float:
    """Angle in degrees between -180 and 180."""
    value = math.degrees(math.remainder(angle, 2.0 * math.pi))
    return 0.0 if abs(value) < 1e-12 else value


def slider(r: float, rod: float, offset: float, phi: float) -> tuple[float, float, float, float]:
    """Position of the slider along its line, first and second derivative by the crank angle, and the rod angle."""
    beta = math.asin((r * math.sin(phi) - offset) / rod)
    first = r * math.cos(phi) / (rod * math.cos(beta))
    second = (first**2 * math.sin(beta) - r / rod * math.sin(phi)) / math.cos(beta)
    x = r * math.cos(phi) + rod * math.cos(beta)
    dx = -r * math.sin(phi) - rod * math.sin(beta) * first
    ddx = -r * math.cos(phi) - rod * (math.cos(beta) * first**2 + math.sin(beta) * second)
    return x, dx, ddx, beta


def dead_centres(calc_id: str, r: float, rod: float, offset: float) -> tuple[float, float]:
    """Outer and inner end of the slider travel."""
    if rod <= r + abs(offset):
        raise CalcError(
            "invalid_value",
            f"{calc_id}: with a rod of {rod:g} mm the crank cannot turn round.",
            hint=f"The rod has to be longer than crank plus offset, {r + abs(offset):g} mm.",
        )
    return math.sqrt((rod + r) ** 2 - offset**2), math.sqrt((rod - r) ** 2 - offset**2)


ROD = positive("rod_length", "Length of the connecting rod between its pins.", "mm", "l")
RADIUS = positive("crank_radius", "Crank radius.", "mm", "r")
OFFSET = Param(
    "offset",
    "Distance of the slider line from the crank centre, positive to the side that the crank reaches at 90°.",
    unit="mm",
    symbol="e",
    default=0.0,
    default_reason="the slider line runs through the crank centre",
)
SLIDER_ANGLE = Param(
    "crank_angle",
    "Angle of the crank from the direction in which the slider lies.",
    unit="deg",
    symbol="φ",
    hard_min=-360.0,
    hard_max=360.0,
)
