"""Shared inputs, sources and relations of furnace walls."""

from __future__ import annotations

import math

from calcbasis import Param

from ..piping.p801_bare_pipe_heat_loss import surface_coefficients
from ._common import _ahtt, own, positive, scope_error, temperature
from ._convection import GRAVITY, air, vertical_plate, vertical_plate_any
from ._radiation import SIGMA, ZERO, emissivity

WALL = own(
    "Furnace wall with conductivities that depend on the temperature",
    "Derived from Fourier's law with the integral of the conductivity, and from the balance of conduction with "
    "convection and radiation at the outer surface.",
)
AHTT_WALL = _ahtt(
    "Section 8.4, equations 8.13a, 8.13b and 8.29",
    "Read for natural convection on a vertical wall and on a horizontal cylinder in still air.",
)
MAX_LAYERS = 6
LAYERS = Param(
    "layers",
    "Layers from the hot face to the shell.",
    kind="table",
    fields=(
        positive("thickness", "Thickness of the layer.", "mm", "d_i"),
        positive("conductivity", "Conductivity of the layer at 0 °C, or its constant value.", "W/(m*K)", "k_i"),
        Param(
            "conductivity_slope",
            "Growth of the conductivity per kelvin; negative for dense bricks of alumina or magnesia.",
            unit="W/(m*K**2)",
            symbol="b_i",
            default=0.0,
            default_reason="constant conductivity",
        ),
        Param(
            "service_limit",
            "Highest temperature the material may see.",
            unit="degC",
            symbol="t_li",
            default=3000.0,
            default_reason="no limit to check",
        ),
    ),
    max_rows=MAX_LAYERS,
)
HOT = temperature("hot_face", "Temperature of the hot face of the lining.", "t_h")
OUTSIDE = (
    temperature("ambient_temperature", "Temperature of the air and the surroundings outside.", "t_a"),
    emissivity("emissivity", "Emissivity of the outer surface.", "ε"),
    positive(
        "convection_coefficient",
        "Coefficient of convection outside. Without it still air is assumed.",
        "W/(m**2*K)",
        "h_c",
        required=False,
    ),
)
HEIGHT = positive(
    "height",
    "Height of the wall for natural convection.",
    "m",
    "H",
    default=2.0,
    default_reason="the coefficient hardly depends on it above 1 m",
)


class Outside:
    """Heat that the outer surface gives off by convection and radiation."""

    def __init__(self, calc_id: str, v, height: float | None = None, diameter: float | None = None, ambient=None):
        self.calc_id, self.height, self.diameter = calc_id, height, diameter
        self.ambient = v["ambient_temperature"] if ambient is None else ambient
        self.emissivity, self.fixed = v["emissivity"], v["convection_coefficient"]
        if not -60.0 <= self.ambient <= 200.0:
            raise scope_error(calc_id, "the outer air lies outside -60 to 200 °C.", "Check ambient_temperature.")

    def convection(self, surface: float) -> float:
        if self.fixed is not None:
            return self.fixed
        rise = max(surface - self.ambient, 1e-9)
        if self.diameter is not None:
            return surface_coefficients(self.diameter, self.ambient + rise, self.ambient, 1.0, 0.0, 101.325)["h_conv"]
        mean = (surface + self.ambient) / 2.0 + ZERO
        gas = air(mean, 101325.0)
        ra = GRAVITY / mean * rise * self.height**3 * gas["prandtl"] / gas["kinematic"] ** 2
        nusselt = vertical_plate if ra <= 1e9 else vertical_plate_any
        return nusselt(ra, gas["prandtl"]) * gas["conductivity"] / self.height

    def flux(self, surface: float) -> float:
        """W/m² at this surface temperature in °C."""
        hot, cold = surface + ZERO, self.ambient + ZERO
        return self.convection(surface) * (surface - self.ambient) + self.emissivity * SIGMA * (hot**4 - cold**4)

    def surface(self, flux: float, highest: float) -> float:
        """Surface temperature that gives off this flux."""
        low, high = self.ambient, highest
        for _ in range(100):
            middle = (low + high) / 2.0
            low, high = (middle, high) if self.flux(middle) < flux else (low, middle)
        return (low + high) / 2.0


def integral(k: float, b: float, hot: float, cold: float) -> float:
    """Integral of k + b·t from cold to hot, in W/m."""
    return (hot - cold) * (k + b * (hot + cold) / 2.0)


def check_layers(calc_id: str, rows, hot: float, cold: float) -> None:
    """The conductivity of each layer must stay positive over the range of temperatures."""
    for i, row in enumerate(rows, 1):
        if min(row["conductivity"] + row["conductivity_slope"] * t for t in (hot, cold)) <= 0.0:
            raise scope_error(
                calc_id,
                f"the conductivity of layer {i} is not positive between {cold:.4g} and {hot:.4g} °C.",
                "Check conductivity (at 0 °C) and conductivity_slope.",
            )


def behind(row, hot: float, drop: float) -> float | None:
    """Temperature behind a layer that takes up this much of the conductivity integral, or None when it cannot."""
    k, b = row["conductivity"], row["conductivity_slope"]
    start = k + b * hot
    root = start * start - 2.0 * b * drop
    if root <= 0.0:
        return None
    return hot - 2.0 * drop / (start + math.sqrt(root))


def march(rows, hot: float, loads: list[float]) -> list[float] | None:
    """Temperatures behind each layer; loads are flux times thickness, or that of a cylinder with its logarithm."""
    out, t = [], hot
    for row, load in zip(rows, loads, strict=True):
        t = behind(row, t, load)
        if t is None:
            return None
        out.append(t)
    return out


def solve_wall(calc_id: str, rows, hot: float, shares: list[float], outside: Outside, wider: float = 1.0):
    """Flux at the hot face and the temperatures behind each layer.

    The load of layer i is flux·shares[i]; the outer surface is ``wider`` times the area of the hot face.
    """
    if hot <= outside.ambient:
        raise scope_error(calc_id, "the hot face is not hotter than the air outside.", "Check the temperatures.")
    check_layers(calc_id, rows, hot, outside.ambient)
    low, high = 0.0, outside.flux(hot) * wider
    for _ in range(200):
        flux = (low + high) / 2.0
        found = march(rows, hot, [flux * s for s in shares])
        if found is None or found[-1] <= outside.ambient or outside.flux(found[-1]) * wider < flux:
            high = flux
        else:
            low = flux
        if high - low <= 1e-14 * high:
            break
    return low, march(rows, hot, [low * s for s in shares])


def warn_limits(ctx, rows, faces: list[float]) -> None:
    """Warn where the hot side of a layer passes its service limit."""
    for i, (row, t) in enumerate(zip(rows, faces, strict=True), 1):
        if t > row["service_limit"]:
            ctx.warn("too_hot", f"Layer {i} reaches {t:.0f} °C, above its limit of {row['service_limit']:.0f} °C.")
