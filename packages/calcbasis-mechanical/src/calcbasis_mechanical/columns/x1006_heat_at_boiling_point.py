"""mechanical/X-1006 — heat of vaporization at the boiling point."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import R_GAS, ZERO, positive, scope_error, temperature

CALC_ID = "mechanical/X-1006"


RIEDEL = Source(
    title="Eine neue universelle Dampfdruckformel",
    publisher="L. Riedel, Chemie Ingenieur Technik 26, 83-89",
    year=1954,
    license_status="method_cited",
    url="https://doi.org/10.1002/cite.330260206",
    note=("Constants checked against the documentation and the source code of the open-source library chemicals."),
)
CHEN = Source(
    title="Generalized correlation for latent heat of vaporization",
    publisher="N. H. Chen, Journal of Chemical & Engineering Data 10, 207-210",
    year=1965,
    license_status="method_cited",
    url="https://doi.org/10.1021/je60025a047",
    note=("Constants checked against the documentation and the source code of the open-source library chemicals."),
)
VETERE = Source(
    title="Methods to predict the vaporization enthalpies at the normal boiling temperature of pure compounds revisited",
    publisher="A. Vetere, Fluid Phase Equilibria 106, 1-10",
    year=1995,
    license_status="method_cited",
    url="https://doi.org/10.1016/0378-3812(94)02627-D",
    note=("Constants checked against the documentation and the source code of the open-source library chemicals."),
)


def _formula(v, ctx):
    tb, tc, p = v["boiling_point"] + ZERO, v["critical_temperature"], v["critical_pressure"] / 100.0
    x = tb / tc
    if not 0.4 <= x <= 0.85 or p <= 5.0:
        raise scope_error(
            CALC_ID,
            f"a boiling point at {x:.3g} of the critical temperature does not fit an ordinary liquid.",
            "Check boiling point, critical temperature and critical pressure.",
        )
    tau, log, unit = 1.0 - x, math.log(p), R_GAS * tb / 1000.0
    power = tau**0.38
    three = (
        1.093 * unit * (log - 1.013) / (0.93 - x),
        unit * (3.978 * x - 3.958 + 1.555 * log) / (1.07 - x),
        unit * power * (log - 0.513 + 0.5066 / (p * x * x)) / (tau + (1.0 - power) * math.log(x)),
    )
    if min(three) <= 0.0:
        raise scope_error(CALC_ID, "the data give no positive heat of vaporization.", "Check the critical pressure.")
    mean = sum(three) / 3.0
    spread = 100.0 * (max(three) - min(three)) / mean
    if spread > 5.0:
        ctx.warn("spread", "The equations differ by more than 5 %: check the data or look for a measured value.")
    out = {
        "heat_riedel": three[0],
        "heat_chen": three[1],
        "heat_vetere": three[2],
        "mean_heat": mean,
        "spread": spread,
        "reduced_boiling_point": x,
    }
    if v["molar_mass"] is not None:
        out["specific_heat_of_vaporization"] = 1000.0 * mean / v["molar_mass"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat of vaporization at the normal boiling point (Riedel, Chen, Vetere)",
        version="1.0.0",
        summary=(
            "Heat of vaporization of a pure liquid at its normal boiling point from boiling point and critical "
            "point alone, by three equations side by side."
        ),
        keywords=(
            "Riedel equation heat of vaporization",
            "Chen equation",
            "Vetere equation",
            "estimate latent heat from critical constants",
            "enthalpy of vaporization at boiling point",
            "汽化潜热估算",
            "Riedel 方程",
            "Chen 方程 汽化热",
            "Vetere 方程",
            "正常沸点汽化焓",
        ),
        inputs=(
            temperature("boiling_point", "Normal boiling point at 101.325 kPa.", "t_b"),
            Param(
                "critical_temperature", "Critical temperature.", unit="K", symbol="T_c", hard_min=1.0, hard_max=5000.0
            ),
            positive("critical_pressure", "Critical pressure.", "kPa", "P_c"),
            positive("molar_mass", "Molar mass, for the heat per kilogram.", "g/mol", "M", required=False),
        ),
        outputs=(
            Output("heat_riedel", "Heat of vaporization after Riedel.", "kJ/mol", "h_R"),
            Output("heat_chen", "Heat of vaporization after Chen.", "kJ/mol", "h_C"),
            Output("heat_vetere", "Heat of vaporization after Vetere.", "kJ/mol", "h_V"),
            Output("mean_heat", "Mean of the three.", "kJ/mol", "h_m"),
            Output("spread", "Largest less smallest value, over the mean.", "%", "δ_h"),
            Output("specific_heat_of_vaporization", "Mean per kilogram.", "kJ/kg", "h_s"),
            Output("reduced_boiling_point", "Boiling point over critical temperature.", "1", "T_br"),
        ),
        formulas=(
            "T_br = T_b/T_c, τ = 1 − T_br, p = P_c/(1 bar)",
            "h_R = 1.093·R·T_b·(ln p − 1.013)/(0.93 − T_br)",
            "h_C = R·T_b·(3.978·T_br − 3.958 + 1.555·ln p)/(1.07 − T_br)",
            "h_V = R·T_b·τ^0.38·[ln p − 0.513 + 0.5066/(p·T_br^2)]/[τ + (1 − τ^0.38)·ln T_br]",
            "h_m = (h_R + h_C + h_V)/3",
            "δ_h = 100·(max h − min h)/h_m",
            "h_s = h_m/M",
        ),
        assumptions=(
            "The boiling point is the one at 101.325 kPa.",
            "The fluid constant of the Vetere equation is 1, its value for substances in general.",
        ),
        limitations=(
            (
                "An estimate, usually within a few percent for substances that do not associate. Acids that pair up "
                "in the vapour are far off."
            ),
            "For another temperature go on with mechanical/X-1005. A measured value is always better.",
        ),
        sources=(
            RIEDEL,
            CHEN,
            VETERE,
        ),
        related=(
            "mechanical/X-1003",
            "mechanical/X-1005",
            "mechanical/X-1007",
            "mechanical/X-7001",
        ),
        formula=_formula,
    )
)
