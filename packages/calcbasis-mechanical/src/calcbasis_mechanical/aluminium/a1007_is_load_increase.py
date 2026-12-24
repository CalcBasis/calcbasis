"""mechanical/A-1007 — higher permissible stress under wind, earthquake and erection (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, load, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-1007"
FACTORS = {"normal": 1.0, "wind_or_seismic": 1.25, "erection": 1.15, "erection_with_wind": 1.25}


def _formula(v, ctx):
    factor = FACTORS[v["situation"]]
    if v["mainly_wind_or_fatigue"] == "yes" and factor > 1.0:
        factor = 1.0
        ctx.warn(
            "no_increase", "No increase applies when wind governs the design of the structure or when fatigue matters."
        )
    raised = factor * v["permissible_stress"]
    out = {"increase_factor": factor, "increased_stress": raised}
    if v["stress_total"] is not None:
        out["utilization_total"] = out["utilization"] = v["stress_total"] / raised
    if v["stress_other"] is not None:
        out["utilization_other"] = v["stress_other"] / v["permissible_stress"]
        out["utilization"] = max(out["utilization_other"], out.get("utilization", 0.0))
    elif factor > 1.0 and v["stress_total"] is not None:
        ctx.warn(
            "second_check", "Check the stress without these short loads against the normal permissible stress too."
        )
    if out.get("utilization", 0.0) > 1.0 + EPS:
        ctx.warn("limit_exceeded", "The stress is above the permissible value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Permissible stress of aluminium under wind, earthquake or erection loads (IS 8147)",
        version="1.0.0",
        summary=(
            "Increase of the permissible stresses of aluminium structures for wind, earthquake and erection "
            "loads, by the Indian code IS 8147."
        ),
        keywords=(
            "IS 8147 increase permissible stress wind",
            "25 percent overstress wind seismic aluminium",
            "erection stress aluminium 15 percent",
            "铝合金 印标 许用应力 提高 风荷载",
            "铝合金 IS 8147 安装 地震 许用应力",
        ),
        inputs=(
            choice(
                "situation",
                (
                    "Loads in the check: normal (dead and live load), wind_or_seismic, erection (no wind) or "
                    "erection_with_wind (also for earthquake)."
                ),
                "normal",
                "wind_or_seismic",
                "erection",
                "erection_with_wind",
            ),
            positive("permissible_stress", "Normal permissible stress.", "MPa", "p"),
            load("stress_total", "Stress from all loads of this situation.", "MPa", "f", required=False),
            load("stress_other", "Stress without wind, earthquake and erection loads.", "MPa", "f_0", required=False),
            choice(
                "mainly_wind_or_fatigue",
                "yes if the structure is designed mainly for wind, or if fatigue matters.",
                "no",
                "yes",
                default="no",
                default_reason="Common buildings carry mostly dead and live load.",
            ),
        ),
        outputs=(
            Output("increased_stress", "Permissible stress in this situation.", "MPa", "p_inc"),
            Output("increase_factor", "Factor on the permissible stress.", "1", "k"),
            Output("utilization", "Larger of the two checks; at most 1.", "1", "U"),
            Output("utilization_total", "All loads against the increased stress.", "1", "U_1"),
            Output("utilization_other", "Lasting loads against the normal stress.", "1", "U_2"),
        ),
        formulas=(
            "p_inc = k·p",
            "normal: k = 1; wind or seismic: k = 1.25",
            "erection: k = 1.15; erection with wind or seismic: k = 1.25",
            "U = max(f/p_inc, f_0/p)",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            IS_NOTE,
            (
                "Members, bolts, rivets and welds must never be weaker than they need to be without the short "
                "loads: enter stress_other."
            ),
        ),
        sources=(is8147("7.4.6", "Increase in permissible stresses."),),
        related=(
            "mechanical/A-1113",
            "mechanical/A-4301",
            "mechanical/A-1006",
        ),
        formula=_formula,
    )
)
