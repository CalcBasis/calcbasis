"""mechanical/D-1206 — density, solubility and boiling point of sodium chloride brine."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    PSYCHROLIB,
    WATERTAP_BRINE,
    bisect,
    one_of,
    scope_error,
    vapor_pressure,
)

CALC_ID = "mechanical/D-1206"

DENSITY = (
    (1.0001e3, 0.7666e3, -0.0149e3, 0.2663e3, 0.8845e3),
    (-0.0214, -3.496, 10.02, -6.56, -31.37),
    (-5.263e-3, 39.87e-3, -176.2e-3, 363.5e-3, -7.784e-3),
    (15.42e-6, -167e-6, 980.7e-6, -2573e-6, 876.6e-6),
    (-0.0276e-6, 0.2978e-6, -2.017e-6, 6.345e-6, -3.914e-6),
)
ENTHALPY = (
    (0.0005e3, 0.0378e3, -0.3682e3, -0.6529e3, 2.89e3),
    (4.145, -4.973, 4.482, 18.31, -46.41),
    (0.0007, -0.0059, 0.0854, -0.4951, 0.8255),
    (-0.0048e-3, 0.0639e-3, -0.714e-3, 3.273e-3, -4.85e-3),
    (0.0202e-6, -0.2432e-6, 2.054e-6, -8.211e-6, 11.43e-6),
)
VAPOR = (
    (0.9083e-3, -0.569e-3, 0.1945e-3, -3.736e-3, 2.82e-3),
    (-0.0669e-3, 0.0582e-3, -0.1668e-3, 0.6761e-3, -2.091e-3),
    (7.541e-6, -5.143e-6, 6.482e-6, -52.62e-6, 115.7e-6),
    (-0.0922e-6, 0.0649e-6, -0.1313e-6, 0.8024e-6, -1.986e-6),
    (1.237e-9, -0.753e-9, 0.1448e-9, -6.964e-9, 14.61e-9),
)


def _poly(table, t: float, x: float) -> float:
    return sum(sum(a * x**j for j, a in enumerate(row)) * t**i for i, row in enumerate(table))


def saturation(t: float) -> float:
    """Mass fraction of sodium chloride in the saturated brine."""
    return 0.2628 + 62.75e-6 * t + 1.084e-6 * t**2


def water_activity(t: float, x: float) -> float:
    return _poly(VAPOR, t, x) / _poly(VAPOR, t, 0.0)


def _pure(p: float) -> float:
    """Boiling temperature of water in °C, from the same vapour pressure as that of the brine."""
    return bisect(lambda t: vapor_pressure(t) - p, 0.01, 200.0)


def _boiling(t: float, x: float) -> float:
    """Vapour pressure in kPa."""
    return vapor_pressure(t) * water_activity(t, x)


def _formula(v, ctx):
    x = v["salt_fraction"]
    if one_of(CALC_ID, v, ("temperature", "boiling_pressure")) == "boiling_pressure":
        p = v["boiling_pressure"]
        if not vapor_pressure(10.0) <= p or _boiling(150.0, x) < p:
            raise scope_error(
                CALC_ID, "at this pressure the brine boils outside 10 to 150 °C.", "The equations cover that range."
            )
        t = bisect(lambda k: _boiling(k, x) - p, 10.0, 150.0)
    else:
        t = v["temperature"]
    full = saturation(t)
    if x > full * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the brine is saturated at {full:.4g} kg/kg at {t:.4g} °C, so the rest of the salt is solid.",
            "Give the salt that is dissolved. The crystals follow from mechanical/D-3001.",
        )
    rho, p = _poly(DENSITY, t, x), _boiling(t, x)
    return {
        "density": rho,
        "salt_concentration": rho * x,
        "boiling_point_rise": t - _pure(p) if x else 0.0,
        "brine_temperature": t,
        "vapor_pressure": p,
        "water_activity": water_activity(t, x),
        "enthalpy": _poly(ENTHALPY, t, x),
        "saturated_fraction": full,
        "solubility_per_water": full / (1.0 - full),
        "saturation_share": x / (1.0 - x) / (full / (1.0 - full)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sodium chloride brine: density, solubility and boiling point rise",
        version="1.0.0",
        summary=(
            "Density, vapour pressure, boiling point rise, enthalpy and saturation of a solution of table salt in "
            "water, at a temperature or at the pressure where it boils."
        ),
        keywords=(
            "sodium chloride solution",
            "brine density",
            "boiling point elevation of brine",
            "NaCl properties",
            "saturated brine",
            "salt evaporator",
            "氯化钠溶液",
            "盐水密度",
            "氯化钠沸点升高",
            "饱和盐水",
            "卤水",
        ),
        inputs=(
            Param(
                "salt_fraction", "Dissolved salt over the mass of the brine.", symbol="x", hard_min=0.0, hard_max=0.3
            ),
            Param(
                "temperature",
                "Temperature of the brine. Give this or the pressure.",
                unit="degC",
                symbol="t",
                hard_min=10.0,
                hard_max=150.0,
                required=False,
            ),
            Param(
                "boiling_pressure",
                "Absolute pressure at which the brine boils.",
                unit="kPa",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("density", "Density.", "kg/m**3", "ρ"),
            Output("boiling_point_rise", "Boiling point rise.", "delta_degC", "Δt_b"),
            Output(
                "brine_temperature",
                "Temperature of the brine, at which it boils if a pressure is given.",
                "degC",
                "t_1",
            ),
            Output("vapor_pressure", "Vapour pressure.", "kPa", "p_v"),
            Output("water_activity", "Vapour pressure over that of pure water.", "1", "a_w"),
            Output("enthalpy", "Enthalpy above water at 0 °C.", "kJ/kg", "h"),
            Output(
                "saturated_fraction", "Mass fraction of salt in the saturated brine at the temperature.", "1", "x_s"
            ),
            Output("solubility_per_water", "Salt that dissolves per kg of water.", "1", "s"),
            Output("saturation_share", "Salt per water over that at saturation.", "1", "y_s"),
            Output("salt_concentration", "Salt per volume.", "kg/m**3", "c"),
        ),
        formulas=(
            "x_s = 0.2628 + 62.75·10⁻⁶·t + 1.084·10⁻⁶·t², s = x_s/(1 − x_s)",
            "ρ = Σ Σ a_ij·x^j·t^i, h = Σ Σ b_ij·x^j·t^i, i and j from 0 to 4 (equations 7 and 8 of the paper)",
            "a_w = P(t, x)/P(t, 0), P = Σ Σ c_ij·x^j·t^i (equation 6 of the paper)",
            "p_v = a_w·p_s(t)",
            "Δt_b = t − t_s(p_v)",
            "y_s = [x/(1 − x)]/s, c = ρ·x",
        ),
        assumptions=(("Pure sodium chloride in water."),),
        limitations=(
            (
                "The polynomial of the paper for the vapour pressure is several percent off for pure water below "
                "50 °C, so only its ratio to pure water is used, together with the vapour pressure of water from "
                "the handbook of ASHRAE."
            ),
            (
                "Brine from the sea or from a salt lake also holds magnesium, calcium and sulfate, which raise "
                "the boiling point near the end of the evaporation."
            ),
        ),
        sources=(
            WATERTAP_BRINE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-1202",
            "mechanical/D-1204",
            "mechanical/D-3001",
            "mechanical/D-2101",
        ),
        formula=_formula,
    )
)
