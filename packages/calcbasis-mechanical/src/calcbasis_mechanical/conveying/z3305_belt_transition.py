"""mechanical/Z-3305 — transition length between pulley and first troughed idler."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    BELT_KIND,
    BELT_WIDTH,
    MODULUS,
    RATED_TENSION,
    TROUGH_ANGLE,
    belt_code,
    interpolate,
    modulus_of,
    scope_error,
)

CALC_ID = "mechanical/Z-3305"


# extra edge tension over the rated tension, by the ratio of the tension at the transition to the rated one
EDGE_SHARE = (
    (0.05, 0.10),
    (0.1, 0.20),
    (0.2, 0.40),
    (0.3, 0.60),
    (0.6, 0.60),
    (0.7, 0.55),
    (0.8, 0.45),
    (0.9, 0.35),
    (1.0, 0.30),
)


def _formula(v, ctx):
    ratio = v["belt_tension"] / v["rated_tension"]
    if not 0.05 - 1e-12 <= ratio <= 1.0 + 1e-12:
        raise scope_error(
            CALC_ID, "the table of the code covers 5 to 100 % of the rated tension.", "Change the tension or the belt."
        )
    modulus = modulus_of(CALC_ID, v, ctx)
    depth = v["belt_width"] * math.sin(math.radians(v["trough_angle"])) / 3.0
    rise = depth if v["pulley_height"] == "in_line" else depth * 2.0 / 3.0
    allowed = interpolate(EDGE_SHARE, min(ratio, 1.0)) * v["rated_tension"]
    needed = rise / 1000.0 * math.sqrt(modulus / allowed / 2.0)
    out = {
        "transition_length": needed,
        "edge_rise": rise,
        "trough_depth": depth,
        "allowed_edge_tension": allowed,
        "tension_ratio": ratio,
    }
    if v["distance"] is not None:
        out["edge_tension"] = modulus * (rise / 1000.0 / v["distance"]) ** 2 / 2.0
        if v["distance"] < needed:
            ctx.warn("short_transition", "The distance built stretches the belt edges more than the code allows.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Transition length between pulley and first troughed idler",
        version="1.0.0",
        summary="Shortest distance from a pulley to the first fully troughed idler so that the belt edges are not overstretched and the middle does not buckle, or the edge tension for a given distance.",
        keywords=(
            "transition distance",
            "transition length",
            "trough to flat",
            "belt edge tension",
            "terminal pulley",
            "过渡段长度",
            "槽形过渡",
            "带边附加应力",
            "滚筒到第一组托辊",
            "滚筒抬高",
        ),
        inputs=(
            BELT_WIDTH,
            TROUGH_ANGLE,
            RATED_TENSION,
            BELT_KIND,
            MODULUS,
            Param(
                "belt_tension",
                "Average belt tension at the transition per width.",
                unit="kN/m",
                symbol="T_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pulley_height",
                "Pulley in line with the top of the centre roller, or raised by a third of the trough depth.",
                kind="choice",
                choices=("in_line", "raised_third"),
                required=False,
                default="in_line",
                default_reason="the longer transition",
            ),
            Param(
                "distance",
                "Distance built, for the edge tension.",
                unit="m",
                symbol="x_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("transition_length", "Shortest distance.", "m", "x"),
            Output("edge_rise", "Height that the belt edge moves.", "mm", "y"),
            Output("trough_depth", "Depth of the trough.", "mm", "h_t"),
            Output("allowed_edge_tension", "Extra edge tension allowed.", "kN/m", "ΔT"),
            Output("edge_tension", "Extra edge tension at the distance built.", "kN/m", "ΔT_b"),
            Output("tension_ratio", "Tension at the transition over the rated tension.", "1", "r_T"),
        ),
        formulas=(
            "h_t = B·sin λ/3, y = h_t or 2/3·h_t for a raised pulley",
            "ΔT = k(r_T)·T_m, r_T = T_t/T_m",
            "x = 0.707·y·√(E/ΔT), ΔT_b = E·y²/(2·x_b²)",
        ),
        assumptions=(
            "Three equal rollers.",
            "The belt edge is a straight line between pulley and idler, so its strain is y²/(2·x²).",
            "Values between two rows of the table are read along straight lines.",
        ),
        limitations=(
            "Long transitions need idlers with a smaller trough angle in between.",
            "The distance at the head must also not exceed a normal idler spacing under load.",
        ),
        sources=(
            belt_code(
                "Clause 8.8.4.4 and annex G, equations 35 to 37 and 40, table 18",
                "Read for the distance, the allowed edge tension and the typical modulus of the belts.",
            ),
        ),
        related=(
            "mechanical/Z-3301",
            "mechanical/Z-3303",
            "mechanical/Z-3001",
        ),
        formula=_formula,
    )
)
