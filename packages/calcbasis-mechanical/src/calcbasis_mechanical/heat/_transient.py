"""Series solutions of transient conduction in plates, cylinders and spheres, and the semi-infinite body.

The series is that of table 5.1 of A Heat Transfer Textbook. Its roots depend on the Biot number only; they are
found by bisection between bounds that hold one root each.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

from ._common import _ahtt, coefficient, own, positive, scope_error, temperature

LEAST_FOURIER = 1e-4
LEAST_BIOT = 1e-4
SHAPES = ("plate", "cylinder", "sphere")
PARTS = {"plate": 1.0, "cylinder": 2.0, "sphere": 3.0}  # characteristic length x surface / volume

AHTT_SERIES = _ahtt(
    "Sections 5.3 to 5.5, equations 5.34 to 5.43, tables 5.1 and 5.2, example 5.2",
    "Read for the series, its roots and its mean; the one-term coefficients of table 5.2 are used as verification.",
)
AHTT_PRODUCT = _ahtt(
    "Section 5.8, equations 5.70 to 5.72, examples 5.12 and 5.13",
    "Read for the product of one-dimensional solutions, its mean and the heat given off; the numbers of the examples "
    "are used as verification cases.",
)
AHTT_SEMI = _ahtt(
    "Section 5.6, equations 5.50 to 5.62, examples 5.4 to 5.7",
    "Read for the semi-infinite body with a step of temperature, with convection, with a heat flux and with a "
    "periodic temperature; the numbers of the examples are used as verification cases.",
)
LUMPED = own(
    "Balance of energy of a body of even temperature",
    "Derived from the balance of energy of a body whose inside has one temperature; no empirical constant is used.",
)

SOLID = (
    positive("conductivity", "Thermal conductivity of the body.", "W/(m*K)", "k"),
    positive("density", "Density of the body.", "kg/m**3", "ρ"),
    positive("specific_heat", "Specific heat of the body.", "J/(kg*K)", "c"),
)
STATES = (
    temperature("initial_temperature", "Even temperature of the body at the start.", "t_i"),
    temperature(
        "fluid_temperature",
        "Temperature of the surroundings when a coefficient is given, else that at which the surface is held.",
        "t_f",
    ),
    coefficient(
        "coefficient",
        "Surface coefficient. Without it the surface takes the outer temperature at once.",
        "h",
        required=False,
    ),
)
TIME = positive("time", "Time since the start.", "s", "τ")
COOLED = Param(
    "cooled_sides",
    "Both faces heated or cooled alike, or one with the other insulated.",
    kind="choice",
    choices=("both", "one"),
    required=False,
    default="both",
    default_reason="a plate that hangs or stands free",
)


def diffusivity(v) -> float:
    """Thermal diffusivity in m²/s."""
    return v["conductivity"] / (v["density"] * v["specific_heat"])


def bessel(order: int, x: float) -> float:
    """Bessel function of the first kind of order 0 or 1, from its integral or, for large x, Hankel's expansion."""
    if x > 50.0:
        p, q, term, k = 1.0, 0.0, 1.0, 0
        while abs(term) > 1e-17 and k < 30:
            k += 1
            term *= (4.0 * order**2 - (2 * k - 1) ** 2) / (k * 8.0 * x)
            sign = -1.0 if k % 4 in (2, 3) else 1.0
            if k % 2:
                q += sign * term
            else:
                p += sign * term
        angle = x - (order / 2.0 + 0.25) * math.pi
        return math.sqrt(2.0 / (math.pi * x)) * (p * math.cos(angle) - q * math.sin(angle))
    n = int(x / 2.0) + 20
    total = (1.0 + math.cos(order * math.pi)) / 2.0
    for i in range(1, n):
        angle = math.pi * i / n
        total += math.cos(order * angle - x * math.sin(angle))
    return total / n


def _root(function, low: float, high: float) -> float:
    """Root between two bounds of opposite sign, by the Illinois method."""
    f_low, f_high = function(low), function(high)
    middle = low
    for _ in range(200):
        middle = (low * f_high - high * f_low) / (f_high - f_low)
        value = function(middle)
        if value == 0.0 or abs(high - low) <= 1e-15 * high:
            break
        if (value > 0.0) == (f_high > 0.0):
            step = abs(high - middle)
            high, f_high, f_low = middle, value, f_low / 2.0
        else:
            step = abs(middle - low)
            low, f_low, f_high = middle, value, f_high / 2.0
        if step <= 1e-15 * high:
            break
    return middle


def _term(shape: str, biot: float, n: int) -> tuple[float, float, float]:
    """n-th root with the factors of the local and of the mean temperature."""
    pi = math.pi
    if shape == "plate":
        root = (n - 0.5) * pi
        if math.isfinite(biot):
            root = _root(lambda z: z * math.sin(z) - biot * math.cos(z), (n - 1.0) * pi, root)
        local = 2.0 * math.sin(root) / (root + math.sin(root) * math.cos(root))
        return root, local, local * math.sin(root) / root
    if shape == "sphere":
        root = n * pi
        if math.isfinite(biot):
            low = (n - 1.0) * pi if n > 1 else 1e-3
            root = _root(lambda z: z * math.cos(z) - (1.0 - biot) * math.sin(z), low, root)
        local = 2.0 * (math.sin(root) - root * math.cos(root)) / (root - math.sin(root) * math.cos(root))
        return root, local, local * 3.0 * (math.sin(root) - root * math.cos(root)) / root**3
    low, high = (n - 0.75) * pi - 0.12 if n > 1 else 0.0, (n - 0.25) * pi + 0.06
    if math.isfinite(biot):
        root = _root(lambda z: z * bessel(1, z) - biot * bessel(0, z), low, high)
    else:
        root = _root(lambda z: bessel(0, z), low, high)
    j0, j1 = bessel(0, root), bessel(1, root)
    local = 2.0 * j1 / (root * (j0**2 + j1**2))
    return root, local, local * 2.0 * j1 / root


def series(calc_id: str, shape: str, biot: float, fourier: float) -> list[tuple[float, float, float]]:
    """Roots and factors that count from this Fourier number on. An infinite Biot number holds the surface."""
    if fourier < LEAST_FOURIER:
        raise scope_error(
            calc_id,
            f"the Fourier number {fourier:.3g} is below {LEAST_FOURIER:g}: only a thin skin has changed.",
            "Use mechanical/H-2101 for a thick body and a short time.",
        )
    if biot < LEAST_BIOT:
        raise scope_error(
            calc_id,
            f"the Biot number {biot:.3g} is below {LEAST_BIOT:g}: the body has one temperature inside.",
            "Use mechanical/V-9018 or mechanical/H-2001.",
        )
    if math.isfinite(biot) and biot > 1e6:
        biot = math.inf
    terms = []
    while not terms or terms[-1][0] ** 2 * fourier < 40.0:
        terms.append(_term(shape, biot, len(terms) + 1))
    return terms


def shape_function(shape: str, z: float) -> float:
    if shape == "plate":
        return math.cos(z)
    if shape == "cylinder":
        return bessel(0, z)
    return math.sin(z) / z if z > 1e-8 else 1.0


def local_ratio(shape: str, terms, fourier: float, place: float) -> float:
    """(t − t_f)/(t_i − t_f) at a place from 0 (middle) to 1 (surface)."""
    total = 0.0
    for root, local, _ in terms:
        power = root**2 * fourier
        if power > 700.0:
            break
        total += local * math.exp(-power) * shape_function(shape, root * place)
    return min(max(total, 0.0), 1.0)


def mean_ratio(terms, fourier: float) -> float:
    return min(sum(mean * math.exp(-min(root**2 * fourier, 700.0)) for root, _, mean in terms), 1.0)


def flux_ratio(shape: str, terms, fourier: float) -> float:
    """Heat flux through the surface over k·(t_i − t_f)/L, from the fall of the mean temperature."""
    return sum(m * z**2 * math.exp(-min(z**2 * fourier, 700.0)) for z, _, m in terms) / PARTS[shape]


def erfcx(x: float) -> float:
    """exp(x²)·erfc(x) for x ≥ 0."""
    if x < 5.0:
        return math.exp(x * x) * math.erfc(x)
    fraction = 0.0
    for k in range(60, 0, -1):
        fraction = k / 2.0 / (x + fraction)
    return 1.0 / (math.sqrt(math.pi) * (x + fraction))


def need_difference(calc_id: str, first: float, second: float) -> None:
    if first == second:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: both temperatures are equal, so nothing changes. No result is returned.",
            hint="Check the temperatures.",
        )
