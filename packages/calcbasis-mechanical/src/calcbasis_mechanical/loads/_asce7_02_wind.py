"""Along-wind gust model of ASCE 7-02 section 6.5.8 and commentary C6.5.8, in ft and s."""

from __future__ import annotations

from math import exp, log, sqrt

from calcbasis import Param

from ._asce7_02 import FT

# Table 6-2: α̂ exponent and b̂ of the 3-s gust, ᾱ and b̄ of the mean hourly speed, c, ℓ (ft), ε̄, z_min (ft)
TERRAIN = {
    "B": (1 / 7.0, 0.84, 1 / 4.0, 0.45, 0.30, 320.0, 1 / 3.0, 30.0),
    "C": (1 / 9.5, 1.00, 1 / 6.5, 0.65, 0.20, 500.0, 1 / 5.0, 15.0),
    "D": (1 / 11.5, 1.07, 1 / 9.0, 0.80, 0.15, 650.0, 1 / 8.0, 7.0),
}
G_Q = G_V = 3.4

EXPOSURE = Param("exposure", "Exposure category (mechanical/L-2003).", kind="choice", choices=tuple(TERRAIN))
HEIGHT = Param("height", "Mean roof height, or height of the structure.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True, soft_max=600.0)  # fmt: skip
WIDTH = Param("width", "Horizontal width normal to the wind.", unit="m", symbol="B", hard_min=0.0, hard_min_exclusive=True)  # fmt: skip
DEPTH = Param("depth", "Horizontal depth parallel to the wind.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True)  # fmt: skip
DAMPING = Param("damping_ratio", "Damping ratio of the building, as a fraction of critical damping.", symbol="β", hard_min=0.0, hard_min_exclusive=True, hard_max=0.2)  # fmt: skip


def background(terrain, h, b):
    """Equivalent height, turbulence intensity, length scale and background response Q."""
    _, _, _, _, c, ell, eps, zmin = terrain
    z = max(0.6 * h, zmin)
    intensity = c * (33.0 / z) ** (1 / 6)
    scale = ell * (z / 33.0) ** eps
    q = sqrt(1.0 / (1.0 + 0.63 * ((b + h) / scale) ** 0.63))
    return z, intensity, scale, q


def rigid_gust(terrain, h, b):
    z, i, _, q = background(terrain, h, b)
    return 0.925 * (1.0 + 1.7 * G_Q * i * q) / (1.0 + 1.7 * G_V * i)


def admittance(eta):
    """Eq. 6-13; the series keeps the difference accurate for small η."""
    if eta < 1e-4:
        return 1.0 - 2.0 * eta / 3.0
    return 1.0 / eta - (1.0 - exp(-2.0 * eta)) / (2.0 * eta**2)


def peak_factor(n1, duration=3600.0):
    root = sqrt(2.0 * log(duration * n1))
    return root + 0.577 / root


def flexible(terrain, h, b, depth, n1, damping, speed):
    """Every step of Eq. 6-8 to 6-14; lengths in ft, speed (3-s gust, Exposure C, 33 ft) in ft/s."""
    z, i, scale, q = background(terrain, h, b)
    mean = terrain[3] * (z / 33.0) ** terrain[2] * speed
    reduced = n1 * scale / mean
    rn = 7.47 * reduced / (1.0 + 10.3 * reduced) ** (5 / 3)
    rh, rb = admittance(4.6 * n1 * h / mean), admittance(4.6 * n1 * b / mean)
    rl = admittance(15.4 * n1 * depth / mean)
    r = sqrt(rn * rh * rb * (0.53 + 0.47 * rl) / damping)
    gr = peak_factor(n1)
    g = 0.925 * (1.0 + 1.7 * i * sqrt((G_Q * q) ** 2 + (gr * r) ** 2)) / (1.0 + 1.7 * G_V * i)
    return {"z": z, "intensity": i, "scale": scale, "q": q, "mean": mean, "r": r, "gr": gr, "g": g}


def response(terrain, h, b, wind, n1, speed, cf, density, mass, mode, height, duration=3600.0):
    """Displacement and accelerations of Eq. C6-10 to C6-12 at a height; wind is the result of flexible()."""
    a_hat, b_hat = terrain[0], terrain[1]
    gust = b_hat * (wind["z"] / 33.0) ** a_hat * speed
    k = 1.65**a_hat / (a_hat + mode + 1.0)
    shape = (height / h) ** mode
    force = shape * density * b * h * cf / mass
    x = force * gust**2 / (2.0 * (2.0 * 3.141592653589793 * n1) ** 2) * k * wind["g"]
    rms = 0.85 * force * wind["mean"] ** 2 * wind["intensity"] * k * wind["r"]
    return x, rms, peak_factor(n1, duration) * rms


def feet(v, *names):
    return [v[n] / FT for n in names]
