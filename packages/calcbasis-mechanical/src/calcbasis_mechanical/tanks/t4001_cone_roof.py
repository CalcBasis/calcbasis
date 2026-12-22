"""mechanical/T-4001 — self-supporting cone roof of a storage tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, OTHER_EDITIONS
from ._roof import LOADS, OUTPUTS, solve, source

CALC_ID = "mechanical/T-4001"


def _formula(v, ctx):
    slope = v["roof_slope"]
    if not 9.5 - 1e-9 <= slope <= 37.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: API 650 allows self-supporting cone roofs with a slope of 9.5° to 37°, not {slope:g}°.",
            hint="A flatter roof needs rafters; for a rounder one see mechanical/T-4002.",
        )
    angle, d = math.radians(slope), v["diameter"]
    factors = (d / (4.8 * math.sin(angle)), d / (5.5 * math.sin(angle)))
    result = solve(CALC_ID, v, ctx, factors, 1.0 / math.cos(angle), 1.0 if slope <= 10.0 else 1.5, angle)
    result["roof_rise"] = d / 2.0 * math.tan(angle)
    result["roof_area"] = math.pi * d**2 / (4.0 * math.cos(angle))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 self-supporting cone roof",
        version="1.0.0",
        summary=(
            "Plate thickness of a cone roof that stands on the shell alone, for live load, balanced and unbalanced snow and vacuum, "
            "and the area needed at the roof-to-shell joint."
        ),
        keywords=(
            "self-supporting cone roof",
            "cone roof thickness",
            "tank roof plate",
            "roof-to-shell joint area",
            "tank roof snow load",
            "自支承锥顶",
            "锥顶厚度",
            "罐顶板厚度",
            "罐顶雪载",
        ),
        inputs=(DIAMETER, Param("roof_slope", "Slope of the cone to the horizontal.", unit="deg", symbol="θ"), *LOADS),
        outputs=(
            *OUTPUTS,
            Output("roof_rise", "Height of the cone.", "m", "h"),
            Output("roof_area", "Area of the roof plates.", "m**2", "A_r"),
        ),
        formulas=(
            "t_T = D/(4.8·sin θ)·√(T/2.2) + CA, t_U = D/(5.5·sin θ)·√(U/2.2) + CA, D in m, T and U in kPa, t in mm",
            "t_req = max(t_T, t_U, 5 mm), thickness without CA at most 13 mm",
            "T = max(D_L + X + 0.4·P_e, D_L + P_e + 0.4·X), X = max(L_r, S_b)",
            "U = max(D_L + S_u + 0.4·P_e, D_L + P_e + 0.4·S_u), S_u = 1.5·S_b, or S_b for θ ≤ 10°",
            "D_L = D_a + D_p, D_p = ρ·g·t/cos θ with t = t_n, or t_req if t_n is not given",
            "A_req = max(T, U)·D²/(8·F_a·tan θ)",
            "h = D·tan θ/2, A_r = π·D²/(4·cos θ), η = t_req/t_n",
        ),
        assumptions=(
            "Smooth unstiffened plates, carried only by the shell.",
            "All loads act on the plan area of the roof.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "The area that takes part at the joint has to be found with Figure F-2 of the standard.",
            "Point loads, wind uplift and internal pressure are not included.",
        ),
        sources=(source("5.10.5", "Limits of the slope, plate thickness in SI units"),),
        related=("mechanical/T-4002", "mechanical/T-2003", "mechanical/T-1004"),
        formula=_formula,
    )
)
