"""Shared sources, inputs and Reynolds-equation arithmetic of the plain bearing calculations (M-33xx and M-34xx)."""

from __future__ import annotations

import math
from itertools import pairwise

from calcbasis import CalcError, Param, Source

from ._drive import positive


def rp1255(section: str, note: str) -> Source:
    return Source(
        title="Hamrock, B. J.: Fundamentals of Fluid Film Lubrication (NASA RP-1255)",
        publisher="NASA, 1991",
        license_status="public_domain",
        section=section,
        url="https://ntrs.nasa.gov/api/citations/19910021217/downloads/19910021217.pdf",
        note=note,
    )


REYNOLDS = Source(
    title="Solution of the Reynolds equation with cosine series over the width",
    license_status="own_derivation",
    note="The pressure is written as a sum of cosines over the width, each zero at the two open ends. For every cosine "
    "an ordinary differential equation along the direction of motion is left, which is solved with finite "
    "differences. The results were compared with a two-dimensional finite-difference solution.",
)
HEAT_BALANCE = Source(
    title="Heat balance of the oil film",
    license_status="own_derivation",
    note="All friction heat leaves with the oil that flows out at the open sides: ΔT = P_f/(ρ·c·Q). Heat that goes into "
    "the shaft and the housing is left out, so the temperature rise is on the high side.",
)

BORE = positive("diameter", "Diameter of the shaft in the bearing.", "mm", "D")
WIDTH = positive("width", "Width of the bearing along the shaft.", "mm", "B")
CLEARANCE = positive("radial_clearance", "Bore radius minus shaft radius, warm.", "um", "c")
SPEED = positive("speed", "Speed of the shaft.", "rpm", "n")


def viscosity(text: str = "Dynamic viscosity of the oil at the mean temperature of the film.") -> Param:
    return positive("viscosity", text, "mPa*s", "μ")


DENSITY = positive(
    "density",
    "Density of the oil. Give it with the specific heat to get the temperature rise.",
    "kg/m**3",
    "ρ",
    required=False,
)
SPECIFIC_HEAT = positive("specific_heat", "Specific heat of the oil.", "J/(kg*K)", "c_p", required=False)


def oil_heat(calc_id: str, v) -> float | None:
    """ρ·c_p in J/(m³·K), or None if the oil data are not given."""
    if v["density"] is not None and v["specific_heat"] is not None:
        return v["density"] * v["specific_heat"]
    if v["specific_heat"] is not None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: specific_heat is given without the density of the oil.",
            hint="Give both density and specific_heat to get the temperature rise, or leave both out.",
        )
    return None


def taylor_check(ctx, density: float | None, surface: float, clearance: float, viscosity: float, radius: float) -> None:
    """Warn about vortices in the gap; SI units."""
    if density is None:
        return
    reynolds = density * surface * clearance / viscosity
    if reynolds > 41.3 * math.sqrt(radius / clearance):
        ctx.warn(
            "not_laminar",
            f"The Reynolds number of the gap is {reynolds:.0f}, above the start of Taylor vortices. Friction and heat "
            "are then larger than calculated here.",
        )


def _modes(count: int, ratio: float) -> list[tuple[float, float]]:
    """(a_k, β_k²) of the cosine series of 1 over the width; ratio = length scale over width."""
    odd = [2 * k + 1 for k in range(count)]
    return [(4.0 * (-1) ** (n // 2) / (n * math.pi), (n * math.pi * ratio) ** 2) for n in odd]


class JournalFilm:
    """Pressure film of a full journal bearing, Reynolds condition at the end of the film, in dimensionless form.

    The film starts at the widest gap. Pressures are over μ·ω·(r/c)², forces over μ·ω·r·B·(r/c)².
    """

    GRID = 240
    MODES = 8

    def __init__(self, eccentricity: float, width_ratio: float):
        eps, size = eccentricity, self.GRID
        step = 2.0 * math.pi / size
        root = math.sqrt(1.0 - eps * eps)
        # Sommerfeld's angle γ: 1 + ε·cos θ = (1 − ε²)/(1 − ε·cos γ) makes the grid fine where the film is thin.
        nodes = [1.0 - eps * math.cos(i * step) for i in range(size + 1)]
        gap = [root * root / x for x in nodes]
        turn = [root / x for x in nodes]
        sine = [root * math.sin(i * step) / x for i, x in enumerate(nodes)]
        cosine = [(math.cos(i * step) - eps) / x for i, x in enumerate(nodes)]
        middle = [1.0 - eps * math.cos((i + 0.5) * step) for i in range(size)]
        flow = [(root * root / x) ** 3 * x / root for x in middle]
        modes = _modes(self.MODES, 1.0 / (2.0 * width_ratio))
        upper = [[0.0] * (size + 1) for _ in modes]
        right = [[0.0] * (size + 1) for _ in modes]
        end = size
        for i in range(1, size):
            leak = gap[i] ** 3 * turn[i] * step * step
            wedge = 6.0 * eps * sine[i] * turn[i] * step * step
            total = 0.0
            for k, (part, beta) in enumerate(modes):
                pivot = flow[i - 1] + flow[i] + beta * leak - flow[i - 1] * upper[k][i - 1]
                upper[k][i] = flow[i] / pivot
                right[k][i] = (wedge * part + flow[i - 1] * right[k][i - 1]) / pivot
                total += part * right[k][i]
            if total <= 0.0:
                end = i
                break
        mean, centre = [0.0] * (end + 1), [0.0] * (end + 1)
        for k, (part, _) in enumerate(modes):
            x = 0.0
            for i in range(end - 1, 0, -1):
                x = right[k][i] + upper[k][i] * x
                mean[i] += part / 2.0 * x
                centre[i] += x
        along = -step * sum(p * t * c for p, t, c in zip(mean, turn, cosine, strict=False))
        across = step * sum(p * t * s for p, t, s in zip(mean, turn, sine, strict=False))
        self.force = math.hypot(along, across)
        self.attitude = math.atan2(across, along)
        self.end_angle = math.atan2(sine[end], cosine[end]) % (2.0 * math.pi)
        self.peak = max(centre)
        self.torque = 2.0 * math.pi / root + eps * across / 2.0
        self.side_flow = (gap[0] - gap[end]) / 2.0 - mean[1] * flow[0] / (12.0 * step)


def journal_eccentricity(calc_id: str, force: float, width_ratio: float, solve) -> float:
    """Eccentricity ratio at which solve(ε) gives the dimensionless force; bisection on 1 − ε."""
    low, high = 0.005, 0.98
    if not solve(low) <= force <= solve(high):
        heavy = force > solve(low)
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the load gives an eccentricity ratio {'above 0.98' if heavy else 'below 0.005'}.",
            hint="The film is too thin: use more viscosity, speed or width, or less load."
            if heavy
            else "The shaft runs almost centred: use mechanical/M-3302 for the friction.",
        )
    for _ in range(60):
        middle = 1.0 - math.sqrt((1.0 - low) * (1.0 - high))
        if solve(middle) < force:
            low = middle
        else:
            high = middle
        if high - low < 1e-10:
            break
    return (low + high) / 2.0


class PadFilm:
    """Pressure film under a plane pad that tilts towards the sliding surface, in dimensionless form.

    Gap H = 1 + m·(1 − X), pressures over μ·u·L/h², load over μ·u·L²·B/h². ratio = L/B.
    """

    GRID = 300
    MODES = 15

    def __init__(self, taper: float, ratio: float):
        size = self.GRID
        # Equal steps of ln H keep the grid fine near the thin end.
        inlet = 1.0 + taper
        gap = [inlet ** (1.0 - i / size) for i in range(size + 1)]
        place = [(inlet - h) / taper for h in gap]
        spans = [b - a for a, b in pairwise(place)]
        flow = [((a + b) / 2.0) ** 3 / dx for (a, b), dx in zip(pairwise(gap), spans, strict=True)]
        modes = _modes(self.MODES, ratio)
        self.load = moment = 0.0
        mean, centre = [0.0] * (size + 1), [0.0] * (size + 1)
        for part, beta in modes:
            upper, right = [0.0] * (size + 1), [0.0] * (size + 1)
            for i in range(1, size):
                cell = (spans[i - 1] + spans[i]) / 2.0
                wedge = 3.0 * (gap[i - 1] - gap[i + 1])
                pivot = flow[i - 1] + flow[i] + beta * gap[i] ** 3 * cell - flow[i - 1] * upper[i - 1]
                upper[i] = flow[i] / pivot
                right[i] = (wedge * part + flow[i - 1] * right[i - 1]) / pivot
            x = 0.0
            for i in range(size - 1, 0, -1):
                x = right[i] + upper[i] * x
                mean[i] += part / 2.0 * x
                centre[i] += x
        for i in range(1, size):
            cell = mean[i] * (spans[i - 1] + spans[i]) / 2.0
            self.load += cell
            moment += cell * place[i]
        self.peak = max(centre)
        self.centre = moment / self.load
        # The moving surface: shear μ·u/h plus the half of the pressure slope that the wedge carries.
        self.friction = math.log(inlet) / taper + taper * self.load / 2.0
        self.inflow = (gap[0] + gap[1]) / 4.0 - flow[0] * mean[1] / 12.0
        self.outflow = (gap[-2] + gap[-1]) / 4.0 + flow[-1] * mean[-2] / 12.0
