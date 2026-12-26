"""Reactors whose temperature changes: rate constant after Arrhenius, heat balance with constant properties.

The heat of reaction refers to one mole of A. With complete conversion and no cooling the mixture would warm by the
adiabatic rise (−ΔH)·C_A0/(ρ·c_p), and at the conversion X by X times that value.
"""

from __future__ import annotations

import math

from calcbasis import Param

from ._common import GAS_CONSTANT, ZERO, positive, scope_error, temperature
from ._kinetics import CONCENTRATION, ORDER, RATE_CONSTANTS, RateLaw

HEAT_OF_REACTION = Param(
    "reaction_enthalpy",
    "Heat of reaction per mole of A: negative if heat is released.",
    unit="kJ/mol",
    symbol="Δ H",
    hard_min=-10000.0,
    hard_max=10000.0,
)
PROPERTIES = (
    positive("density", "Density of the feed or the mixture.", "kg/m**3", "ρ"),
    positive("specific_heat", "Specific heat capacity of the mixture.", "kJ/(kg*K)", "c_p"),
)
HOT_KINETICS = (
    ORDER,
    *RATE_CONSTANTS,
    temperature("reference_temperature", "Temperature at which the rate constant or the initial rate holds.", "t_R"),
    positive("activation_energy", "Activation energy.", "kJ/mol", "E_a"),
    CONCENTRATION,
    HEAT_OF_REACTION,
    *PROPERTIES,
)
HOT_RATE = "s = s_R·exp[(E_a/R)·(1/T_R − 1/T)], s_R = k·C_A0^(n−1) = r_0/C_A0"
HOT_RATE_TEX = (
    r"s = s_R \exp \left[ \frac{E_a}{R} \left( \frac{1}{T_R} - \frac{1}{T} \right) \right], "
    r"\quad s_R = k C_{A0}^{n-1} = \frac{r_0}{C_{A0}}"
)
RISE = "Δt_ad = (−ΔH)·C_A0/(ρ·c_p)"


def gauss(f, a: float, b: float, panels: int = 800) -> float:
    """Integral by three Gauss points in each of the panels."""
    shift, h = math.sqrt(0.15), (b - a) / panels
    total = 0.0
    for i in range(panels):
        middle = a + (i + 0.5) * h
        total += 5.0 * f(middle - shift * h) + 8.0 * f(middle) + 5.0 * f(middle + shift * h)
    return total * h / 18.0


def march(f, end: float, target: float, panels: int = 2000) -> float | None:
    """Upper limit at which the integral of f from 0 reaches the target, or None if it does not before end.

    f may turn infinite where a reaction comes to rest; the limit then lies before that point.
    """
    total, h = 0.0, end / panels
    for i in range(panels):
        part = gauss(f, i * h, (i + 1) * h, 1)
        if total + part >= target:
            low, high = i * h, (i + 1) * h
            for _ in range(60):
                middle = (low + high) / 2.0
                if total + gauss(f, i * h, middle, 8) < target:
                    low = middle
                else:
                    high = middle
            return (low + high) / 2.0
        total += part
    return None


def highest(f, a: float, b: float, steps: int = 400) -> float:
    """Place of the highest value of a smooth function between a and b."""
    h = (b - a) / steps
    best = max(range(steps + 1), key=lambda i: f(a + i * h))
    if best in (0, steps):
        return a + best * h
    low, high = a + (best - 1) * h, a + (best + 1) * h
    for _ in range(80):
        c, d = low + (high - low) / 3.0, high - (high - low) / 3.0
        if f(c) < f(d):
            low = c
        else:
            high = d
    return (low + high) / 2.0


def adiabatic_rise(v) -> float:
    """Rise in K at complete conversion; negative for a reaction that takes up heat."""
    return -1000.0 * v["reaction_enthalpy"] * v["concentration"] / (v["density"] * v["specific_heat"])


class HotRate:
    """Power law whose rate factor follows the Arrhenius equation; temperatures in K."""

    def __init__(self, calc_id: str, v):
        self.calc_id = calc_id
        self.law = RateLaw(calc_id, v)
        self.order = self.law.order
        self.slope = 1000.0 * v["activation_energy"] / GAS_CONSTANT
        self.t_ref = v["reference_temperature"] + ZERO
        self.rise = adiabatic_rise(v)

    def log_speed(self, t: float) -> float:
        return math.log(self.law.speed) + self.slope * (1.0 / self.t_ref - 1.0 / t)

    def speed(self, t: float) -> float:
        """Rate factor in 1/min at t."""
        log = self.log_speed(t)
        if log > 690.0:
            raise scope_error(self.calc_id, "the rate constant leaves the range of numbers.", "Check the data.")
        return math.exp(log) if log > -700.0 else 0.0

    def temperature(self, log_speed: float) -> float:
        """Temperature at which the rate factor has the given logarithm, infinite if none does."""
        inverse = 1.0 / self.t_ref - (log_speed - math.log(self.law.speed)) / self.slope
        return 1.0 / inverse if inverse > 0.0 else math.inf


class CooledTank:
    """Steady states of a stirred tank with a feed at t_in, space time tau and a coolant at a constant temperature.

    ratio is U·A/(q·ρ·c_p). Every conversion belongs to one temperature of the tank and so to one feed temperature;
    the steady states are the conversions whose feed temperature is the real one.
    """

    GRID = [-200.0 + 0.05 * i for i in range(4801)]

    def __init__(self, rate: HotRate, tau: float, ratio: float, coolant: float):
        self.rate, self.log_tau, self.ratio, self.coolant = rate, math.log(tau), ratio, coolant

    def tank_temperature(self, u: float) -> float:
        """Temperature that the kinetics ask for at the conversion X = 1/(1 + exp(−u))."""
        n = self.rate.order
        return self.rate.temperature(-math.log1p(math.exp(-u)) + n * math.log1p(math.exp(u)) - self.log_tau)

    def feed_temperature(self, u: float) -> float:
        t = self.tank_temperature(u)
        if math.isinf(t):
            return t
        x = 1.0 / (1.0 + math.exp(-u))
        return t * (1.0 + self.ratio) - self.rate.rise * x - self.ratio * self.coolant

    def _root(self, u0: float, u1: float, t_in: float) -> float:
        rising = self.feed_temperature(u1) > self.feed_temperature(u0)
        for _ in range(100):
            u = (u0 + u1) / 2.0
            if (self.feed_temperature(u) < t_in) == rising:
                u0 = u
            else:
                u1 = u
        return (u0 + u1) / 2.0

    def states(self, t_in: float) -> list[tuple[float, float, bool]]:
        """Conversion, temperature in K and stability (by slopes) of all steady states, the coldest first."""
        out = []
        values = [self.feed_temperature(u) for u in self.GRID]
        for i in range(len(values) - 1):
            a, b = values[i], values[i + 1]
            if (a < t_in) != (b < t_in):
                u = self._root(self.GRID[i], self.GRID[i + 1], t_in)
                out.append((1.0 / (1.0 + math.exp(-u)), self.tank_temperature(u), a < b))
        if values[-1] < t_in:  # order 0: the reactant is used up
            out.append((1.0, (t_in + self.rate.rise + self.ratio * self.coolant) / (1.0 + self.ratio), True))
        return sorted(out, key=lambda s: s[1]) if self.rate.rise >= 0.0 else out

    def turning_points(self) -> tuple[float, float] | None:
        """Feed temperatures in K of ignition and extinction, or None if there is one steady state at any feed."""
        values = [self.feed_temperature(u) for u in self.GRID]
        for i in range(1, len(values) - 1):
            if math.isinf(values[i]):  # the kinetics ask for more than any temperature gives
                return None
            if values[i] > values[i - 1] and values[i] >= values[i + 1]:
                high = i
                low = min(range(high, len(values)), key=values.__getitem__)
                if low == len(values) - 1:
                    return self._extreme(high, 1.0), values[low]
                return self._extreme(high, 1.0), self._extreme(low, -1.0)
        return None

    def _extreme(self, i: int, sign: float) -> float:
        a, b = self.GRID[i - 1], self.GRID[i + 1]
        for _ in range(200):
            c, d = a + (b - a) / 3.0, b - (b - a) / 3.0
            if sign * self.feed_temperature(c) < sign * self.feed_temperature(d):
                a = c
            else:
                b = d
        return self.feed_temperature((a + b) / 2.0)
