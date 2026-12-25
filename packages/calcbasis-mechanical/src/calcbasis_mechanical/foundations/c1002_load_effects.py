"""mechanical/C-1002 — Load combinations for the design of a footing (GB 50007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..loads._gb_live_sources import gb55001
from ._gb import SCOPE, gb50007, gb55003, positive

CALC_ID = "mechanical/C-1002"


def _total(v, rows, lead, values):
    """Load and moment: permanent part, leading action in full, others times values, with partial factors."""
    dead, live = v["permanent_factor"], v["variable_factor"]
    out = []
    for key, fixed in (("load", v["permanent_load"]), ("moment", v["permanent_moment"])):
        moving = [r[key] * (1.0 if i == lead else r[values]) for i, r in enumerate(rows)]
        out.append((fixed + sum(moving), dead * fixed + live * sum(moving)))
    return out


def _formula(v, ctx):
    rows = v["variable_actions"]
    pushing = [r for r in rows if r["load"] > 0.0]
    lead = max(
        range(len(pushing)), key=lambda i: (1.0 - pushing[i]["combination_factor"]) * pushing[i]["load"], default=None
    )
    (n1, d1), (m1, e1) = _total(v, pushing, lead, "combination_factor")
    best = None
    for sign in (1.0, -1.0):
        turning = [r for r in rows if sign * r["moment"] > 0.0]
        first = max(
            range(len(turning)),
            key=lambda i: (1.0 - turning[i]["combination_factor"]) * abs(turning[i]["moment"]),
            default=None,
        )
        (n2, d2), (m2, e2) = _total(v, turning, first, "combination_factor")
        if best is None or sign * m2 > abs(best[1]) * (1.0 + 1e-12):
            best = (n2, m2, d2, e2)
    n2, m2, d2, e2 = best
    if n2 <= 0.0:
        ctx.warn(
            "uplift",
            "In the case with the largest moment the footing is pulled up. Check the uplift, for example with mechanical/C-2407.",
        )
    (nq, _), (mq, _) = _total(v, pushing, None, "quasi_permanent_factor")
    if any(r["quasi_permanent_factor"] > r["combination_factor"] for r in rows):
        ctx.warn(
            "factors_swapped",
            "A quasi-permanent factor is larger than the combination factor of the same action. Check the two columns.",
        )
    result = {
        "standard_load": n1,
        "standard_moment": m1,
        "moment_case_load": n2,
        "moment_case_moment": m2,
        "settlement_load": nq,
        "settlement_moment": mq,
        "design_load": d1,
        "design_moment": e1,
        "design_moment_case_load": d2,
        "design_moment_case_moment": e2,
        "simple_design_load": 1.35 * n1,
        "load_ratio": d1 / n1,
    }
    if n2 > 0.0:
        result["eccentricity"] = abs(m2) / n2
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Load combinations for the design of a footing (GB 50007)",
        version="1.0.0",
        summary="Loads and moments on a footing for the bearing capacity, the settlement, the stability and the strength of the concrete, each from the combination that GB 50007-2011, 3.0.5 and 3.0.6 ask for.",
        keywords=(
            "load combination",
            "load combination for bearing capacity and settlement",
            "footing design loads",
            "characteristic combination",
            "quasi-permanent combination",
            "fundamental combination",
            "荷载效应组合",
            "标准组合",
            "准永久组合",
            "基本组合",
            "地基基础设计",
            "沉降用什么组合",
            "GB 50007",
        ),
        inputs=(
            positive("permanent_load", "Load at the top of the footing from the weight of the structure.", "kN", "N_G"),
            Param(
                "permanent_moment",
                "Moment at the base from permanent loads. The sign gives the direction.",
                unit="kN*m",
                symbol="M_G",
                default=0.0,
                default_reason="the permanent loads act through the centre",
            ),
            Param(
                "variable_actions",
                "Variable actions, one row for each: floor load, roof or snow, wind, crane.",
                kind="table",
                fields=(
                    Param("load", "Load of the action; negative when it pulls up.", unit="kN", symbol="N_i"),
                    Param(
                        "moment",
                        "Moment at the base from the action.",
                        unit="kN*m",
                        symbol="M_i",
                        default=0.0,
                        default_reason="the action brings no moment",
                    ),
                    Param(
                        "combination_factor",
                        "Factor for the combination value, for example 0.7 for floors and 0.6 for wind.",
                        unit="1",
                        symbol="ψ_ci",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                    Param(
                        "quasi_permanent_factor",
                        "Factor for the quasi-permanent value. Zero for wind and earthquake.",
                        unit="1",
                        symbol="ψ_qi",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                ),
                min_rows=1,
                max_rows=10,
            ),
            Param(
                "permanent_factor",
                "Partial factor of permanent loads in the strength check.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="least value of GB 55001-2021 for an unfavourable load",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "variable_factor",
                "Partial factor of variable loads in the strength check.",
                unit="1",
                symbol="γ_Q",
                default=1.5,
                default_reason="least value of GB 55001-2021",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("standard_load", "Largest load for the bearing capacity, standard combination.", "kN", "N_k"),
            Output("standard_moment", "Moment with it.", "kN*m", "M_k"),
            Output("moment_case_load", "Load that goes with the largest moment, standard combination.", "kN", "N_k2"),
            Output("moment_case_moment", "Largest moment, standard combination.", "kN*m", "M_k2"),
            Output(
                "eccentricity",
                "Eccentricity in the case with the largest moment, without the weight of the footing.",
                "m",
                "e_k",
            ),
            Output("settlement_load", "Load for the settlement, quasi-permanent combination.", "kN", "N_q"),
            Output("settlement_moment", "Moment with it.", "kN*m", "M_q"),
            Output("design_load", "Largest load for the strength of the footing, basic combination.", "kN", "N_d"),
            Output("design_moment", "Moment with it.", "kN*m", "M_d"),
            Output("design_moment_case_load", "Load that goes with the largest design moment.", "kN", "N_d2"),
            Output("design_moment_case_moment", "Largest design moment.", "kN*m", "M_d2"),
            Output(
                "simple_design_load",
                "Design load by the simple rule for structures whose own weight governs.",
                "kN",
                "N_s",
            ),
            Output("load_ratio", "Design load over standard load.", "1", "k_d"),
        ),
        formulas=(
            "N_k = N_G + N_1 + Σ ψ_ci·N_i, M_k likewise; action 1 leads",
            "N_q = N_G + Σ ψ_qi·N_i, M_q likewise",
            "N_d = γ_G·N_G + γ_Q·(N_1 + Σ ψ_ci·N_i), M_d likewise",
            "N_k2, M_k2, N_d2, M_d2: only actions that turn the same way, the worst one leads",
            "e_k = |M_k2|/N_k2",
            "N_s = 1.35·N_k, k_d = N_d/N_k",
        ),
        assumptions=(
            "Every variable action may be absent, so an action that relieves is left out.",
            "All moments act about the same axis of the base.",
        ),
        limitations=(
            SCOPE,
            "Bearing capacity: standard combination. Settlement: quasi-permanent, without wind and earthquake. Height and bars of the footing: basic combination. Crack width: standard combination.",
            "Slope stability, sliding, overturning and uplift use the basic combination with all partial factors 1.0; that equals the standard combination here.",
            "A permanent load that helps against tipping counts with the factor 1.0, not with γ_G.",
            "The weight of the footing and the soil on it is not included; add it for the soil pressure, see mechanical/C-1005.",
            "Earthquake combinations need their own factors. The factor of importance is at least 1.0 and is not applied.",
        ),
        sources=(
            gb50007("3.0.5 and 3.0.6", "Which combination belongs to which check."),
            gb55003("2.2.2", "Mandatory rules that replace 3.0.5."),
            gb55001("3.1.13", "Least partial factors 1.3 and 1.5."),
        ),
        related=(
            "mechanical/C-1003",
            "mechanical/C-1005",
            "mechanical/G-1005",
            "mechanical/C-2001",
        ),
        formula=_formula,
    )
)
