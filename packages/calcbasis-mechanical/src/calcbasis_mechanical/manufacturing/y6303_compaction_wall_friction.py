"""mechanical/Y-6303 — pressure drop along a powder compact."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import COMPACTION, growth, scope_error

CALC_ID = "mechanical/Y-6303"


def _formula(v, ctx):
    gap = v["outside_diameter"] - v["bore_diameter"]
    if gap <= 0.0:
        raise scope_error(CALC_ID, "the core rod is as thick as the die.", "Check the diameters.")
    ends = 2 if v["pressing"] == "both_ends" else 1
    # wall over section: π·(D + d)/(π/4·(D² − d²)) = 4/(D − d)
    rate = 4.0 * v["friction"] * v["pressure_ratio"] / gap
    x = rate * v["height"] / ends
    lowest = v["pressure"] * math.exp(-x)
    area = math.pi / 4.0 * (v["outside_diameter"] ** 2 - v["bore_diameter"] ** 2)
    if lowest < 0.5 * v["pressure"]:
        ctx.warn("uneven", "The pressure falls by more than half: density and strength will vary along the part.")
    out = {
        "lowest_pressure": lowest,
        "mean_pressure": v["pressure"] * growth(-x),
        "pressure_share": math.exp(-x),
        "wall_force": -v["pressure"] * math.expm1(-x) * area * ends / 1000.0,
    }
    if v["least_share"] is not None and rate > 0.0:
        out["max_height"] = -math.log(v["least_share"]) / rate * ends
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure drop along a powder compact",
        version="1.0.0",
        summary="Axial pressure left at the far end, on average and at the weakest place of a pressed part because of friction on the die wall, for pressing from one or both ends.",
        keywords=(
            "density gradient",
            "die wall friction",
            "Janssen",
            "powder pressing",
            "模壁摩擦",
            "压力降",
            "密度分布",
            "双向压制",
        ),
        inputs=(
            Param("height", "Height of the compact.", unit="mm", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "outside_diameter", "Outside diameter.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "bore_diameter",
                "Diameter of the core rod.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="no bore",
                hard_min=0.0,
            ),
            Param(
                "pressure",
                "Pressure of the punch or punches.",
                unit="MPa",
                symbol="p_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("friction", "Friction between powder and tools.", symbol="μ", hard_min=0.0, hard_max=1.0),
            Param(
                "pressure_ratio", "Radial over axial pressure in the powder.", symbol="k", hard_min=0.0, hard_max=1.0
            ),
            Param(
                "pressing",
                "Pressing from one end or evenly from both.",
                kind="choice",
                choices=("one_end", "both_ends"),
            ),
            Param(
                "least_share",
                "Smallest pressure allowed, over the pressure of the punch, for the greatest height.",
                symbol="s_min",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("lowest_pressure", "Pressure at the weakest place.", "MPa", "p_min"),
            Output("mean_pressure", "Mean pressure over the height.", "MPa", "p_m"),
            Output("pressure_share", "Lowest over highest pressure.", "1", "s_p"),
            Output("wall_force", "Friction force on the walls, both ends together.", "kN", "F_w"),
            Output("max_height", "Greatest height for the smallest pressure allowed.", "mm", "H_max"),
        ),
        formulas=(
            "p(x) = p_0·exp(−4·μ·k·x/(D − d))",
            "p_min = p(H) from one end, p(H/2) from both ends",
            "F_w = (p_0 − p_min)·A, twice for both ends",
            "H_max = (D − d)·ln(1/s_min)/(4·μ·k), twice for both ends",
        ),
        assumptions=(
            "Axial pressure is even across the section and radial pressure is a fixed share of it.",
            "Friction is the same on die and core rod.",
        ),
        limitations=(
            "Friction and pressure ratio change as the powder gets denser; take values for the end of the stroke.",
            "Pressure is turned into density with the compressibility curve of the powder.",
        ),
        sources=(COMPACTION,),
        related=(
            "mechanical/Y-6301",
            "mechanical/Y-6304",
        ),
        formula=_formula,
    )
)
