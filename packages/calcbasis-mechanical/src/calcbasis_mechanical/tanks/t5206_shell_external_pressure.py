"""mechanical/T-5206 — buckling of an unstiffened tank shell under vacuum and wind."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import DIAMETER, OTHER_EDITIONS, api650, courses, positive
from ._pressure import MODULUS, VACUUM, WIND, check_vacuum, stability_factor, wind_pressure

CALC_ID = "mechanical/T-5206"


def _formula(v, ctx):
    d, e, vacuum, rows = v["diameter"], v["elastic_modulus"], v["external_pressure"], v["courses"]
    check_vacuum(CALC_ID, vacuum)
    thin = min(row["thickness"] for row in rows)
    height = sum(row["height"] * (thin / row["thickness"]) ** 2.5 for row in rows)
    criterion = (d / thin) ** 0.75 * height / d * (v["yield_strength"] / e) ** 0.5
    if criterion < 0.00675 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: this small, thick shell yields before it buckles elastically ({criterion:.3g} is below 0.00675).",
            hint="Design it as a pressure vessel under external pressure, for example with mechanical/V-3013.",
        )
    psi = stability_factor(vacuum)
    shell = max(vacuum, wind_pressure(v["wind_speed"]) + 0.4 * vacuum)
    # Both conditions compare factor · pressure with the same strength.
    strength = e / (15203.0 * (height / d) * (d / thin) ** 2.5)
    demand = max(psi * shell, 3.0 * vacuum)
    ratio = demand / strength
    if ratio > 1.0 + 1e-9:
        ctx.warn("shell_buckles", "The shell is too thin without stiffening rings. Add rings or thicker plates.")
    return {
        "utilization": 100.0 * ratio,
        "allowable_vacuum": strength / 3.0,
        "allowable_combined": strength / psi,
        "shell_pressure": shell,
        "stability_factor": psi,
        "governing": 2.0 if 3.0 * vacuum >= psi * shell else 1.0,
        "transformed_height": height,
        "safe_height": thin**2.5 * e / (15203.0 * d**1.5 * demand),
        "required_thickness": 47.07 * (height * demand) ** 0.4 * d**0.6 / e**0.4,
        "elastic_criterion": criterion,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix V shell buckling under vacuum",
        version="1.0.0",
        summary=(
            "External pressure that an unstiffened storage tank shell with courses of different thickness carries without buckling, "
            "for vacuum alone and for wind with vacuum."
        ),
        keywords=(
            "tank shell vacuum buckling",
            "tank external pressure shell",
            "empty tank buckling vacuum wind",
            "Appendix V shell",
            "allowable vacuum storage tank",
            "储罐真空失稳",
            "罐壁外压稳定",
            "储罐允许真空度",
            "空罐抽瘪",
        ),
        inputs=(
            DIAMETER,
            courses(),
            VACUUM,
            WIND,
            MODULUS,
            positive("yield_strength", "Yield strength of the shell plates.", "MPa", "F_y"),
        ),
        outputs=(
            Output("utilization", "Demand over strength of the shell for the condition that decides.", "percent", "η"),
            Output("allowable_vacuum", "Highest vacuum without wind.", "kPa", "P_V"),
            Output("allowable_combined", "Highest pressure of wind with vacuum.", "kPa", "P_C"),
            Output("shell_pressure", "Total design pressure on the shell.", "kPa", "P_s"),
            Output("stability_factor", "Stability factor for wind with vacuum.", "1", "ψ"),
            Output("governing", "Condition that decides: 1 = wind with vacuum, 2 = vacuum alone.", "1", "k"),
            Output("transformed_height", "Height of the shell transformed to the thinnest course.", "m", "H_TS"),
            Output("safe_height", "Largest height without rings, for the thinnest course.", "m", "H_safe"),
            Output("required_thickness", "Thickness of the thinnest course that needs no rings.", "mm", "t_req"),
            Output("elastic_criterion", "Has to be at least 0.00675 for elastic buckling.", "1", "λ"),
        ),
        formulas=(
            "H_TS = Σ W_i·(t_s/t_i)^2.5, t_s is the thinnest course",
            "λ = (D/t_s)^0.75·(H_TS/D)·√(F_y/E) ≥ 0.00675, D and H_TS in m, t_s in mm",
            "P_0 = E/(15203·(H_TS/D)·(D/t_s)^2.5), E in MPa, P_0 in kPa; P_V = P_0/3, P_C = P_0/ψ",
            "ψ = 1 for P_e ≤ 0.25 kPa, (P_e + 0.70)/0.95 up to 0.70 kPa, P_e/0.48 ≤ 2.5 above",
            "P_s = max(P_e, 1.48·(V/190)² + 0.4·P_e), q = max(ψ·P_s, 3·P_e), η = q/P_0",
            "H_safe = t_s^2.5·E/(15203·D^1.5·q), t_req = 47.07·(H_TS·q)^0.4·D^0.6/E^0.4",
        ),
        assumptions=(
            "Ends held round by the roof and the bottom. The formulas count a factor of 0.8 for imperfections.",
            "Nominal thicknesses, unless the purchaser asks for the corroded state.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "The shell has to meet the tolerances of 7.5 of the standard.",
            "The needed thickness keeps the transformed height of the given courses; run it again with new plates.",
            "Number, place and size of stiffening rings are not calculated here.",
        ),
        sources=(
            api650("V.3.1, V.8.1 and V.8.2.1.2", "Conditions, stability factors, buckling formulas in SI units."),
        ),
        related=("mechanical/T-5201", "mechanical/T-5002", "mechanical/V-3013"),
        formula=_formula,
    )
)
