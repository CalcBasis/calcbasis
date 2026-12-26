"""mechanical/J-9404 — stay of a wood pole and buckling of the pole (IS 5978)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import KGF, TIMBER_STATICS, is5978, scope_error

CALC_ID = "mechanical/J-9404"


def _formula(v, ctx):
    whole, deep, top, butt = v["pole_length"], v["depth"], v["top_diameter"], v["butt_diameter"]
    if whole <= max(1.8, deep) or butt < top:
        raise scope_error(CALC_ID, "the pole is too short, or thicker at the top.", "Check lengths and diameters.")
    if v["stay_height"] > whole - deep:
        raise scope_error(CALC_ID, "the stay is fixed above the top of the pole.", "Check stay_height.")
    level = v["moment"] / v["stay_height"]
    slope = math.atan2(v["stay_height"], v["stay_distance"])
    pull = level / math.cos(slope)
    down = level * math.tan(slope) + v["vertical_load"]
    taper = (butt - top) / (whole - 1.8)
    printed = top + (whole - deep + 0.9) / 0.9 * taper
    counted = min(printed, top + (whole - deep) * taper)
    length = whole - deep + 0.3
    buckling = 4.16 * (counted / 10.0) ** 4 / length**2 * KGF / 1000.0
    use = v["safety"] * max(down / buckling, pull / v["stay_strength"])
    if use > 1.0:
        ctx.warn("too_weak", "Pole or stay does not reach the factor of safety. Set the anchor farther from the pole.")
    return {
        "utilization": use,
        "stay_pull": pull,
        "level_force": level,
        "pole_load": down,
        "buckling_load": buckling,
        "pole_safety": buckling / down,
        "stay_safety": v["stay_strength"] / pull,
        "effective_length": length,
        "effective_diameter": counted,
        "stay_angle": math.degrees(slope),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stay of a wood pole and buckling of the pole (IS 5978)",
        version="1.0.0",
        summary="Pull in the stay wire of a wood pole at an angle or an end of a line, the load that it puts on the pole, and the buckling load of the pole.",
        keywords=(
            "stay wire",
            "guy wire",
            "guyed pole",
            "buckling of pole",
            "dead end",
            "拉线",
            "木电杆",
            "压屈",
            "转角杆",
            "终端杆",
            "timber",
            "木结构",
            "IS 5978",
            "India",
        ),
        inputs=(
            Param(
                "moment",
                "Moment at the ground from the pull of the wires and the wind, for example from mechanical/J-9402.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stay_height",
                "Height of the stay on the pole.",
                unit="m",
                symbol="h_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stay_distance",
                "Distance of the anchor of the stay from the pole, on level ground.",
                unit="m",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vertical_load",
                "Other loads down the pole, wires and gear.",
                unit="kN",
                symbol="G",
                required=False,
                default=0.0,
                default_reason="light wires",
                hard_min=0.0,
            ),
            Param(
                "stay_strength",
                "Breaking load of the stay.",
                unit="kN",
                symbol="T_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pole_length",
                "Whole length of the pole.",
                unit="m",
                symbol="L_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("depth", "Depth in the ground.", unit="m", symbol="L_g", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "top_diameter", "Diameter at the top.", unit="mm", symbol="D_t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "butt_diameter",
                "Diameter at 1.8 m from the butt.",
                unit="mm",
                symbol="D_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "safety",
                "Factor of safety for pole and stay.",
                symbol="F_s",
                required=False,
                default=2.5,
                default_reason="least value of the code for poles",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization, the largest of the checks. Safe up to 1.", "1", "u"),
            Output("stay_pull", "Pull in the stay.", "kN", "T"),
            Output("level_force", "Level force that the stay holds.", "kN", "F_h"),
            Output("pole_load", "Load down the pole.", "kN", "N"),
            Output("buckling_load", "Load at which the pole buckles.", "kN", "N_cr"),
            Output("pole_safety", "Factor of safety of the pole.", "1", "F_p"),
            Output("stay_safety", "Factor of safety of the stay.", "1", "F_t"),
            Output("effective_length", "Length that counts for buckling.", "m", "L_e"),
            Output("effective_diameter", "Diameter that counts for buckling.", "mm", "d_e"),
            Output("stay_angle", "Angle of the stay to the ground.", "deg", "β"),
        ),
        formulas=(
            "F_h = M/h_s, T = F_h/cos β, N = F_h·tan β + G, tan β = h_s/a",
            "N_cr = 4.16·d_e⁴/L_e² (kgf, cm, m), L_e = L_f - L_g + 0.3 m",
            "d_e = D_t + (L_f - L_g + 0.9)/((L_f - 1.8)·0.9)·(D_b - D_t), not above the diameter at the ground",
        ),
        assumptions=(
            "The pole turns freely at the ground, so the stay takes the whole moment.",
            "The printed formula for the counted diameter (amendment 1) gives more than the diameter at the ground for usual poles, which cannot be meant. The diameter at the ground is the upper limit here.",
        ),
        limitations=(
            "Follows IS 5978:1970 with its two amendments. The code warns that the buckling formula needs caution in poor ground, and asks for the straightest and thickest poles of a class.",
            "The pole also bends between the ground and the stay under wind on itself. The anchor and the ground need their own check.",
        ),
        sources=(
            is5978("8.8", "Buckling load of poles with stays, with amendments 1 and 2."),
            TIMBER_STATICS,
        ),
        related=(
            "mechanical/J-9402",
            "mechanical/J-9403",
        ),
        formula=_formula,
    )
)
