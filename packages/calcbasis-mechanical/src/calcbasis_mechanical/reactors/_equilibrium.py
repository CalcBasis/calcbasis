"""Equilibrium of one reaction, for ideal gases (pressures in bar) and for liquids (concentrations in mol/L).

The extent of the reaction is found from ln Q(extent) = ln K. ln Q rises with the extent, so the root is unique.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

from ._common import GAS_CONSTANT, ZERO, bisect, missing, nonnegative, positive, scope_error, temperature

VANT_HOFF = (
    positive("equilibrium_constant", "Equilibrium constant at the reference temperature, as a number.", "1", "K_R"),
    temperature("reference_temperature", "Temperature of the equilibrium constant and of the reaction heat.", "t_R"),
    Param(
        "reaction_enthalpy",
        "Heat of reaction for the coefficients as given, at the reference temperature: negative if heat is released.",
        unit="kJ/mol",
        symbol="Δ H",
        hard_min=-10000.0,
        hard_max=10000.0,
    ),
)
HEAT_ROWS = Param(
    "species",
    "Species that take part and inert ones, the key reactant first.",
    kind="table",
    min_rows=2,
    max_rows=8,
    fields=(
        Param(
            "coefficient",
            "Moles in the equation: negative if used, positive if formed, 0 if inert.",
            unit="1",
            symbol="ν_i",
            hard_min=-50.0,
            hard_max=50.0,
        ),
        nonnegative("feed", "Flow in the feed.", "kmol/h", "F_i"),
        positive("heat_capacity", "Mean heat capacity.", "J/(mol*K)", "c_i"),
    ),
)
PHASE = Param(
    "phase",
    "Gas, with pressures in bar in the equilibrium constant, or liquid of constant density, with mol/L.",
    kind="choice",
    choices=("gas", "liquid"),
    default="gas",
    default_reason="gas reactions over a catalyst are the usual case",
)


def phase_scale(calc_id: str, v) -> float:
    """Pressure in bar of a gas, or the factor from kmol/h to mol/L of a liquid."""
    if v["phase"] == "gas":
        if v["pressure"] is None:
            raise missing(calc_id, "a gas needs the pressure.", "Give pressure as an absolute value.")
        return v["pressure"]
    if v["volume_flow"] is None:
        raise missing(calc_id, "a liquid needs the volume flow.", "Give volume_flow.")
    return 1.0 / v["volume_flow"]


def vant_hoff(log_k: float, t_ref: float, enthalpy: float, capacity: float, t: float) -> float:
    """ln K at t from ln K at t_ref; enthalpy in J/mol at t_ref, capacity in J/(mol·K), temperatures in K."""
    return (
        log_k
        + (enthalpy - t_ref * capacity) / GAS_CONSTANT * (1.0 / t_ref - 1.0 / t)
        + capacity / GAS_CONSTANT * math.log(t / t_ref)
    )


class Equilibrium:
    """One reaction with the amounts at the start and the scale of pressure or volume.

    scale is the pressure in bar for a gas and one over the volume for a liquid.
    """

    def __init__(self, calc_id: str, coefficients: list[float], amounts: list[float], scale: float, gas: bool):
        self.nu, self.n, self.scale, self.gas = coefficients, amounts, scale, gas
        if not (any(c < 0.0 for c in coefficients) and any(c > 0.0 for c in coefficients)):
            raise CalcError(
                "invalid_value",
                f"{calc_id}: the reaction needs a species that is used and one that is formed.",
                hint="Coefficients are negative for used and positive for formed species.",
            )
        self.low = max(-n / c for n, c in zip(amounts, coefficients, strict=True) if c > 0.0)
        self.high = min(n / -c for n, c in zip(amounts, coefficients, strict=True) if c < 0.0)
        if self.high <= self.low:
            raise scope_error(calc_id, "a reactant and a product are both missing.", "Check the amounts.")

    def amounts(self, extent: float) -> list[float]:
        return [max(n + c * extent, 0.0) for n, c in zip(self.n, self.nu, strict=True)]

    def log_quotient(self, extent: float) -> float:
        now = self.amounts(extent)
        scale = self.scale / sum(now) if self.gas else self.scale
        total = 0.0
        for n, c in zip(now, self.nu, strict=True):
            if c == 0.0:
                continue
            if n <= 0.0:
                return -math.inf if c > 0.0 else math.inf
            total += c * math.log(n * scale)
        return total

    def extent(self, log_k: float) -> float:
        return bisect(lambda x: self.log_quotient(x) - log_k, self.low, self.high)


class AdiabaticReaction:
    """The same reaction with constant heat capacities, so that the extent sets the temperature."""

    def __init__(self, calc_id: str, v, scale: float):
        rows = v["species"]
        self.calc_id = calc_id
        self.nu, self.feed = [r["coefficient"] for r in rows], [r["feed"] for r in rows]
        if self.nu[0] >= 0.0 or self.feed[0] <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: row 1 must be the key reactant, with a negative coefficient and a feed.",
                hint="Put the species that the conversion refers to first.",
            )
        self.balance = Equilibrium(calc_id, self.nu, self.feed, scale, v["phase"] == "gas")
        self.capacity = sum(r["feed"] * r["heat_capacity"] for r in rows)
        self.change = sum(r["coefficient"] * r["heat_capacity"] for r in rows)
        self.t_ref = v["reference_temperature"] + ZERO
        self.enthalpy = 1000.0 * v["reaction_enthalpy"]
        self.log_ref = math.log(v["equilibrium_constant"])

    def log_k(self, t: float) -> float:
        return vant_hoff(self.log_ref, self.t_ref, self.enthalpy, self.change, t)

    def enthalpy_at(self, t: float) -> float:
        return self.enthalpy + self.change * (t - self.t_ref)

    def conversion(self, extent: float) -> float:
        return -self.nu[0] * extent / self.feed[0]

    def extent_of(self, conversion: float) -> float:
        return conversion * self.feed[0] / -self.nu[0]

    def outlet(self, start: float, t_in: float, end: float) -> float:
        """Temperature in K after the extent has gone from start to end without heat exchange."""
        step = end - start
        capacity = self.capacity + self.change * end
        return t_in - step * self.enthalpy_at(t_in) / capacity

    def equilibrium(self, t: float) -> float:
        return self.balance.extent(self.log_k(t))

    def adiabatic(self, start: float, t_in: float) -> float:
        """Extent at which the equilibrium is met on the adiabatic line from start and t_in."""

        def miss(extent: float) -> float:
            t = self.outlet(start, t_in, extent)
            if t <= 0.0:
                return math.inf
            return self.balance.log_quotient(extent) - self.log_k(t)

        return bisect(miss, start, self.balance.high)
