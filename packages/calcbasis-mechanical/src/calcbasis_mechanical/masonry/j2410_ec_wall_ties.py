"""mechanical/J-2410 — number of wall ties in a cavity or veneer wall (Eurocode 6)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC_SCOPE, en1996

CALC_ID = "mechanical/J-2410"


def _formula(v, ctx):
    resistance = v["tie_strength"] / v["tie_factor"]
    load = v["load"] / resistance
    ties = max(load, v["least_ties"])
    out = {
        "ties": ties,
        "total": float(math.ceil(ties * v["area"] - 1e-9)),
        "for_load": load,
        "tie_force": v["load"] / ties,
        "tie_resistance": resistance,
    }
    if v["row_spacing"] is not None:
        out["row_distance"] = 1e6 / (ties * v["row_spacing"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Number of wall ties in a cavity or veneer wall (Eurocode 6)",
        version="1.0.0",
        summary="Ties for each square metre that carry the wind from one leaf to the other, their number in a wall and their spacing.",
        keywords=(
            "wall ties",
            "cavity wall ties",
            "veneer",
            "ties per square metre",
            "tie spacing",
            "拉结件",
            "拉结件数量",
            "空心墙",
            "饰面墙",
            "夹心墙拉结",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "load",
                "Design wind load that the ties pass on. For a veneer all the wind on it.",
                unit="kPa",
                symbol="W_Ed",
                hard_min=0.0,
            ),
            Param(
                "tie_strength",
                "Declared strength of one tie, in tension or compression, whichever is less.",
                unit="kN",
                symbol="F_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tie_factor",
                "Partial factor of the ties. EN 1996-1-1 recommends 1.7 to 2.7, by class of the workmanship.",
                symbol="γ_M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "least_ties",
                "Least number of ties for each square metre.",
                unit="1/m**2",
                symbol="n_min",
                required=False,
                default=2.0,
                default_reason="the value that EN 1996-1-1 recommends",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area",
                "Area of the wall for the total number.",
                unit="m**2",
                symbol="A",
                required=False,
                default=1.0,
                default_reason="number for one square metre",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "row_spacing",
                "Height between two rows of ties, for the distance in the row.",
                unit="mm",
                symbol="s_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("ties", "Ties needed for each square metre.", "1/m**2", "n_t"),
            Output("total", "Ties for the area, rounded up.", "1", "n_A"),
            Output("for_load", "Ties for each square metre from the load alone.", "1/m**2", "n_W"),
            Output("tie_force", "Design force in one tie at that number.", "kN", "F_Ed"),
            Output("tie_resistance", "Design strength of one tie.", "kN", "F_d"),
            Output("row_distance", "Largest distance of the ties in a row.", "mm", "s_h"),
        ),
        formulas=(
            "F_d = F_k/γ_M",
            "n_t = max(W_Ed/F_d, n_min)",
            "F_Ed = W_Ed/n_t",
            "s_h = 1/(n_t·s_v)",
        ),
        assumptions=(
            "Every tie carries the same force; the ties are spread evenly.",
            "The declared strength holds for the width of the cavity and the mortar of the wall.",
        ),
        limitations=(
            EC_SCOPE,
            "Edges, openings and movement joints need more ties; the number there is not in the result.",
            "The movement of the two leaves against each other also bends the ties and is not checked.",
        ),
        sources=(en1996("6.5, 8.5.2.2, 8.5.2.3", "Equation 6.20 and the least number of ties."),),
        related=(
            "mechanical/J-1404",
            "mechanical/J-2404",
            "mechanical/J-2401",
        ),
        formula=_formula,
    )
)
