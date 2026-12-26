"""mechanical/J-3601 — reinforced masonry section in bending by working stresses (US manual, 1992)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    US_LOADS,
    US_SCOPE,
    US_STEEL_MODULUS,
    US_STEEL_STRESS,
    US_STRENGTH,
    tm5809,
    us_cracked,
    us_flexure_stress,
    us_modulus,
    us_rise,
)

CALC_ID = "mechanical/J-3601"


def _formula(v, ctx):
    width, depth, steel = v["width"], v["effective_depth"], v["steel_area"]
    strength, rise = v["masonry_strength"], us_rise(v)
    modular = US_STEEL_MODULUS / us_modulus(strength)
    ratio = steel / (width * depth)
    shell = None if v["face_shell"] is None else v["face_shell"] / depth
    k, j, factor = us_cracked(modular * ratio, shell)
    unit = factor * width * depth**2 / 1e6  # kN*m for each MPa at the edge
    most, pull = us_flexure_stress(strength) * rise, US_STEEL_STRESS * rise
    masonry, bars = unit * most, pull * steel * j * depth / 1e6
    resistance = min(masonry, bars)
    use = v["moment"] / resistance
    if use > 1.0:
        ctx.warn("overloaded", "The moment is larger than the allowable moment.")
    return {
        "utilization": use,
        "resistance": resistance,
        "masonry_moment": masonry,
        "steel_moment": bars,
        "neutral_axis": k,
        "lever_arm": j,
        "masonry_stress": v["moment"] / unit,
        "steel_stress": 1e6 * v["moment"] / (steel * j * depth),
        "steel_ratio": ratio,
        "balanced_ratio": modular / (2.0 * pull / most * (modular + pull / most)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced masonry section in bending by working stresses (US manual, 1992)",
        version="1.0.0",
        summary="Allowable moment of a reinforced masonry section, with a full compression zone or with the face shell of hollow blocks as a flange, and the stresses under a moment.",
        keywords=(
            "bending",
            "allowable moment",
            "block wall",
            "number 6 bars",
            "容许弯矩",
            "配筋砌块",
            "cracked section",
            "neutral axis",
            "T-section",
            "working stress design",
            "受弯",
            "工作应力法",
            "中和轴",
            "T形截面",
            "masonry",
            "砌体结构",
            "TM 5-809-3",
            "CMU",
            "concrete block",
        ),
        inputs=(
            Param("moment", "Moment on the width.", unit="kN*m", symbol="M", hard_min=0.0),
            Param(
                "width",
                "Width in compression that goes with the steel.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_depth",
                "Compressed edge to the centre of the bars.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_area",
                "Area of the bars in tension.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            US_STRENGTH,
            Param(
                "face_shell",
                "Thickness of the face shell of hollow blocks. Without it the compression zone is solid.",
                unit="mm",
                symbol="t_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            US_LOADS,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("resistance", "Allowable moment, the smaller of the two.", "kN*m", "M_r"),
            Output("masonry_moment", "Allowable moment of the masonry.", "kN*m", "M_rm"),
            Output("steel_moment", "Allowable moment of the steel.", "kN*m", "M_rs"),
            Output("neutral_axis", "Depth of the neutral axis over d.", "1", "k"),
            Output("lever_arm", "Lever arm over d.", "1", "j"),
            Output("masonry_stress", "Largest compressive stress in the masonry.", "MPa", "f_b"),
            Output("steel_stress", "Stress in the steel.", "MPa", "f_s"),
            Output("steel_ratio", "Share of steel.", "1", "p"),
            Output(
                "balanced_ratio",
                "Share of steel at which both reach their allowable stresses together, for a solid zone.",
                "1",
                "p_e",
            ),
        ),
        formulas=(
            "k = √((n·p)² + 2·n·p) - n·p, j = 1 - k/3, p = A_s/(b·d)",
            "M_rm = F_b·k·j·b·d²/2, M_rs = F_s·A_s·j·d",
            "k·d > t_s: k = (n·p + r²/2)/(n·p + r), r = t_s/d, j = (6 - 6·r + 2·r² + r³/(2·n·p))/(6 - 3·r), M_rm = F_b·(1 - r/(2·k))·b·t_s·j·d",
        ),
        assumptions=(
            "Plane sections stay plane, and the masonry carries no tension.",
            "Behind the face shell the small part of the ribs in compression is left out.",
            "Grade 60 bars, 24,000 psi allowed.",
        ),
        limitations=(
            US_SCOPE,
            "In a wall take the width as the spacing of the bars, at most 6 thicknesses or 48 inch, and 3 thicknesses or 24 inch in stacked bond.",
            "The printed equation 5-20 for the moment with a flange does not agree with the example of 6-8. The example agrees with statics, and its form is used here.",
        ),
        sources=(
            tm5809(
                "5-4, equations 5-8 to 5-20, Figures 5-3 and 5-4",
                "Sections with a solid compression zone and with a flange.",
            ),
            tm5809("6-8, example 1", "The form of the moment with a flange."),
        ),
        related=(
            "mechanical/J-3602",
            "mechanical/J-3102",
            "mechanical/J-1111",
        ),
        formula=_formula,
    )
)
