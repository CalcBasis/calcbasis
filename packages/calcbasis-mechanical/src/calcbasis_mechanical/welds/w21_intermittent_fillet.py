"""mechanical/W-21 — intermittent fillet weld: pitch for a required force per unit length."""

from __future__ import annotations

from calcbasis import Calculation, Check, Output, Param, register

from ._group import OWN_GEOMETRY
from .w11_aisc_fillet_strength import AISC_360


def _formula(v, ctx):
    capacity = v["strength_per_length"] * v["lines"]
    demand = v["force_per_length"]
    segment = v["segment_length"]
    required_fraction = demand / capacity
    out = {
        "required_weld_fraction": required_fraction,
        "max_pitch": segment / required_fraction,
    }
    if required_fraction > 1.0:
        ctx.warn(
            "continuous_weld_insufficient",
            f"Even a continuous weld of this size is overloaded ({required_fraction:.2f} times its strength). "
            "A larger weld is needed; no pitch works.",
        )
    if v["pitch"] is not None:
        pitch = v["pitch"]
        out["weld_fraction"] = segment / pitch
        out["clear_gap"] = pitch - segment
        out["utilization"] = required_fraction * pitch / segment
        if out["utilization"] > 1.0 and required_fraction <= 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The segments are overloaded: utilization {out['utilization']:.2f}. Reduce the pitch to "
                f"{out['max_pitch']:.0f} mm or less.",
            )
    if v["leg"] is not None and segment < 4.0 * v["leg"]:
        ctx.warn(
            "segment_too_short",
            "The segment is shorter than four times the leg size. Such a short fillet weld does not develop its "
            "full size; AISC 360 then limits the effective size to a quarter of the length.",
        )
    return out


register(
    Calculation(
        id="mechanical/W-21",
        name="Intermittent fillet weld: segment pitch",
        version="1.0.0",
        summary=(
            "Largest centre-to-centre pitch of intermittent (stitch) fillet weld segments that still carries a "
            "given force per unit length, or the utilization of a chosen pitch. The force per unit length comes "
            "from the joint (for example the shear flow of mechanical/W-18) and the strength per unit length "
            "from a fillet weld check of the chosen size. Use it where the smallest practical continuous weld "
            "would be far stronger than needed."
        ),
        keywords=(
            "intermittent fillet weld",
            "stitch weld",
            "skip weld",
            "chain intermittent",
            "staggered intermittent",
            "weld pitch",
            "segment length",
            "断续角焊缝",
            "间断焊",
            "焊缝间距",
        ),  # fmt: skip
        inputs=(
            Param(
                "force_per_length",
                "Force per unit length of joint that the welds must transfer.",
                unit="N/mm",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_per_length",
                "Available strength per unit length of one continuous weld line of the chosen size, on the same "
                "basis as the force (mechanical/W-10, W-11 or W-16).",
                unit="N/mm",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "segment_length",
                "Length of each weld segment.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lines",
                "Number of weld lines with segments opposite each other (2 for chain intermittent welds on both "
                "sides). For staggered welds use 1 and read the pitch along one side.",
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="One weld line.",
                hard_min=1.0,
            ),
            Param(
                "pitch",
                "Centre-to-centre spacing of the segments along one line. Optional: gives the utilization.",
                unit="mm",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "leg",
                "Leg size of the fillet weld. Optional: used to warn about segments that are too short.",
                unit="mm",
                symbol="w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        checks=(
            Check(
                "pitch_below_segment",
                "hard",
                "pitch must not be smaller than segment_length",
                lambda v: v.get("pitch") is None or v["pitch"] >= v["segment_length"],
                hint="pitch is measured centre to centre, so it is the segment length plus the gap.",
            ),
        ),
        outputs=(
            Output("max_pitch", "Largest pitch that carries the force.", "mm", "p_max"),
            Output("utilization", "Force on a segment over its strength, for the chosen pitch.", "1"),
            Output("required_weld_fraction", "Share of the length that must be welded, q / (n · r).", "1"),
            Output("weld_fraction", "Share of the length welded with the chosen pitch, l / p.", "1"),
            Output("clear_gap", "Unwelded length between segments, p − l.", "mm"),
        ),
        formulas=(
            "required fraction = q / (n · r)",
            "p_max = l · n · r / q",
            "utilization = q · p / (n · r · l)",
        ),
        assumptions=(
            "Each segment carries the force collected over one pitch, spread evenly over its length.",
            "The force per unit length is constant over a pitch; use its largest value along the joint.",
        ),
        limitations=(
            "The largest clear spacing allowed for plate buckling between segments, corrosion and sealing "
            "requirements are not checked.",
            "Intermittent welds have a low fatigue class at every start and stop; not for fatigue-loaded "
            "joints without a fatigue check.",
            "End craters are not deducted from the segment length.",
        ),
        sources=(OWN_GEOMETRY, AISC_360),
        related=("mechanical/W-18", "mechanical/W-11", "mechanical/W-12", "mechanical/W-10"),
        formula=_formula,
    )
)
