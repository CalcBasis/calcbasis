"""mechanical/R-5404 — Transfer beam: size, shear limit and least bars (JGJ 3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STIRRUP_STEEL,
    crushing,
    gb55008,
    jgj3,
    stirrup_strength,
)
from ._wall import GAMMA, SCOPE_WALL

CALC_ID = "mechanical/R-5404"
RATIO = {"special": 0.60, "one": 0.50, "two": 0.40}
TIES = {"special": 1.3, "one": 1.2, "two": 1.1}


def _formula(v, ctx):
    b, h, h0, grade = v["width"], v["height"], v["effective_depth"], v["seismic_grade"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half of the zone with the bars.",
        )
    fc, ft, _ = CONCRETE[v["concrete"]]
    quake = v["earthquake"] == "yes"
    limit = (0.15 / GAMMA if quake else 0.20) * crushing(v["concrete"]) * fc * b * h0
    percent, ties = RATIO.get(grade, 0.30), TIES.get(grade, 0.9)
    fyv = stirrup_strength(v["stirrup_steel"])
    dense = ties * ft / fyv
    one = v["legs"] * math.pi * v["stirrup_diameter"] ** 2 / 4.0
    carried = v["carried_thickness"]
    least_width = max(2.0 * carried, 400.0) if v["carries"] == "wall" else carried
    shear = v["shear"] * 1000.0
    result = {
        "section_limit": limit / 1000.0,
        "utilization": 100.0 * shear / limit,
        "least_height": 1000.0 * v["span"] / 8.0,
        "least_width": least_width,
        "least_steel": percent / 100.0 * b * h,
        "steel_ratio": percent,
        "stirrup_ratio": 100.0 * dense,
        "stirrup_spacing": min(one / (dense * b), 100.0),
        "dense_zone": 1.5 * h,
        "side_bar": 16.0 if v["axial_tension"] == "yes" else 12.0,
    }
    if shear > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The shear force is above the limit of the section. Make the beam wider or higher, or thicken its ends.",
        )
    if h < result["least_height"] * (1.0 - 1e-9):
        ctx.warn("too_low", "The beam should be at least an eighth of its span high.")
    if b < least_width * (1.0 - 1e-9):
        ctx.warn("too_narrow", "The beam is too narrow for the wall or the column that it carries.")
    if v["stirrup_diameter"] < 10.0:
        ctx.warn("stirrups_too_thin", "The stirrups need a diameter of 10 mm or more.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Transfer beam: size, shear limit and least bars (JGJ 3)",
        version="1.0.0",
        summary="Least size, shear limit, least bars and stirrups of a beam that carries a wall or a column of the storeys above, to JGJ 3, 10.2.8, and GB 55008, 4.4.10.",
        keywords=(
            "transfer beam",
            "transfer girder",
            "frame-supported beam",
            "minimum reinforcement",
            "stirrups",
            "JGJ 3",
            "转换梁",
            "框支梁",
            "托柱梁",
            "最小配筋率",
            "加密区箍筋",
        ),
        inputs=(
            positive("shear", "Design shear force, for an earthquake with its seismic factor.", "kN", "V"),
            Param("earthquake", "yes: a load combination with an earthquake.", kind="choice", choices=("yes", "no")),
            Param(
                "seismic_grade",
                "Seismic grade of the beam. special: the class above grade one. other: grade three or four, or no design for earthquakes.",
                kind="choice",
                choices=("special", "one", "two", "other"),
            ),
            positive("span", "Span of the beam.", "m", "l_0"),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            CONCRETE_GRADE,
            Param(
                "carries",
                "wall: a shear wall that ends here. column: a column that ends here.",
                kind="choice",
                choices=("wall", "column"),
            ),
            positive(
                "carried_thickness", "Thickness of this wall, or size of the column across the beam.", "mm", "b_c"
            ),
            Param(
                "axial_tension",
                "Is the beam also in axial tension?",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="usual below walls",
            ),
            STIRRUP_STEEL,
            Param(
                "stirrup_diameter",
                "Diameter of the stirrups.",
                unit="mm",
                symbol="d_v",
                default=10.0,
                default_reason="the least one",
                hard_min=6.0,
                hard_max=25.0,
            ),
            Param(
                "legs",
                "Legs of one set of stirrups.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                default=4,
                default_reason="two closed stirrups",
            ),
        ),
        outputs=(
            Output("section_limit", "Largest shear force of the section.", "kN", "V_max"),
            Output("utilization", "Shear force over this limit.", "percent", "η"),
            Output("least_height", "Least height.", "mm", "h_min"),
            Output("least_width", "Least width.", "mm", "b_min"),
            Output("least_steel", "Least bars at the top and at the bottom, each.", "mm**2", "A_min"),
            Output("steel_ratio", "Their ratio.", "percent", "ρ_min"),
            Output("stirrup_ratio", "Least ratio of the stirrups near the columns.", "percent", "ρ_sv"),
            Output("stirrup_spacing", "Largest spacing of the stirrups there.", "mm", "s"),
            Output("dense_zone", "Length of this zone from the face of the column.", "mm", "l_z"),
            Output("side_bar", "Least diameter of the bars along the web, at most 200 mm apart.", "mm", "d_w"),
        ),
        formulas=(
            "no earthquake: V_max = 0.20·β_c·f_c·b·h_0",
            "earthquake: V_max = 0.15·β_c·f_c·b·h_0/γ_RE, γ_RE = 0.85",
            "η = V/V_max",
            "h_min = l_0/8",
            "wall: b_min = max(2·b_c, 400 mm), column: b_min = b_c",
            "A_min = ρ_min·b·h, ρ_min = 0.60, 0.50, 0.40 % for special, one, two, else 0.30 %",
            "ρ_sv = k·f_t/f_yv, k = 1.3, 1.2, 1.1 for special, one, two, else 0.9",
            "s = n·(π·d_v²/4)/(ρ_sv·b) ≤ 100 mm",
            "l_z = 1.5·h",
            "d_w = 16 mm with axial tension, else 12 mm",
        ),
        assumptions=("The strength in bending, tension and shear is checked with the forces of the analysis.",),
        limitations=(
            SCOPE_WALL,
            "The least bars come from GB 55008, 4.4.10, which replaced JGJ 3, 10.2.7.",
            "A beam below a wall should not be wider than its column.",
            "In axial tension half of the top bars at the supports run through, and all bottom bars reach into the columns.",
            "Also place dense stirrups below a carried column and beside openings of the wall, 1.5 times the height to each side.",
        ),
        sources=(
            jgj3("10.2.8", "Size and shear limit of transfer beams."),
            gb55008("4.4.10", "Least bars and stirrups."),
        ),
        related=(
            "mechanical/R-4307",
            "mechanical/R-3602",
            "mechanical/R-2802",
        ),
        formula=_formula,
    )
)
