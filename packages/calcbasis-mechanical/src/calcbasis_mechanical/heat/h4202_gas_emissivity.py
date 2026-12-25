"""mechanical/H-4202 — emissivity of water vapour and carbon dioxide."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import scope_error, temperature
from ._gas import AHTT_GAS, BEAM, DIOXIDE, VAPOUR, WSGG, gas_state
from ._radiation import ZERO, emissive_power

CALC_ID = "mechanical/H-4202"


def _formula(v, ctx):
    wall = v["wall_temperature"] + ZERO if v["wall_temperature"] is not None else None
    if wall is not None and wall < 200.0:
        raise scope_error(CALC_ID, "the wall is colder than 200 K.", "Check the wall temperature.")
    emitted, absorbed, path = gas_state(CALC_ID, v, ctx, wall)
    out = {
        "emissivity": emitted,
        "path": path,
        "vapour_ratio": v["vapour_pressure"] / (v["vapour_pressure"] + v["dioxide_pressure"]),
        "emissive_flux": emitted * emissive_power(v["gas_temperature"]),
    }
    if absorbed is not None:
        out["absorptivity"] = absorbed
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Emissivity of combustion gas (water vapour and carbon dioxide)",
        version="1.0.0",
        summary=(
            "Total emissivity of a gas with water vapour and carbon dioxide at atmospheric pressure, from their "
            "partial pressures, the mean beam length and the temperature, and its absorptivity for the radiation "
            "of a colder wall."
        ),
        keywords=(
            "gas emissivity water vapour carbon dioxide",
            "weighted sum of gray gases",
            "WSGG model",
            "flue gas emissivity",
            "gas absorptivity wall temperature",
            "烟气黑度",
            "气体发射率",
            "水蒸气二氧化碳发射率",
            "加权灰气体模型",
            "三原子气体辐射",
        ),
        inputs=(
            VAPOUR,
            DIOXIDE,
            BEAM,
            temperature("gas_temperature", "Temperature of the gas.", "t_g"),
            temperature("wall_temperature", "Temperature of the wall, for the absorptivity.", "t_w", required=False),
        ),
        outputs=(
            Output("emissivity", "Emissivity of the gas.", "1", "ε_g"),
            Output("absorptivity", "Absorptivity of the gas for the radiation of the wall.", "1", "α_g"),
            Output("path", "Partial pressures times mean beam length.", "atm*m", "X"),
            Output("vapour_ratio", "Share of water vapour in both gases.", "1", "x_w"),
            Output("emissive_flux", "Radiation of the gas that reaches the wall.", "W/m**2", "q_g"),
        ),
        formulas=(
            "X = (p_w + p_c)·L, x_w = p_w/(p_w + p_c)",
            "ε_g(X, T) = Σ a_i·(1 − exp(−k_i·X)), a_i = Σ b_ij·T^(j−1), i = 1 to 3, j = 1 to 4",
            (
                "k_i, b_ij: straight interpolation over x_w between the coefficients of the source for x_w = 0, 1/2, "
                "2/3 and 1; for x_w = 1 one set up to p_w = 0.5 atm and one above"
            ),
            "α_g = ε_g(X·T_w/T_g, T_w)·√(T_g/T_w), T = t + 273.15 K",
            "q_g = ε_g·σ·T_g⁴",
        ),
        assumptions=(
            "Total pressure near 1 atm; the gas has one temperature and composition.",
            "The overlap of the bands of both gases is contained in the coefficients.",
        ),
        limitations=(
            (
                "Range of the model: 600 to 2400 K and 0.001 to 10 atm·m; it follows measured values to several "
                "percent, not better."
            ),
            "Soot, ash and coal dust make a flame radiate more and are not included.",
            "Firing with oxygen instead of air at high carbon dioxide shares lies outside the data of the model.",
        ),
        sources=(
            WSGG,
            AHTT_GAS,
        ),
        related=(
            "mechanical/H-4201",
            "mechanical/H-4203",
            "mechanical/H-4001",
        ),
        formula=_formula,
    )
)
