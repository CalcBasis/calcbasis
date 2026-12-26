"""mechanical/J-7601 — tenon in a mortise: straight or dovetail."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, TIMBER_STATICS, gb50005, gb_inclined_strength, missing, scope_error

CALC_ID = "mechanical/J-7601"


def _formula(v, ctx):
    neck, length, height = v["neck_width"], v["length"], v["height"]
    end, load = neck, 1000.0 * v["shear_force"]
    if v["shape"] == "dovetail":
        if v["end_width"] is None:
            raise missing(CALC_ID, "a dovetail needs its width at the end.", "Give end_width.")
        end = v["end_width"]
        if end <= neck:
            raise scope_error(
                CALC_ID, "a dovetail is wider at its end than at the shoulder.", "Check neck_width and end_width."
            )
    elif v["pull"] > 0.0:
        raise scope_error(CALC_ID, "a straight tenon does not hold a pull.", "Use a dovetail, a peg or steel straps.")
    notch = 1.0
    if v["beam_depth"] is not None:
        if v["beam_depth"] < height:
            raise scope_error(CALC_ID, "the tenon is higher than the beam.", "Check height and beam_depth.")
        notch = (v["beam_depth"] / height) ** 2
    out = {
        "shear_use": 1.5 * load / (neck * height) * notch / v["shear_strength"],
        "bending_use": 3.0 * load * length / (neck * height**2) / v["bending_strength"],
        "bearing_use": load / ((neck + end) / 2.0 * length) / v["bearing_strength"],
    }
    if v["shape"] == "dovetail":
        if v["pull"] > 0.0 and v["tensile_strength"] is None:
            raise missing(CALC_ID, "a pull needs the tensile strength of the neck.", "Give tensile_strength.")
        slope = (end - neck) / (2.0 * length)
        angle = math.degrees(math.atan(slope))
        inclined = gb_inclined_strength(CALC_ID, v["compressive_strength"], v["bearing_strength"], 90.0 - angle)
        pulls = {
            "flank_pull": 2.0 * inclined * height * length * slope / 1000.0,
            "ears_pull": 2.0 * v["shear_strength"] * height * length / 1000.0,
        }
        if v["tensile_strength"] is not None:
            pulls["neck_pull"] = v["tensile_strength"] * neck * height / 1000.0
        out |= pulls
        out["flank_angle"] = angle
        out["pull_capacity"] = min(pulls.values())
        out["pull_use"] = v["pull"] / out["pull_capacity"]
    out["utilization"] = max(value for name, value in out.items() if name.endswith("_use"))
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The tenon is not strong enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tenon in a mortise: straight or dovetail",
        version="1.0.0",
        summary="Strength of a tenon that carries a beam on a post: shear and bending of the tenon, bearing in the mortise, and for a dovetail the pull that it holds.",
        keywords=(
            "mortise and tenon",
            "dovetail",
            "traditional joinery",
            "pull-out",
            "carpentry joint",
            "榫卯",
            "燕尾榫",
            "直榫",
            "拔榫",
            "承压",
            "受剪",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "shape",
                "straight: even width. dovetail: wider at the end.",
                kind="choice",
                choices=("straight", "dovetail"),
            ),
            Param("shear_force", "Design load of the beam on the tenon.", unit="kN", symbol="V", hard_min=0.0),
            Param(
                "pull",
                "Design pull along the beam. Only a dovetail holds it.",
                unit="kN",
                symbol="T",
                required=False,
                default=0.0,
                default_reason="no pull",
                hard_min=0.0,
            ),
            Param(
                "neck_width",
                "Width of the tenon at the shoulder.",
                unit="mm",
                symbol="b_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_width",
                "Width of a dovetail at its end.",
                unit="mm",
                symbol="b_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the tenon in the mortise.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("height", "Height of the tenon.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "beam_depth",
                "Depth of the beam, if the tenon is cut from below. The notch then lowers its shear strength.",
                unit="mm",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design bending strength.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Design shear strength along the grain.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength along the grain.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_strength",
                "Design bearing strength across the grain, for a part of the length.",
                unit="MPa",
                symbol="f_c90",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tensile_strength",
                "Design tensile strength along the grain, for a dovetail with a pull.",
                unit="MPa",
                symbol="f_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization, the largest of the checks. Safe up to 1.", "1", "u"),
            Output("shear_use", "Utilization of the tenon in shear.", "1", "u_v"),
            Output("bending_use", "Utilization of the tenon in bending.", "1", "u_m"),
            Output("bearing_use", "Utilization of the bearing under the tenon.", "1", "u_c"),
            Output("pull_use", "Utilization of the dovetail in tension.", "1", "u_t"),
            Output("pull_capacity", "Pull that the dovetail holds.", "kN", "T_u"),
            Output("flank_pull", "Pull that the bearing at both flanks holds.", "kN", "T_c"),
            Output("ears_pull", "Pull at which both flares shear off.", "kN", "T_v"),
            Output("neck_pull", "Pull that the neck holds.", "kN", "T_n"),
            Output("flank_angle", "Angle of a flank to the axis of the beam.", "deg", "θ"),
        ),
        formulas=(
            "1.5·V/(b_1·h)·(H/h)² ≤ f_v, 3·V·l/(b_1·h²) ≤ f_m, V/(b_m·l) ≤ f_c90",
            "T_c = 2·f_cα·h·l·tan θ, T_v = 2·f_v·h·l, T_n = f_t·b_1·h",
            "tan θ = (b_2 - b_1)/(2·l), α = 90° - θ",
        ),
        assumptions=(
            "The load of the beam acts evenly over the length of the tenon, so the bending arm is half of it.",
            "No friction at the flanks, which is on the safe side. Both flanks touch over their whole length.",
            "A notch from below raises the shear stress by (H/h)², the rule of GB 50005 for notched beam ends.",
        ),
        limitations=(
            GB_SCOPE,
            "Shear, bending and pull are checked one by one. Old joints with gaps, rot or cracks hold less.",
            "The post is weakened by the mortise and needs its own check. For the stiffness of such joints see mechanical/J-9303.",
        ),
        sources=(
            TIMBER_STATICS,
            gb50005("4.3.3, 5.2.8", "Strength at an angle to the grain, and shear at a notched end."),
        ),
        related=(
            "mechanical/J-7603",
            "mechanical/J-6103",
            "mechanical/J-9303",
            "mechanical/J-9305",
        ),
        formula=_formula,
    )
)
