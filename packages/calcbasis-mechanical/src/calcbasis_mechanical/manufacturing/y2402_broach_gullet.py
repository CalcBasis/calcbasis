"""mechanical/Y-2402 — broach teeth: pitch, chip space and length."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BROACH_THESIS, many

CALC_ID = "mechanical/Y-2402"


def _formula(v, ctx):
    length, rise, area, limit = v["cut_length"], v["rise"], v["gullet_area"], v["fill_limit"]
    teeth = many(CALC_ID, v["stock"] / rise, "cutting teeth")
    engaged = many(CALC_ID, length / v["pitch"], "teeth in the cut")
    fill = length * rise / area
    if area > v["pitch"] ** 2:
        ctx.warn("large_gullet", "The gullet is larger than the square of the pitch; check the area.")
    if fill > limit * (1.0 + 1e-9):
        ctx.warn(
            "gullet_full", "The chip fills too much of the gullet and can jam: lower the rise or take a larger pitch."
        )
    if engaged < 2:
        ctx.warn("one_tooth", "Fewer than two teeth cut at the same time: the broach is not guided steadily.")
    return {
        "cutting_teeth": teeth,
        "teeth_in_cut": engaged,
        "fill": fill,
        "longest_cut": limit * area / rise,
        "largest_rise": limit * area / length,
        "needed_gullet": length * rise / limit,
        "toothed_length": (teeth + v["finishing_teeth"]) * v["pitch"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Broach teeth: pitch, chip space and length",
        version="1.0.0",
        summary="Number of cutting teeth of a broach from the stock and the rise per tooth, teeth in the cut, share of the gullet that the chip fills, the longest work for the gullet and the length of the toothed part.",
        keywords=(
            "broach design",
            "tooth pitch",
            "gullet",
            "chip space",
            "rise per tooth",
            "拉刀",
            "齿距",
            "容屑槽",
            "容屑比",
            "齿升量",
        ),
        inputs=(
            Param(
                "cut_length",
                "Length of the hole or slot to broach.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stock", "Depth to remove on one side.", unit="mm", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "rise", "Rise per tooth on that side.", unit="mm", symbol="f_z", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("pitch", "Pitch of the teeth.", unit="mm", symbol="p", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "gullet_area",
                "Area of one gullet between two teeth, seen from the side.",
                unit="mm**2",
                symbol="A_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "finishing_teeth",
                "Teeth without rise at the end.",
                symbol="z_f",
                required=False,
                default=0,
                default_reason="none",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "fill_limit",
                "Share of the gullet that the uncut chip may fill.",
                symbol="c_x",
                required=False,
                default=0.35,
                default_reason="the limit in the source",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("cutting_teeth", "Number of cutting teeth.", "1", "z_c"),
            Output("teeth_in_cut", "Most teeth in the cut at the same time.", "1", "z_i"),
            Output("fill", "Volume of the uncut chip over the volume of the gullet.", "1", "c"),
            Output("longest_cut", "Longest work for this gullet and rise.", "mm", "L_x"),
            Output("largest_rise", "Largest rise per tooth for this work and gullet.", "mm", "f_x"),
            Output("needed_gullet", "Gullet area needed.", "mm**2", "A_n"),
            Output("toothed_length", "Length of the toothed part.", "mm", "l_t"),
        ),
        formulas=(
            "z_c = ceil(A/f_z)",
            "z_i = ceil(L/p)",
            "c = L·f_z/A_g ≤ c_x",
            "l_t = (z_c + z_f)·p",
        ),
        assumptions=("One tooth cuts over the whole length of the work before its chip is let go.",),
        limitations=(
            "Strength of the core and pull of the machine are checked in mechanical/Y-2401.",
            "Brittle chips need less room than long curled ones.",
        ),
        sources=(BROACH_THESIS,),
        related=(
            "mechanical/Y-2401",
            "mechanical/Y-2404",
        ),
        formula=_formula,
    )
)
