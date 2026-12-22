"""Motion laws and contact geometry of the cam calculations (M-80xx)."""

from __future__ import annotations

import math
from collections.abc import Callable

from calcbasis import CalcError, Param, Source

from ._drive import positive

LAWS = (
    "constant_velocity",
    "parabolic",
    "harmonic",
    "cycloidal",
    "polynomial_345",
    "polynomial_4567",
    "modified_trapezoid",
    "modified_sine",
)
STEPS = ("constant_velocity", "parabolic", "harmonic")

MOTION = Source(
    title="Motion laws of cam followers, written without dimensions",
    license_status="own_derivation",
    note="Each law gives the stroke f(x) with f(0) = 0 and f(1) = 1 for x = φ/β. The polynomials follow from the conditions at "
    "the ends: speed and acceleration zero (3-4-5), jerk zero as well (4-5-6-7). Modified trapezoid and modified sine are "
    "put together from sine pieces of 1/8 of the way with a constant part or a slower sine between them; the factor "
    "follows from f(1) = 1. All laws were checked by integrating their acceleration twice.",
)
CONTACT = Source(
    title="Contact of a disc cam with its follower (plane kinematics)",
    license_status="own_derivation",
    note="The cam is held and the follower moves around it. The path of the roller centre and its first two derivatives give "
    "the normal, the pressure angle and the radius of curvature; the cam lies one roller radius inside along the normal.",
)

State = tuple[float, float, float, float]
_TRAPEZOID = 8.0 * math.pi / (2.0 + math.pi)
_SINE = 4.0 * math.pi**2 / (4.0 + math.pi)
_W = 4.0 * math.pi


def _sine_start(factor: float) -> Callable[[float], State]:
    """Acceleration factor·sin(4πx), the first eighth of the two modified laws."""

    def piece(x: float) -> State:
        s, c = math.sin(_W * x), math.cos(_W * x)
        return factor / _W * (x - s / _W), factor / _W * (1.0 - c), factor * s, factor * _W * c

    return piece


def _flat(x: float) -> State:
    s, v, _, _ = _sine_start(_TRAPEZOID)(0.125)
    u = x - 0.125
    return s + v * u + _TRAPEZOID * u * u / 2.0, v + _TRAPEZOID * u, _TRAPEZOID, 0.0


def _falling(x: float) -> State:
    s, v, _, _ = _flat(0.375)
    u = x - 0.375
    a = _TRAPEZOID
    return (
        s + v * u + a / _W**2 * (1.0 - math.cos(_W * u)),
        v + a / _W * math.sin(_W * u),
        a * math.cos(_W * u),
        -a * _W * math.sin(_W * u),
    )


def _slow_sine(x: float) -> State:
    s, v, _, _ = _sine_start(_SINE)(0.125)
    u, w = x - 0.125, _W / 3.0
    return (
        s + v * u + _SINE / w**2 * (1.0 - math.cos(w * u)),
        v + _SINE / w * math.sin(w * u),
        _SINE * math.cos(w * u),
        -_SINE * w * math.sin(w * u),
    )


def _polynomial(**powers: float) -> Callable[[float], State]:
    terms = [(int(name[1:]), factor) for name, factor in powers.items()]

    def piece(x: float) -> State:
        return (
            sum(c * x**n for n, c in terms),
            sum(c * n * x ** (n - 1) for n, c in terms),
            sum(c * n * (n - 1) * x ** (n - 2) for n, c in terms),
            sum(c * n * (n - 1) * (n - 2) * x ** (n - 3) for n, c in terms),
        )

    return piece


def _harmonic(x: float) -> State:
    p = math.pi
    s, c = math.sin(p * x), math.cos(p * x)
    return (1.0 - c) / 2.0, p / 2.0 * s, p**2 / 2.0 * c, -(p**3) / 2.0 * s


def _cycloidal(x: float) -> State:
    w = 2.0 * math.pi
    s, c = math.sin(w * x), math.cos(w * x)
    return x - s / w, 1.0 - c, w * s, w**2 * c


# first half of every law; the second half is its mirror image
_HALVES: dict[str, tuple[tuple[float, float, Callable[[float], State]], ...]] = {
    "constant_velocity": ((0.0, 0.5, lambda x: (x, 1.0, 0.0, 0.0)),),
    "parabolic": ((0.0, 0.5, lambda x: (2.0 * x * x, 4.0 * x, 4.0, 0.0)),),
    "harmonic": ((0.0, 0.5, _harmonic),),
    "cycloidal": ((0.0, 0.5, _cycloidal),),
    "polynomial_345": ((0.0, 0.5, _polynomial(x3=10.0, x4=-15.0, x5=6.0)),),
    "polynomial_4567": ((0.0, 0.5, _polynomial(x4=35.0, x5=-84.0, x6=70.0, x7=-20.0)),),
    "modified_trapezoid": ((0.0, 0.125, _sine_start(_TRAPEZOID)), (0.125, 0.375, _flat), (0.375, 0.5, _falling)),
    "modified_sine": ((0.0, 0.125, _sine_start(_SINE)), (0.125, 0.5, _slow_sine)),
}


def _mirror(piece: Callable[[float], State]) -> Callable[[float], State]:
    def back(x: float) -> State:
        s, v, a, j = piece(1.0 - x)
        return 1.0 - s, v, -a, j

    return back


def pieces(law: str) -> list[tuple[float, float, Callable[[float], State]]]:
    half = list(_HALVES[law])
    return half + [(1.0 - end, 1.0 - start, _mirror(piece)) for start, end, piece in reversed(half)]


class Stroke:
    """One rise or return: lift and its derivatives by the cam angle in radians."""

    def __init__(self, law: str, lift: float, angle: float, falling: bool = False):
        self.lift, self.angle, self.falling = lift, angle, falling
        self.pieces = pieces(law)

    def scale(self, state: State) -> State:
        s, v, a, j = state
        h, b = self.lift, self.angle
        if self.falling:
            return h * (1.0 - s), -h * v / b, -h * a / b**2, -h * j / b**3
        return h * s, h * v / b, h * a / b**2, h * j / b**3

    def at(self, x: float) -> State:
        for start, end, piece in self.pieces:
            if x <= end:
                return self.scale(piece(max(x, start)))
        return self.scale(self.pieces[-1][2](1.0))

    def highest(self, value: Callable[[State, float], float]) -> tuple[float, float]:
        """Largest value over the stroke and the position x at which it occurs."""
        best, place = -math.inf, 0.0
        for start, end, piece in self.pieces:

            def here(x: float, piece=piece) -> float:
                return value(self.scale(piece(x)), x)

            count = max(8, round(400 * (end - start)))
            grid = [start + (end - start) * k / count for k in range(count + 1)]
            values = [here(x) for x in grid]
            k = max(range(count + 1), key=values.__getitem__)
            top, x = _refine(here, grid[max(k - 1, 0)], grid[min(k + 1, count)])
            if values[k] >= top:
                top, x = values[k], grid[k]
            if top > best + 1e-12 * abs(best if math.isfinite(best) else 0.0):
                best, place = top, x
        return best, place


def _refine(value: Callable[[float], float], low: float, high: float) -> tuple[float, float]:
    ratio = (math.sqrt(5.0) - 1.0) / 2.0
    a, b = high - ratio * (high - low), low + ratio * (high - low)
    fa, fb = value(a), value(b)
    for _ in range(60):
        if fa >= fb:
            high, b, fb = b, a, fa
            a = high - ratio * (high - low)
            fa = value(a)
        else:
            low, a, fa = a, b, fb
            b = low + ratio * (high - low)
            fb = value(b)
    x = (low + high) / 2.0
    return value(x), x


def stroke_of(v: dict, lift: str = "lift") -> Stroke:
    return Stroke(v["motion_law"], v[lift], math.radians(v["cam_angle"]), v["direction"] == "return")


def position_of(calc_id: str, v: dict) -> float:
    """Position x between 0 and 1 for the given cam angle, counted from the start of the stroke."""
    if v["position"] > v["cam_angle"] * (1.0 + 1e-12):
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the position of {v['position']:g}° lies behind the end of the stroke at {v['cam_angle']:g}°.",
            hint="position counts from the start of this rise or return, from 0 to cam_angle.",
        )
    return min(v["position"] / v["cam_angle"], 1.0)


def crossing(p: tuple[float, float], q: tuple[float, float]) -> float:
    return p[0] * q[1] - p[1] * q[0]


def path_radius(path: tuple[float, float], bend: tuple[float, float], turn: float) -> float:
    """Radius of curvature of the path around the cam; positive where the cam is convex, infinite where it is straight."""
    cross = -turn * crossing(path, bend)
    size = math.hypot(*path) ** 3
    return math.inf if abs(cross) < 1e-12 * size else size / cross


def translating(e: float, y: float, s1: float, s2: float) -> tuple[tuple[float, float], tuple[float, float]]:
    """First and second derivative of the roller centre around the held cam, in the frame of a translating follower."""
    return (y, s1 - e), (2.0 * s1 - e, s2 - y)


LAW = Param(
    "motion_law",
    "Law of motion. The first three have a step in speed or acceleration, the others run smoothly.",
    kind="choice",
    choices=LAWS,
    default="cycloidal",
    default_reason="no step in the acceleration",
)
LIFT = positive("lift", "Lift of the follower in this stroke.", "mm", "h")
ANGLE = positive("cam_angle", "Angle of the cam for this stroke.", "deg", "β", hard_max=360.0)
DIRECTION = Param(
    "direction",
    "rise: away from the cam centre. return: back towards it.",
    kind="choice",
    choices=("rise", "return"),
    default="rise",
    default_reason="usual case",
)
POSITION = Param(
    "position",
    "Cam angle from the start of the stroke at which the values are wanted.",
    unit="deg",
    symbol="φ",
    hard_min=0.0,
    hard_max=360.0,
)
SPEED = positive("speed", "Speed of the cam.", "rpm", "n")
OFFSET = Param(
    "offset",
    "Distance of the line of motion from the cam centre. Positive on the side that lowers the pressure angle in the rise.",
    unit="mm",
    symbol="e",
    default=0.0,
    default_reason="follower points at the cam centre",
)
FORCES = (
    positive("moving_mass", "Mass that moves with the follower, reduced to its line of motion.", "kg", "m"),
    Param(
        "spring_mass",
        "Mass of the return spring; a third of it counts.",
        unit="kg",
        symbol="m_s",
        default=0.0,
        default_reason="not counted",
        hard_min=0.0,
    ),
    Param(
        "preload",
        "Force of the spring at the lowest position.",
        unit="N",
        symbol="F_0",
        default=0.0,
        default_reason="no spring",
        hard_min=0.0,
    ),
    Param(
        "spring_rate",
        "Rate of the return spring.",
        unit="N/mm",
        symbol="c",
        default=0.0,
        default_reason="constant force",
        hard_min=0.0,
    ),
    Param(
        "load",
        "Constant force that presses the follower on the cam, such as its weight or a work load. Negative if it pulls it off.",
        unit="N",
        symbol="F_x",
        default=0.0,
        default_reason="no other load",
    ),
)
BALANCE = Source(
    title="Forces on a cam follower along its line of motion",
    license_status="own_derivation",
    note="Spring, load and inertia of the follower in balance with the force of the cam. The torque follows from equal power: "
    "T·ω = F·v, so T = F·ds/dφ whatever the shape of the follower.",
)


def closing_force(v: dict) -> Callable[[float], float]:
    """Force without inertia that presses the follower on the cam at a given lift."""
    return lambda lift: v["preload"] + v["load"] + v["spring_rate"] * lift


def mass_of(v: dict) -> float:
    return v["moving_mass"] + v["spring_mass"] / 3.0
