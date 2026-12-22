"""mechanical/T-5201 — design loads of a tank with external pressure."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import OTHER_EDITIONS, api650
from ._pressure import ROOF_LOADS, VACUUM, WIND, check_vacuum, roof_pressure, stability_factor, wind_pressure

CALC_ID = "mechanical/T-5201"


def _formula(v, ctx):
    vacuum = v["external_pressure"]
    check_vacuum(CALC_ID, vacuum)
    if vacuum <= 0.25 * (1.0 + 1e-9):
        ctx.warn("basic_design", "Up to 0.25 kPa the basic rules of API 650 are enough; Appendix V is not mandatory.")
    wind = wind_pressure(v["wind_speed"])
    combined, psi = wind + 0.4 * vacuum, stability_factor(vacuum)
    shell = max(vacuum, combined)
    demands = (psi * shell, 3.0 * vacuum)
    return {
        "roof_pressure": roof_pressure(v["dead_load"], v["live_load"], v["snow_load"], vacuum),
        "shell_pressure": shell,
        "wind_pressure": wind,
        "combined_pressure": combined,
        "stability_factor": psi,
        "wind_demand": demands[0],
        "vacuum_demand": demands[1],
        "governing": 1.0 + demands.index(max(demands)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix V design external pressure",
        version="1.0.0",
        summary=(
            "Design pressures on the roof and on the shell of a storage tank under partial vacuum, together with live load, snow and "
            "wind, and the stability factors for the shell."
        ),
        keywords=(
            "tank external pressure design",
            "Appendix V vacuum loads",
            "tank vacuum and wind combination",
            "stability factor tank shell",
            "partial vacuum storage tank",
            "储罐设计外压",
            "储罐真空载荷",
            "负压储罐",
        ),
        inputs=(VACUUM, WIND, *ROOF_LOADS),
        outputs=(
            Output("roof_pressure", "Total design pressure on the roof.", "kPa", "P_r"),
            Output("shell_pressure", "Total design pressure on the shell.", "kPa", "P_s"),
            Output("wind_pressure", "Largest wind pressure.", "kPa", "W"),
            Output("combined_pressure", "Wind with 40 % of the vacuum.", "kPa", "P_W"),
            Output("stability_factor", "Stability factor for wind with vacuum.", "1", "ψ"),
            Output("wind_demand", "Pressure times stability factor for wind with vacuum.", "kPa", "q_1"),
            Output("vacuum_demand", "Pressure times stability factor for vacuum alone.", "kPa", "q_2"),
            Output(
                "governing", "Condition that decides for the shell: 1 = wind with vacuum, 2 = vacuum alone.", "1", "k"
            ),
        ),
        formulas=(
            "P_r = max(D_L + X + 0.4·P_e, D_L + P_e + 0.4·X), X = max(L_r, S)",
            "W = 1.48 kPa·(V/190)², V in km/h, P_W = W + 0.4·P_e, P_s = max(P_e, P_W)",
            "ψ = 1 for P_e ≤ 0.25 kPa, (P_e + 0.70)/0.95 up to 0.70 kPa, P_e/0.48 ≤ 2.5 above",
            "q_1 = ψ·P_s, q_2 = 3·P_e, the larger one decides",
        ),
        assumptions=("Uniform pressure on a flat-bottom tank. The vacuum is a normal state of operation.",),
        limitations=(
            OTHER_EDITIONS,
            "From 0.25 kPa to 6.9 kPa of external pressure.",
            "The unbalanced snow load of the basic design has to be checked on its own.",
        ),
        sources=(
            api650(
                "V.1, V.3.1, V.7 and V.8.1", "Range, design pressures of roof and shell, stability factors in SI units."
            ),
        ),
        related=("mechanical/T-5204", "mechanical/T-5206", "mechanical/T-5205"),
        formula=_formula,
    )
)
