"""mechanical/J-3702 — thrust of flat and segmental brick arches over openings."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import wrong

CALC_ID = "mechanical/J-3702"


def _formula(v, ctx):
    span, depth, width = v["span"], v["depth"], v["width"]
    if v["rise"] > 500.0 * span:
        raise wrong(CALC_ID, "the rise is above half the span.", "Check rise and span; for high arches use J-3701.")
    lever = v["rise"] + depth / 3.0
    thrust = v["load"] * span**2 / (8.0 * lever / 1000.0)
    reaction = v["load"] * span / 2.0
    down = v["pier_load"] + reaction
    out = {
        "thrust": thrust,
        "reaction": reaction,
        "crown_stress": 2000.0 * thrust / (width * depth),
        "springing_force": math.hypot(thrust, reaction),
        "lever_arm": lever,
    }
    away = 0.0
    if v["opposite_arch"] == "no":
        away = thrust * v["pier_height"] / down
        out["overturning_safety"] = v["pier_length"] / (2.0 * away)
        out["sliding_safety"] = v["friction"] * down / thrust
        if out["sliding_safety"] < 1.5:
            ctx.warn("slides", "The joint at the springing has less than 1.5 against sliding. Load the pier or tie it.")
        if out["overturning_safety"] < 1.5:
            ctx.warn("overturns", "The pier has less than 1.5 against overturning. Make it longer or tie the arch.")
    out["pier_eccentricity"] = away
    if away < v["pier_length"] / 2.0:
        if away <= v["pier_length"] / 6.0:
            peak = down / v["pier_length"] * (1.0 + 6.0 * away / v["pier_length"])
        else:
            peak = 2.0 * down / (3.0 * (v["pier_length"] / 2.0 - away))
        out["pier_stress"] = peak / width
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thrust of flat and segmental brick arches over openings",
        version="1.0.0",
        summary="Thrust and stress of a flat or segmental arch over an opening, and the overturning, sliding and bearing of the pier beside it.",
        keywords=(
            "flat arch",
            "jack arch",
            "segmental arch",
            "arch thrust",
            "abutment",
            "pier overturning",
            "砖平拱",
            "弧拱",
            "拱推力",
            "支座",
            "墙垛抗倾覆",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param("span", "Clear span of the arch.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "depth",
                "Depth of the arch ring, or of the flat arch.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the arch, the thickness of the wall.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rise",
                "Rise of the ring; 0 for a flat arch.",
                unit="mm",
                symbol="r",
                required=False,
                default=0.0,
                default_reason="flat arch",
                hard_min=0.0,
            ),
            Param(
                "load",
                "Even load on the arch with its weight.",
                unit="kN/m",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pier_length",
                "Length of the pier or wall beside the opening.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pier_height",
                "Height from the foot of the pier to the springing.",
                unit="m",
                symbol="h_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pier_load",
                "Weight of the pier and load on it, central, without the load of the arch.",
                unit="kN",
                symbol="G",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction",
                "Friction factor in the bed joints.",
                symbol="μ",
                required=False,
                default=0.6,
                default_reason="hardened mortar, dry masonry",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opposite_arch",
                "yes: an equal arch on the other side takes the thrust.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="end pier",
            ),
        ),
        outputs=(
            Output("thrust", "Thrust of the arch.", "kN", "H"),
            Output("reaction", "Upright reaction of the arch.", "kN", "V"),
            Output("crown_stress", "Largest compression at the crown.", "MPa", "σ_c"),
            Output("springing_force", "Force at the springing.", "kN", "F_s"),
            Output("pier_eccentricity", "Distance of the resultant from the middle at the foot of the pier.", "m", "e"),
            Output("overturning_safety", "Safety of the pier against overturning.", "1", "n_o"),
            Output("sliding_safety", "Safety of the joint at the springing against sliding.", "1", "n_s"),
            Output("pier_stress", "Largest pressure at the foot of the pier.", "MPa", "σ_p"),
            Output("lever_arm", "Rise of the thrust line.", "mm", "z"),
        ),
        formulas=(
            "z = r + d/3",
            "H = q·l²/(8·z), V = q·l/2",
            "σ_c = 2·H/(b·d)",
            "e = H·h_p/(G + V), n_o = B/(2·e)",
            "n_s = μ·(G + V)/H",
        ),
        assumptions=(
            "The thrust line runs from the upper third at the crown to the lower third at the springings, so the ring has no tension.",
            "The pier is as thick as the arch is wide, and the load of the arch acts in its middle, which is on the safe side.",
            "At the joint of the springing the full load G counts; use a smaller G when part of it is the pier below.",
        ),
        limitations=(
            "Not a limit state of a code: compare the stresses with the strength of your code. For flat brick lintels to GB 50003 use mechanical/J-3002.",
            "The warnings use a safety of 1.5, a common choice and not a rule of a code.",
            "Even load only.",
        ),
        sources=(
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="arch over an opening",
                note="Equilibrium of half the arch and of the pier with a thrust line inside the middle third.",
            ),
        ),
        related=(
            "mechanical/J-3002",
            "mechanical/J-3701",
            "mechanical/J-3103",
        ),
        formula=_formula,
    )
)
