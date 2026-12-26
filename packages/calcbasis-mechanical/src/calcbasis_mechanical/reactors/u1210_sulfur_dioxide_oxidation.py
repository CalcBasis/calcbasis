"""mechanical/U-1210 — equilibrium of the oxidation of sulfur dioxide."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ZERO, bisect, fraction, own, positive, scope_error, temperature
from ._thermo import NASA, NASA_R, check_temperature, enthalpy, gibbs

CALC_ID = "mechanical/U-1210"


def _log_k(t: float) -> float:
    return -(gibbs("SO3", t) - gibbs("SO2", t) - 0.5 * gibbs("O2", t)) / (NASA_R * t)


def _formula(v, ctx):
    t, p = v["temperature"] + ZERO, v["pressure"]
    check_temperature(CALC_ID, t)
    a, b, c = v["sulfur_dioxide"], v["oxygen"], v["sulfur_trioxide"]
    if a + b + c > 1.0 + 1e-9:
        raise CalcError("invalid_value", f"{CALC_ID}: the mole fractions add up to more than 1.", hint="Check them.")
    top = min(1.0, 2.0 * b / a)

    def log_quotient(x: float) -> float:
        oxygen = (b - a * x / 2.0) * p / (1.0 - a * x / 2.0)
        return math.log((c + a * x) / (a * (1.0 - x))) - 0.5 * math.log(oxygen)

    def root(log_k: float) -> float:
        low, high = -c / a, top
        for _ in range(200):
            x = (low + high) / 2.0
            if x in (low, high):
                break
            if log_quotient(x) < log_k:
                low = x
            else:
                high = x
        return x

    log_k = _log_k(t)
    if abs(log_k) > 690.0:
        raise scope_error(CALC_ID, "the equilibrium constant leaves the range of numbers.", "Check the temperature.")
    x = root(log_k)
    total = 1.0 - a * x / 2.0
    out = {
        "conversion": x,
        "equilibrium_constant": math.exp(log_k),
        "reaction_enthalpy": (enthalpy("SO3", t) - enthalpy("SO2", t) - 0.5 * enthalpy("O2", t)) / 1000.0,
        "sulfur_dioxide_out": a * (1.0 - x) / total,
        "oxygen_out": (b - a * x / 2.0) / total,
        "sulfur_trioxide_out": (c + a * x) / total,
    }
    if v["target"] is not None:
        if v["target"] >= top:
            raise scope_error(CALC_ID, "the oxygen does not suffice for the wanted conversion.", "Give more oxygen.")
        need = log_quotient(v["target"])
        if not _log_k(3000.0) < need < _log_k(250.0):
            raise scope_error(CALC_ID, "no temperature between 250 K and 3000 K gives this conversion.", "Check it.")
        out["highest_temperature"] = bisect(lambda s: need - _log_k(s), 250.0, 3000.0) - ZERO
    if x < 0.0:
        ctx.warn("runs_backwards", "The gas lies beyond the equilibrium: SO3 breaks down.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sulfur dioxide oxidation to sulfur trioxide: equilibrium conversion",
        version="1.0.0",
        summary=(
            "Equilibrium conversion of sulfur dioxide with oxygen to sulfur trioxide at a temperature and "
            "pressure, the gas at equilibrium, and the temperature below which a wanted conversion is possible."
        ),
        keywords=(
            "SO2 oxidation equilibrium",
            "sulfuric acid contact process",
            "SO3 conversion",
            "converter equilibrium curve",
            "sulfur trioxide",
            "二氧化硫氧化",
            "平衡转化率",
            "硫酸转化器",
            "三氧化硫",
            "接触法制酸",
        ),
        inputs=(
            temperature("temperature", "Temperature.", "t"),
            positive(
                "pressure",
                "Absolute pressure.",
                "bar",
                "p",
                required=False,
                default=1.01325,
                default_reason="atmospheric",
            ),
            Param(
                "sulfur_dioxide",
                "Mole fraction of SO2 in the feed gas.",
                unit="1",
                symbol="y_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "oxygen",
                "Mole fraction of O2 in the feed gas.",
                unit="1",
                symbol="y_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            fraction(
                "sulfur_trioxide",
                "Mole fraction of SO3 in the feed gas; the rest is inert.",
                "y_3",
                required=False,
                default=0.0,
                default_reason="fresh gas",
            ),
            Param(
                "target",
                "Wanted conversion, for the highest temperature at which it is possible.",
                unit="1",
                symbol="X_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99999,
                required=False,
            ),
        ),
        outputs=(
            Output("conversion", "Conversion of SO2 at equilibrium; negative if SO3 breaks down.", "1", "X_e"),
            Output("equilibrium_constant", "Equilibrium constant of SO2 + ½ O2 = SO3, pressures in bar.", "1", "K_p"),
            Output(
                "reaction_enthalpy", "Heat of reaction per mole of SO2: negative if heat is released.", "kJ/mol", "Δ H"
            ),
            Output("sulfur_dioxide_out", "Mole fraction of SO2 at equilibrium.", "1", "y_1e"),
            Output("oxygen_out", "Mole fraction of O2 at equilibrium.", "1", "y_2e"),
            Output("sulfur_trioxide_out", "Mole fraction of SO3 at equilibrium.", "1", "y_3e"),
            Output("highest_temperature", "Highest temperature for the wanted conversion.", "degC", "t_h"),
        ),
        formulas=(
            "ln K_p = −ΔG/(R·T), ΔG = G(SO3) − G(SO2) − G(O2)/2 from the NASA polynomials",
            "K_p = (y_3 + y_1·X_e)/(y_1·(1 − X_e))·√[(1 − y_1·X_e/2)/((y_2 − y_1·X_e/2)·p)]",
        ),
        assumptions=("Ideal gas, one reaction. Everything that is not SO2, O2 or SO3 is inert.",),
        limitations=(
            (
                "The catalyst needs about its ignition temperature to work at all; the equilibrium says nothing about "
                "the rate."
            ),
            "Near the dew point of sulfuric acid water in the gas changes the picture.",
        ),
        sources=(
            NASA,
            own(
                "Equilibrium of one reaction",
                "The mole balance put into the equilibrium constant and solved for the conversion.",
            ),
        ),
        related=(
            "mechanical/U-1201",
            "mechanical/U-1203",
            "mechanical/U-1205",
            "mechanical/U-5103",
        ),
        formula=_formula,
    )
)
