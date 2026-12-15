"""mechanical/W-12 — size and length rules for fillet welds (EN 1993-1-8)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._group import EN_1993_1_8


def _formula(v, ctx):
    throat, length = v["throat_thickness"], v["weld_length"]
    minimum = max(30.0, 6.0 * throat)
    out = {
        "minimum_length": minimum,
        "length_to_minimum": length / minimum,
        "long_joint_limit": 150.0 * throat,
    }
    if throat < 3.0:
        ctx.warn("throat_below_minimum", f"The throat of {throat:g} mm is below the 3 mm minimum for a fillet weld.")
    if length < minimum:
        ctx.warn(
            "too_short_to_carry_load",
            f"A fillet weld shorter than {minimum:g} mm (the larger of 30 mm and 6 times the throat) must not be "
            "counted on to carry load.",
        )
    joint = v["joint_length"]
    if joint is not None:
        factor = min(1.0, 1.2 - 0.2 * joint / (150.0 * throat))
        out["long_joint_factor"] = factor
        if factor < 1.0:
            ctx.warn(
                "long_joint_reduction",
                f"The lap joint is longer than 150 times the throat: the weld resistance is reduced to "
                f"{factor:.3f} of its value.",
            )
    return out


register(
    Calculation(
        id="mechanical/W-12",
        name="Fillet weld size and length rules (EN 1993-1-8)",
        version="1.0.0",
        summary=(
            "Detailing rules of EN 1993-1-8 for a fillet weld: minimum throat of 3 mm, minimum length to count "
            "as load-carrying (the larger of 30 mm and six times the throat), and the reduction factor for long "
            "lap joints, where the stress along the weld is uneven once the joint is longer than 150 times the "
            "throat. Use it next to a resistance check (mechanical/W-04 or W-10)."
        ),
        keywords=(
            "minimum weld length",
            "minimum throat",
            "long joint",
            "lap joint",
            "reduction factor",
            "beta Lw",
            "EN 1993-1-8",
            "最小焊缝长度",
            "最小焊喉",
            "长接头折减",
            "搭接接头",
        ),  # fmt: skip
        inputs=(
            Param(
                "throat_thickness",
                "Effective throat thickness a.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "weld_length",
                "Length of the weld at full size (effective length, see mechanical/W-01).",
                unit="mm",
                symbol="l_eff",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint_length",
                "Overall length of a lap joint in the direction of the force. Optional: give it for lap joints "
                "to get the long-joint factor.",
                unit="mm",
                symbol="L_j",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("minimum_length", "Shortest weld that may be counted as load-carrying.", "mm"),
            Output("length_to_minimum", "weld_length / minimum_length; below 1 the weld is too short.", "1"),
            Output("long_joint_limit", "Joint length above which the reduction applies, 150 · a.", "mm"),
            Output(
                "long_joint_factor",
                "Reduction factor β_Lw,1 for the weld resistance (when joint_length is given).",
                "1",
                "β_Lw,1",
            ),
        ),  # fmt: skip
        formulas=(
            "l_min = max(30 mm, 6 · a)",
            "β_Lw,1 = 1.2 − 0.2 · L_j / (150 · a),   not more than 1",
        ),
        assumptions=("Lap joint with the force along the welds, for the long-joint factor.",),
        limitations=(
            "The long-joint factor does not apply where the stress along the weld matches the stress in the "
            "parent metal, for example a weld between flange and web of a plate girder.",
            "Welds longer than 1.7 m that join transverse stiffeners have a different factor, not computed here.",
            "Rules of other codes (minimum size by plate thickness, maximum size at an edge) are not included.",
        ),
        sources=(EN_1993_1_8,),
        related=("mechanical/W-01", "mechanical/W-04", "mechanical/W-10", "mechanical/W-21"),
        formula=_formula,
    )
)
