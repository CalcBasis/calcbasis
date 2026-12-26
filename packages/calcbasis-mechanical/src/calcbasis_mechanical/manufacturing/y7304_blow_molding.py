"""mechanical/Y-7304 — blow moulding: parison, blow-up ratio and wall."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import VOLUME_KEPT, scope_error

CALC_ID = "mechanical/Y-7304"


def _wall(product: float, outside: float) -> float:
    """Wall t with t·(outside − t) = product; the smaller root."""
    return 2.0 * product / (outside + math.sqrt(outside**2 - 4.0 * product))


def _formula(v, ctx):
    parison, wall = v["diameter_swell"] * v["die_diameter"], v["thickness_swell"] * v["die_gap"]
    mold = v["mold_diameter"]
    if 2.0 * wall >= parison:
        raise scope_error(CALC_ID, "the parison has no hollow.", "Use a smaller gap or a larger die.")
    if mold <= parison:
        raise scope_error(CALC_ID, "the parison does not fit into the mould.", "Use a smaller die.")
    blown = _wall(wall * (parison - wall), mold)
    gap = 0.0
    if v["wanted_wall"] is not None:
        section = v["wanted_wall"] * (mold - v["wanted_wall"])
        if 2.0 * v["wanted_wall"] >= mold or 4.0 * section >= parison**2:
            raise scope_error(CALC_ID, "no parison of this diameter gives the wall wanted.", "Use a larger die.")
        gap = _wall(section, parison) / v["thickness_swell"]
    ratio = mold / parison
    if ratio > 4.0:
        ctx.warn("large_ratio", "The blow-up ratio is above 4: the parison may burst or become uneven.")
    return {
        "parison_diameter": parison,
        "parison_wall": wall,
        "blow_up_ratio": ratio,
        "wall": blown,
        "needed_gap": gap,
        "largest_pressure": 2000.0 * v["melt_stress"] * blown / mold if v["melt_stress"] else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Blow moulding: parison, blow-up ratio and wall",
        version="1.0.0",
        summary="Diameter and thickness of a swollen parison, blow-up ratio and wall of a blow-moulded round body, and the die gap for a wanted wall, with the air pressure that the soft parison needs.",
        keywords=(
            "blow moulding",
            "parison",
            "blow-up ratio",
            "die swell",
            "bottle wall",
            "吹塑",
            "型坯",
            "吹胀比",
            "离模膨胀",
            "中空成型",
        ),
        inputs=(
            Param(
                "die_diameter",
                "Outside diameter of the die gap.",
                unit="mm",
                symbol="D_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("die_gap", "Width of the die gap.", unit="mm", symbol="t_d", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "diameter_swell",
                "Outside diameter of the parison over that of the die.",
                symbol="B_d",
                hard_max=4.0,
                hard_min=1.0,
            ),
            Param(
                "thickness_swell",
                "Thickness of the parison over the die gap.",
                symbol="B_t",
                hard_max=6.0,
                hard_min=0.5,
            ),
            Param(
                "mold_diameter",
                "Diameter of the mould.",
                unit="mm",
                symbol="D_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_wall",
                "Wall wanted.",
                unit="mm",
                symbol="t_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "melt_stress",
                "Largest tension the melt may take while it is blown.",
                unit="MPa",
                symbol="σ_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("parison_diameter", "Outside diameter of the parison.", "mm", "D_p"),
            Output("parison_wall", "Thickness of the parison.", "mm", "t_p"),
            Output("blow_up_ratio", "Mould over parison diameter.", "1", "B"),
            Output("wall", "Wall of the blown part.", "mm", "t"),
            Output("needed_gap", "Die gap for the wall wanted; zero without one.", "mm", "t_g"),
            Output(
                "largest_pressure",
                "Air pressure at which the wall reaches the tension, when it touches the mould; zero without one.",
                "kPa",
                "p",
            ),
        ),
        formulas=(
            "D_p = B_d·D_d, t_p = B_t·t_d, B = D_m/D_p",
            "t·(D_m − t) = t_p·(D_p − t_p)",
            "p = 2·σ_m·t/D_m",
        ),
        assumptions=(
            "The parison is stretched only around, not along.",
            "The section of the plastic stays the same, and the parison does not sag.",
        ),
        limitations=(
            "Swell depends on melt, speed and time after the die; measure it.",
            "Corners and flat sides get thinner than the round wall.",
            "The remark on a ratio of 4 is a rule of thumb.",
        ),
        sources=(VOLUME_KEPT,),
        related=(
            "mechanical/Y-7302",
            "mechanical/Y-7303",
        ),
        formula=_formula,
    )
)
