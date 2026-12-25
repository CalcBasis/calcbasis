"""Transient heating of a tube wall from one side with the other insulated, used by H-2010."""

from __future__ import annotations

import math
from typing import NamedTuple

from ._transient import _root

EULER = 0.5772156649015329


def bessel_pairs(x: float) -> tuple[float, float, float, float]:
    """J0, J1, Y0 and Y1 of a positive x: Hankel's expansion from 25 on, else backward recurrence and Neumann's series."""
    if x > 25.0:
        out = []
        for order in (0, 1):
            p, q, term, k = 1.0, 0.0, 1.0, 0
            while abs(term) > 1e-17 and k < 40:
                k += 1
                term *= (4.0 * order**2 - (2 * k - 1) ** 2) / (k * 8.0 * x)
                sign = -1.0 if k % 4 in (2, 3) else 1.0
                if k % 2:
                    q += sign * term
                else:
                    p += sign * term
            angle = x - (order / 2.0 + 0.25) * math.pi
            size = math.sqrt(2.0 / (math.pi * x))
            out.append(
                (size * (p * math.cos(angle) - q * math.sin(angle)), size * (p * math.sin(angle) + q * math.cos(angle)))
            )
        return out[0][0], out[1][0], out[0][1], out[1][1]
    top = 2 * (int(x / 2.0) + 20)
    j = [0.0] * (top + 2)
    j[top] = 1e-250
    for n in range(top, 0, -1):
        j[n - 1] = 2.0 * n / x * j[n] - j[n + 1]
        if abs(j[n - 1]) > 1e200:
            for i in range(n - 1, top + 1):
                j[i] *= 1e-200
    whole = j[0] + 2.0 * sum(j[2::2])
    j = [value / whole for value in j]
    log = math.log(x / 2.0) + EULER
    y0 = 2.0 / math.pi * log * j[0] - 4.0 / math.pi * sum((-1) ** k * j[2 * k] / k for k in range(1, top // 2))
    y1 = -2.0 / (math.pi * x) * j[0] + 2.0 / math.pi * (log - 1.0) * j[1]
    y1 -= 2.0 / math.pi * sum((-1) ** k * (2 * k + 1) * j[2 * k + 1] / (k * (k + 1)) for k in range(1, top // 2))
    return j[0], j[1], y0, y1


class Mode(NamedTuple):
    root: float
    factor: float
    mean: float
    insulated: tuple[float, float]


def _shape(root: float, r: float, insulated: tuple[float, float]) -> tuple[float, float]:
    """The mode at radius r and its slope over the root; its slope is zero at the insulated face."""
    j0, j1, y0, y1 = bessel_pairs(root * r)
    return j0 * insulated[1] - y0 * insulated[0], y1 * insulated[0] - j1 * insulated[1]


def tube_modes(heated: float, insulated: float, biot: float, fourier: float) -> list[Mode]:
    """Modes that count from this Fourier number on; radii in wall thicknesses, Biot number with the thickness."""
    inward = 1.0 if heated < insulated else -1.0

    def balance(z):
        _, j1, _, y1 = bessel_pairs(z * insulated)
        value, slope = _shape(z, heated, (j1, y1))
        return (inward * z * slope - biot * value) / math.hypot(j1, y1)

    modes, low, f_low = [], 1e-4, balance(1e-4)
    while not modes or modes[-1].root ** 2 * fourier < 40.0:
        high = low + 0.4
        f_high = balance(high)
        if (f_low > 0.0) != (f_high > 0.0):
            z = _root(balance, low, high)
            _, j1, _, y1 = bessel_pairs(z * insulated)
            value, slope = _shape(z, heated, (j1, y1))
            end, _ = _shape(z, insulated, (j1, y1))
            first = inward * heated * slope / z
            second = inward * (insulated**2 * end**2 - heated**2 * (value**2 + slope**2)) / 2.0
            factor = first / second
            modes.append(Mode(z, factor, factor * first / (inward * (insulated**2 - heated**2) / 2.0), (j1, y1)))
        low, f_low = high, f_high
    return modes


def tube_ratio(modes: list[Mode], fourier: float, r: float) -> float:
    """(t − t_g)/(t_0 − t_g) at radius r."""
    total = sum(
        m.factor * math.exp(-min(m.root**2 * fourier, 700.0)) * _shape(m.root, r, m.insulated)[0] for m in modes
    )
    return min(max(total, 0.0), 1.0)
