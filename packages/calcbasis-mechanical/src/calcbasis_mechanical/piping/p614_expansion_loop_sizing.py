"""mechanical/P-614 — sizing of L-bends, Z-bends and U-loops by the guided cantilever method."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .p602_restrained_thermal_stress import ELASTIC_MODULUS
from .p603_pressure_stresses import OUTSIDE_DIAMETER
from .p613_guided_cantilever import ALLOWABLE_RANGE, GUIDED_CANTILEVER, required_leg

CALC_ID = "mechanical/P-614"

# Share of the total expansion that each bending leg absorbs, and the number of such legs.
SHAPES = {
    "l_bend": (1.0, 1),
    "z_bend": (1.0, 1),
    "u_loop": (0.5, 2),
}

LOOP_PRACTICE = Source(
    title="Expansion loop proportions from the guided cantilever method",
    license_status="own_derivation",
    note="L-bend: the short leg absorbs the growth of the long run as one guided cantilever. Z-bend: the offset "
    "leg absorbs the combined growth of both runs. Symmetric U-loop: each of the two legs absorbs half of the "
    "growth between anchors, so H = √(1.5·E·D·Δ/S_A); a width of half the height is common practice.",
)


def _formula(v, ctx):
    share, legs = SHAPES[v["shape"]]
    leg = required_leg(v["elastic_modulus"], v["outside_diameter"], share * v["expansion"], v["allowable_stress_range"])
    out = {"leg_length": leg, "leg_displacement": share * v["expansion"]}
    if v["shape"] == "u_loop":
        width = leg * v["width_to_height"]
        out["loop_width"] = width
        out["extra_pipe_length"] = 2.0 * leg
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Expansion loop sizing: L-bend, Z-bend and U-loop",
        version="1.0.0",
        summary=(
            "First size of an L-bend, a Z-bend or a symmetric U-loop that absorbs a given thermal expansion, by "
            "the guided cantilever method. For the L- and Z-bend it gives the length of the bending leg; for "
            "the U-loop the height of the loop, its width and the extra pipe it takes."
        ),
        keywords=(
            "expansion loop sizing",
            "U loop height",
            "Z bend expansion",
            "L bend offset length",
            "pipe expansion loop",
            "Π 形补偿器",
            "膨胀弯尺寸",
            "L 形 Z 形自然补偿",
        ),
        inputs=(
            Param(
                "shape",
                "l_bend: one leg at a right angle absorbs the growth of the run. z_bend: the offset leg between "
                "two parallel runs absorbs the growth of both. u_loop: a symmetric loop midway between two "
                "anchors.",
                kind="choice",
                choices=tuple(SHAPES),
            ),
            OUTSIDE_DIAMETER,
            Param(
                "expansion",
                "Total thermal expansion to be absorbed (mechanical/P-601): of the run for an L-bend, of both "
                "runs together for a Z-bend, of the whole length between anchors for a U-loop.",
                unit="mm",
                symbol="Δ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ELASTIC_MODULUS,
            ALLOWABLE_RANGE,
            Param(
                "width_to_height",
                "Width of a U-loop as a fraction of its height.",
                symbol="W/H",
                default=0.5,
                default_reason="a width of half the height is common practice; the width has little effect on "
                "the stress in this method",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=4.0,
            ),
        ),
        outputs=(
            Output(
                "leg_length",
                "Required length of the bending leg: the short leg of an L-bend, the offset of a Z-bend, the "
                "height H of a U-loop.",
                "m",
                "H",
            ),
            Output("loop_width", "Width of the U-loop.", "m", "W"),
            Output("extra_pipe_length", "Pipe added by a U-loop, 2·H.", "m"),
            Output("leg_displacement", "Displacement each bending leg absorbs.", "mm", "δ", intermediate=True),
        ),
        formulas=(
            "L-bend and Z-bend: H = √(3·E·D·Δ/S_A)",
            "U-loop: H = √(1.5·E·D·Δ/S_A); W = (W/H)·H",
        ),
        assumptions=(
            "Each bending leg acts as a guided cantilever; the runs are guided so the growth goes into the legs.",
            "The U-loop is symmetric and midway between the anchors, with guides either side.",
        ),
        limitations=(
            "A layout estimate, conservative in stress; it ignores elbow flexibility and stress "
            "intensification, which partly cancel.",
            "Anchor and guide loads, and nozzle loads, need separate treatment.",
        ),
        sources=(GUIDED_CANTILEVER, LOOP_PRACTICE),
        related=("mechanical/P-613", "mechanical/P-601", "mechanical/P-604"),
        formula=_formula,
    )
)
