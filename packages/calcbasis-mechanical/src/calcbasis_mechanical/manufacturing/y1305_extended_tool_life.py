"""mechanical/Y-1305 — tool life after a change of speed, feed and depth."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_LIFE

CALC_ID = "mechanical/Y-1305"


def _formula(v, ctx):
    x, y, z = v["speed_exponent"], v["feed_exponent"], v["depth_exponent"]
    speed, feed, depth = (v["known_" + k] / v["new_" + k] for k in ("speed", "feed", "depth"))
    if not x >= y >= z:
        ctx.warn("unusual_exponents", "Usually speed acts most on the life and depth least (x > y > z).")
    rest = feed**y * depth**z
    ratio = speed**x * rest
    removal = 1.0 / (speed * feed * depth)
    return {
        "tool_life": v["known_life"] * ratio,
        "life_ratio": ratio,
        "removal_ratio": removal,
        "volume_ratio": removal * ratio,
        "speed_for_same_life": v["known_speed"] * rest ** (1.0 / x),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tool life after a change of speed, feed and depth",
        version="1.0.0",
        summary="Tool life after a change of cutting speed, feed and depth of cut from one known life and the three exponents of the extended Taylor equation, with the volume removed per edge and the speed that keeps the old life.",
        keywords=(
            "extended Taylor equation",
            "tool life feed depth",
            "modified Taylor",
            "volume per edge",
            "扩展泰勒公式",
            "进给对刀具寿命",
            "切深对刀具寿命",
            "刀具耐用度",
        ),
        inputs=(
            Param("known_life", "Known tool life.", unit="min", symbol="T_1", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "known_speed",
                "Cutting speed of the known life.",
                unit="m/min",
                symbol="v_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "known_feed", "Feed of the known life.", unit="mm", symbol="f_1", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "known_depth",
                "Depth of cut of the known life.",
                unit="mm",
                symbol="a_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("new_speed", "New cutting speed.", unit="m/min", symbol="v_2", hard_min=0.0, hard_min_exclusive=True),
            Param("new_feed", "New feed.", unit="mm", symbol="f_2", hard_min=0.0, hard_min_exclusive=True),
            Param("new_depth", "New depth of cut.", unit="mm", symbol="a_2", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "speed_exponent",
                "Exponent of the speed; the reciprocal of n in Taylor's equation.",
                symbol="x",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param("feed_exponent", "Exponent of the feed.", symbol="y", hard_min=0.0, hard_max=50.0),
            Param("depth_exponent", "Exponent of the depth.", symbol="z", hard_min=0.0, hard_max=50.0),
        ),
        outputs=(
            Output("tool_life", "New tool life.", "min", "T_2"),
            Output("life_ratio", "New life over the known one.", "1", "r_T"),
            Output("removal_ratio", "New removal rate over the old one.", "1", "r_Q"),
            Output("volume_ratio", "New volume removed per edge over the old one.", "1", "r_V"),
            Output(
                "speed_for_same_life",
                "Cutting speed that keeps the known life with the new feed and depth.",
                "m/min",
                "v_s",
            ),
        ),
        formulas=(
            "T = C_T/(v_c^x·f^y·a_p^z)",
            "r_T = T_2/T_1 = (v_1/v_2)^x·(f_1/f_2)^y·(a_1/a_2)^z",
            "r_Q = v_2·f_2·a_2/(v_1·f_1·a_1), r_V = r_Q·r_T",
            "v_s = v_1·[(f_1/f_2)^y·(a_1/a_2)^z]^(1/x)",
        ),
        assumptions=("Tool, material, coolant and wear limit stay the same.",),
        limitations=(
            "The exponents must come from tests or from the tool maker; no values are assumed here.",
            "Far from the known point the power law may fail, for example when the edge breaks instead of wearing.",
        ),
        sources=(NPTEL_LIFE,),
        related=(
            "mechanical/Y-1304",
            "mechanical/Y-1401",
            "mechanical/Y-1003",
        ),
        formula=_formula,
    )
)
