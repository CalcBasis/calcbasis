"""mechanical/J-7105 — truss plate: bending at a chord splice (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CHORD_DEPTH, GB_SCOPE, PLATE_FILLER, PLATE_T, PLATE_WIDTH, gb50005, gb_splice_width, scope_error

CALC_ID = "mechanical/J-7105"


def _formula(v, ctx):
    counted, factor = gb_splice_width(CALC_ID, v)
    width, strength, depth = counted * factor, v["tensile_strength"], v["chord_depth"]
    timber, tension = v["chord_width"] * v["compressive_strength"], 1000.0 * v["tension"]
    shift = (0.25 * depth * timber + 1.85 * tension - 0.5 * width * strength) / (strength + 0.5 * timber)
    if abs(shift) > 0.5 * width:
        raise scope_error(
            CALC_ID,
            "the neutral axis lies outside the plate, where equation 6.3.11-1 does not hold.",
            "Use a wider or stronger plate, or lower the tension.",
        )
    capacity = (
        0.27 * strength * (0.5 * width + shift) ** 2 + 0.18 * timber * (0.5 * depth - shift) ** 2 - tension * shift
    )
    pull = tension / (strength * width)
    if capacity <= 0.0:
        raise scope_error(CALC_ID, "the tension leaves no room for a moment.", "Use a wider or stronger plate.")
    use = max(1e6 * v["moment"] / capacity, pull)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The splice is not strong enough.")
    return {
        "utilization": use,
        "moment_capacity": capacity / 1e6,
        "tension_utilization": pull,
        "axis_shift": shift,
        "effective_width": width,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Truss plate: bending at a chord splice (GB 50005)",
        version="1.0.0",
        summary="Moment that the plates and the timber in contact carry at a chord splice, together with a tension force.",
        keywords=(
            "bending",
            "moment",
            "chord splice",
            "齿板受弯",
            "弦杆对接",
            "truss plate",
            "punched metal plate",
            "nail plate",
            "齿板连接",
            "齿板",
            "GB 50005",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "moment",
                "Design moment at the splice.",
                unit="kN*m",
                symbol="M_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tension",
                "Design tension at the splice, 0 for compression.",
                unit="kN",
                symbol="T_f",
                required=False,
                default=0.0,
                default_reason="no tension",
                hard_min=0.0,
            ),
            PLATE_T,
            PLATE_WIDTH,
            CHORD_DEPTH,
            Param("chord_width", "Width of the chord.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "compressive_strength",
                "Design compressive strength of the chord along the grain.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            PLATE_FILLER,
        ),
        outputs=(
            Output("utilization", "Utilization. The joint is safe up to 1.", "1", "U"),
            Output("moment_capacity", "Design moment that the splice carries with this tension.", "kN*m", "M_r"),
            Output("tension_utilization", "Utilization of the plates for the tension alone.", "1", "U_t"),
            Output("axis_shift", "Distance between the axis of the chord and the neutral axis.", "mm", "y"),
            Output("effective_width", "Effective width of the plate.", "mm", "w_b"),
        ),
        formulas=(
            "M_r = 0.27·t_r·(0.5·w_b + y)² + 0.18·b·f_c·(0.5·h - y)² - T_f·y",
            "y = (0.25·b·h·f_c + 1.85·T_f - 0.5·w_b·t_r)/(t_r + 0.5·b·f_c)",
            "w_b = k·b_t, M_r ≥ M_f, t_r·w_b ≥ T_f",
        ),
        assumptions=(
            "The plates carry the tension side and the timber in contact the compression side.",
            "The plate is centred on the chord.",
        ),
        limitations=(
            GB_SCOPE,
            "The strengths belong to the product. Take them from its maker or from tests to Annex M, for one plate or for the pair, and count the area and the width in the same way.",
            "The plates sit in pairs on both faces, in dry timber.",
        ),
        sources=(gb50005("6.3.11", "Equations 6.3.11-1 to 6.3.11-5."),),
        related=(
            "mechanical/J-7102",
            "mechanical/J-7101",
        ),
        formula=_formula,
    )
)
