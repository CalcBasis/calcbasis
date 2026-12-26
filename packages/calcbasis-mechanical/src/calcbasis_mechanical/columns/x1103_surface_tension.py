"""mechanical/X-1103 — surface tension of a pure liquid."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import ZERO, positive, scope_error, temperature

CALC_ID = "mechanical/X-1103"


BROCK = Source(
    title="Surface tension and the principle of corresponding states",
    publisher="J. R. Brock, R. B. Bird, AIChE Journal 1, 174-177",
    year=1955,
    license_status="method_cited",
    url="https://doi.org/10.1002/aic.690010208",
    note=("Constants checked against the documentation and the source code of the open-source library chemicals."),
)
PITZER = Source(
    title="Volumetric and thermodynamic properties of fluids: enthalpy, free energy, and entropy",
    publisher="R. F. Curl, K. S. Pitzer, Industrial & Engineering Chemistry 50, 265-274",
    year=1958,
    license_status="method_cited",
    url="https://doi.org/10.1021/ie50578a047",
    note=("Constants checked against the documentation and the source code of the open-source library chemicals."),
)


def _formula(v, ctx):
    t, tc, pc = v["temperature"] + ZERO, v["critical_temperature"], v["critical_pressure"]
    if not 0.3 * tc <= t < tc:
        raise scope_error(
            CALC_ID,
            "the temperature is not that of a liquid of this critical temperature.",
            "Stay between 0.3 and 1 of the critical temperature.",
        )
    ways = v["boiling_point"] is not None, v["acentric_factor"] is not None, v["known_surface_tension"] is not None
    if not any(ways) or (pc is None and any(ways[:2])) or ways[2] != (v["known_temperature"] is not None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the data for an estimate are not complete.",
            hint="Give critical_pressure with boiling_point or acentric_factor, or known_surface_tension with known_temperature.",
        )
    fall = (1.0 - t / tc) ** (11.0 / 9.0)
    out = {"slope": -11.0 / 9.0 / (tc - t)}
    if pc is not None:
        p = pc / 100.0
        size = p ** (2.0 / 3.0) * tc ** (1.0 / 3.0) * fall
        if ways[0]:
            x = (v["boiling_point"] + ZERO) / tc
            if not 0.4 <= x <= 0.9:
                raise scope_error(CALC_ID, "the boiling point does not fit the critical temperature.", "Check both.")
            q = 0.1196 * (1.0 + x * math.log(p / 1.01325) / (1.0 - x)) - 0.279
            if q <= 0.0:
                raise scope_error(CALC_ID, "the data give no positive surface tension.", "Check the critical pressure.")
            out["surface_tension_bb"] = size * q
        if ways[1]:
            w = v["acentric_factor"]
            out["surface_tension_pitzer"] = (
                size * (1.86 + 1.18 * w) / 19.05 * ((3.75 + 0.91 * w) / (0.291 - 0.08 * w)) ** (2.0 / 3.0)
            )
    if ways[2]:
        start = v["known_temperature"] + ZERO
        if not 0.3 * tc <= start < tc:
            raise scope_error(
                CALC_ID,
                "the measured value does not belong to a liquid below the critical point.",
                "Check its temperature.",
            )
        out["surface_tension_scaled"] = v["known_surface_tension"] * ((tc - t) / (tc - start)) ** (11.0 / 9.0)
    if t > 0.95 * tc:
        ctx.warn("near_critical", "Above 95 % of the critical temperature the estimates are rough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Surface tension of a pure liquid (Brock-Bird, Pitzer) and at another temperature",
        version="1.0.0",
        summary=(
            "Surface tension of a pure liquid against its vapour from boiling point, critical point and acentric "
            "factor, or carried over from one measured value to another temperature."
        ),
        keywords=(
            "estimate surface tension",
            "Brock-Bird equation",
            "Pitzer surface tension",
            "surface tension temperature dependence",
            "Guggenheim surface tension 11/9",
            "表面张力估算",
            "Brock-Bird 方程",
            "表面张力随温度变化",
            "纯液体表面张力",
        ),
        inputs=(
            temperature("temperature", "Temperature.", "t"),
            Param(
                "critical_temperature", "Critical temperature.", unit="K", symbol="T_c", hard_min=1.0, hard_max=5000.0
            ),
            positive("critical_pressure", "Critical pressure.", "kPa", "P_c", required=False),
            temperature(
                "boiling_point", "Normal boiling point at 101.325 kPa, for Brock and Bird.", "t_b", required=False
            ),
            Param(
                "acentric_factor",
                "Acentric factor, for Pitzer.",
                symbol="ω",
                hard_min=-0.5,
                hard_max=1.5,
                required=False,
            ),
            positive("known_surface_tension", "Measured surface tension.", "mN/m", "σ_0", required=False),
            temperature("known_temperature", "Temperature of the measured value.", "t_0", required=False),
        ),
        outputs=(
            Output("surface_tension_bb", "Surface tension after Brock and Bird.", "mN/m", "σ_B"),
            Output("surface_tension_pitzer", "Surface tension after Pitzer.", "mN/m", "σ_P"),
            Output("surface_tension_scaled", "Surface tension from the measured value.", "mN/m", "σ_S"),
            Output("slope", "Relative change of the surface tension per kelvin.", "1/K", "s_σ"),
        ),
        formulas=(
            "T_r = T/T_c, T_br = T_b/T_c, p = P_c/(1 bar)",
            "Q = 0.1196·[1 + T_br·ln(p/1.01325)/(1 − T_br)] − 0.279",
            "σ_B = p^(2/3)·T_c^(1/3)·Q·(1 − T_r)^(11/9), in mN/m",
            ("σ_P = p^(2/3)·T_c^(1/3)·(1.86 + 1.18·ω)/19.05·[(3.75 + 0.91·ω)/(0.291 − 0.08·ω)]^(2/3)·(1 − T_r)^(11/9)"),
            "σ_S = σ_0·[(T_c − T)/(T_c − T_0)]^(11/9)",
            "s_σ = −(11/9)/(T_c − T)",
        ),
        assumptions=(
            "A pure liquid in contact with its own vapour or a gas of low pressure.",
            "The surface tension falls to zero at the critical point with the power 11/9.",
        ),
        limitations=(
            (
                "The two estimates are for substances without hydrogen bonds. For water, alcohols and acids start "
                "from a measured value."
            ),
            (
                "A trace of a surfactant or of grease lowers the surface tension far more than the errors of the "
                "equations."
            ),
        ),
        sources=(
            BROCK,
            PITZER,
        ),
        related=(
            "mechanical/X-1007",
            "mechanical/X-1101",
            "mechanical/X-1104",
            "mechanical/S-4001",
        ),
        formula=_formula,
    )
)
