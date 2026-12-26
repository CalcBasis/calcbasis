"""mechanical/Z-5105 — elongation at fitting, take-up range and tension weight of a light belt."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LIGHT_BELT_TENSION, scope_error

CALC_ID = "mechanical/Z-5105"


def _formula(v, ctx):
    pull, factor = v["effective_pull"], v["pull_factor"]
    if factor <= 1.0:
        raise scope_error(
            CALC_ID, "C1 must be above 1 to leave a slack side pull.", "Take C1 from the table of the maker."
        )
    fit = pull * (factor - {"head": 0.75, "return_side": 0.62, "tail": 0.25}[v["drive_position"]])
    stretch = fit / (v["relaxed_modulus"] * v["belt_width"])
    slack = pull * (factor - 1.0)
    used = stretch
    low, high = v["least_elongation"], v["greatest_elongation"]
    if low is not None and stretch < low:
        used = low
        ctx.warn(
            "raised_to_least", "The drive needs less than the least elongation of this belt: the least value is used."
        )
    if high is not None and used > high * (1.0 + 1e-9):
        ctx.warn("above_greatest", "The belt would have to be stretched beyond its limit: take a stronger belt.")
    out = {
        "elongation": used,
        "belt_stretch": used * v["belt_length"] / 100.0,
        "fitting_pull": used * v["relaxed_modulus"] * v["belt_width"],
        "take_up_range": (2.0 * v["length_tolerance"] + used) * v["belt_length"] / 200.0 + v["margin"],
        "least_pull": slack,
    }
    if v["drum_weight"] is not None:
        hang = 2.0 * slack * math.cos(math.radians(v["opening_angle"] / 2.0)) - v["drum_weight"]
        out["tension_weight"] = max(0.0, hang)
        if hang < 0.0:
            ctx.warn(
                "drum_heavy_enough", "The tensioning drum alone gives more than the pull needed: no weight is required."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elongation at fitting, take-up range and tension weight of a light belt",
        version="1.0.0",
        summary="How far a light belt must be stretched when fitted so that the drive does not slip, for drives at the head, tail or return side, the travel a screw take-up needs, and the weight for a gravity take-up.",
        keywords=(
            "elongation at fitting",
            "belt tensioning",
            "take-up range",
            "tension weight",
            "pre-tension",
            "安装伸长率",
            "张紧行程",
            "预张紧",
            "张紧力",
            "重锤张紧",
        ),
        inputs=(
            Param("drive_position", "Place of the drive.", kind="choice", choices=("head", "return_side", "tail")),
            Param(
                "effective_pull",
                "Effective pull, for example from mechanical/Z-5101.",
                unit="N",
                symbol="F_U",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pull_factor",
                "Factor C1 of the maker.",
                symbol="C_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param("belt_width", "Width of the belt.", unit="mm", symbol="b_0", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "relaxed_modulus",
                "Relaxed belt pull per width at 1 % elongation.",
                unit="N/mm",
                symbol="k_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_length",
                "Geometrical length of the belt.",
                unit="mm",
                symbol="L_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length_tolerance",
                "Tolerance of the belt length, plus and minus, in percent.",
                symbol="Tol",
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param("margin", "Extra travel for fitting and heat.", unit="mm", symbol="Z", hard_min=0.0),
            Param(
                "least_elongation",
                "Least elongation at fitting for this belt, in percent.",
                symbol="ε_lo",
                required=False,
                hard_min=0.0,
                hard_max=20.0,
            ),
            Param(
                "greatest_elongation",
                "Greatest elongation at fitting for this belt, in percent.",
                symbol="ε_hi",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "drum_weight",
                "Weight of the tensioning drum, for a gravity take-up.",
                unit="N",
                symbol="F_TR",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "opening_angle",
                "Angle between the strands at the tensioning drum.",
                unit="deg",
                symbol="γ",
                required=False,
                default=0.0,
                default_reason="parallel strands",
                hard_min=0.0,
                hard_max=170.0,
            ),
        ),
        outputs=(
            Output("elongation", "Least elongation at fitting, in percent.", "1", "ε"),
            Output("belt_stretch", "This elongation over the belt length.", "mm", "ΔL"),
            Output("fitting_pull", "Pull in the belt at rest.", "N", "F"),
            Output("take_up_range", "Travel of the take-up drum.", "mm", "X"),
            Output("least_pull", "Least belt pull at the drive drum.", "N", "F_2"),
            Output("tension_weight", "Weight to hang on the tensioning drum.", "N", "F_R"),
        ),
        formulas=(
            "ε = F_U·(C_1 − K)/(k_1·b_0), K = 0.75, 0.62, 0.25",
            "X = (2·Tol + ε)·L_g/200 + Z",
            "F = ε·k_1·b_0, F_2 = F_U·(C_1 − 1)",
            "F_R = 2·F_2·cos(γ/2) − F_TR",
        ),
        assumptions=(
            "The belt is stretched by moving one drum round which it wraps half a turn.",
            "The relaxed modulus holds: fresh belts pull harder, see the shaft load when tensioning in mechanical/Z-5106.",
        ),
        limitations=(
            "A gravity take-up works only behind the drive and only for one direction.",
            "Reversing conveyors need the larger of the two values for both directions.",
        ),
        sources=(LIGHT_BELT_TENSION,),
        related=(
            "mechanical/Z-5101",
            "mechanical/Z-5106",
            "mechanical/Z-4301",
        ),
        formula=_formula,
    )
)
