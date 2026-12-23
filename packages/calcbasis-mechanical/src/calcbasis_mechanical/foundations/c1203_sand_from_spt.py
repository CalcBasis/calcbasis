"""mechanical/C-1203 — Friction angle and relative density of sand from blow counts."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import gec5, gec12, positive

CALC_ID = "mechanical/C-1203"
ATMOSPHERE = 101.325
COUNTS = (0.0, 4.0, 10.0, 30.0, 50.0)
LOW, HIGH = (25.0, 27.0, 30.0, 35.0, 38.0), (30.0, 32.0, 35.0, 40.0, 43.0)
DENSITY = (0.0, 20.0, 40.0, 60.0, 80.0)
MEYERHOF = (30.0, 35.0, 40.0, 45.0)
CHANGE = {"clean": 0.0, "clayey": -5.0, "gravelly": 5.0}


def _between(n, xs, ys):
    """Straight lines between the points of a table, held at its ends."""
    if n <= xs[0]:
        return ys[0]
    for x0, x1, y0, y1 in zip(xs, xs[1:], ys, ys[1:], strict=False):
        if n <= x1:
            return y0 + (y1 - y0) * (n - x0) / (x1 - x0)
    return ys[-1]


def _formula(v, ctx):
    n60, stress = v["energy_count"], v["overburden"]
    if v["fine_saturated"] == "yes" and n60 > 15.0:
        n60 = 15.0 + (n60 - 15.0) / 2.0
    n1 = min(math.sqrt(ATMOSPHERE / stress), 2.0) * n60
    result = {
        "friction_low": _between(n1, COUNTS, LOW),
        "friction_high": _between(n1, COUNTS, HIGH),
        "friction_hatanaka": math.sqrt(15.4 * n1) + 20.0,
        "friction_schmertmann": math.degrees(math.atan((n60 / (12.2 + 20.3 * stress / ATMOSPHERE)) ** 0.34)),
        "relative_density": _between(n60, COUNTS, DENSITY),
        "corrected_count": n1,
        "used_count": n60,
    }
    if n60 >= 4.0:
        result["friction_meyerhof"] = _between(n60, COUNTS[1:], MEYERHOF) + CHANGE[v["soil"]]
    else:
        ctx.warn("very_loose", "Below 4 blows the table of Meyerhof only says that the angle is under 30 degrees.")
    if max(n60, n1) > 50.0:
        ctx.warn("above_table", "The tables end at 50 blows; their last value is used.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Friction angle and relative density of sand from blow counts",
        version="1.0.0",
        summary="Friction angle of sand after four published relations, and its relative density, from the blow count of the standard penetration test.",
        keywords=(
            "friction angle",
            "relative density",
            "SPT correlation",
            "Hatanaka Uchida",
            "Schmertmann",
            "Meyerhof",
            "内摩擦角",
            "相对密度",
            "标准贯入",
            "砂土",
            "FHWA",
        ),
        inputs=(
            positive("energy_count", "Blow count for 60 % hammer energy, from mechanical/C-1202.", "1", "N_60"),
            positive(
                "overburden", "Effective stress from the weight of the soil at the depth of the test.", "kPa", "σ'_v"
            ),
            Param(
                "soil",
                "Kind of sand; it changes the angle after Meyerhof by 5 degrees.",
                kind="choice",
                choices=("clean", "clayey", "gravelly"),
                default="clean",
                default_reason="the relations come from clean sand",
            ),
            Param(
                "fine_saturated",
                "Very fine or silty sand below the water table. Counts above 15 are then halved above 15.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="sand that drains quickly",
            ),
        ),
        outputs=(
            Output("friction_low", "Friction angle, lower value of the AASHTO table.", "deg", "φ_1"),
            Output("friction_high", "Friction angle, upper value of the AASHTO table.", "deg", "φ_2"),
            Output("friction_meyerhof", "Friction angle after Meyerhof (1956).", "deg", "φ_M"),
            Output("friction_hatanaka", "Friction angle after Hatanaka and Uchida (1996).", "deg", "φ_H"),
            Output("friction_schmertmann", "Friction angle after Schmertmann (1975).", "deg", "φ_S"),
            Output("relative_density", "Relative density after Meyerhof (1956).", "percent", "D_r"),
            Output("corrected_count", "Blow count for one atmosphere.", "1", "N_160"),
            Output("used_count", "Blow count after the correction for fine wet sand.", "1", "N_u"),
        ),
        formulas=(
            "N_u = 15 + (N_60 − 15)/2 above 15 in fine wet sand, otherwise N_60",
            "N_160 = N_u·√(p_a/σ'_v), factor up to 2",
            "φ_1, φ_2: AASHTO table with N_160",
            "φ_M, D_r: Meyerhof table with N_u, φ_M − 5° clayey, + 5° gravelly",
            "φ_H = √(15.4·N_160) + 20°",
            "φ_S = atan([N_u/(12.2 + 20.3·σ'_v/p_a)]^0.34)",
        ),
        assumptions=(
            "Between the rows of the tables the values follow straight lines.",
            "The tables of Meyerhof do not say which hammer they were made with; N_60 is used here.",
        ),
        limitations=(
            SCOPE,
            "For sand. Not for clay or silt, and not reliable in gravel.",
            "The relations differ by five degrees and more. For a design take a low value or test the soil in the laboratory.",
            "At depths of less than 2 m the relation of Schmertmann is on the safe side.",
        ),
        sources=(
            gec5(
                "5.6.6, Table 34, equations 72 and 73",
                "Relations of Meyerhof, Hatanaka and Uchida, and Schmertmann. The root in equation 72 is printed clearly in equation A-32.",
            ),
            gec12("5.2.3.2, Table 5-5", "AASHTO table of friction angles for N1,60."),
        ),
        related=(
            "mechanical/C-1202",
            "mechanical/C-2201",
            "mechanical/C-1103",
        ),
        formula=_formula,
    )
)
