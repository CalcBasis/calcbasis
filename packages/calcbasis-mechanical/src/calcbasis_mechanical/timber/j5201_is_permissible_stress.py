"""mechanical/J-5201 — permissible stresses of structural timber (IS 883)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, is883, on_line

CALC_ID = "mechanical/J-5201"


# Table 9, grade I, inside: bending, horizontal shear, shear along the grain, compression along and across it, E
_GROUPS = {
    "A": (18.0, 1.05, 1.5, 11.7, 4.0, 12600.0),
    "B": (12.0, 0.64, 0.91, 7.8, 2.5, 9800.0),
    "C": (8.5, 0.49, 0.70, 4.9, 1.1, 5600.0),
}
_GRADES = {"select": 1.16, "grade_1": 1.0, "grade_2": 0.84}
_PLACES = {"inside": 1.0, "outside": 5.0 / 6.0, "wet": 2.0 / 3.0}
_DURATIONS = {"normal": 1.0, "two_months": 1.15, "seven_days": 1.25, "wind_earthquake": 1.33, "impact": 2.0}
_SLOPES = (10.0, 12.0, 14.0, 15.0)  # Table 10


def _formula(v, ctx):
    bending, horizontal, along, squash, bearing, modulus = _GROUPS[v["group"]]
    slope = min(v["grain_slope"], 15.0)
    beams = on_line(slope, _SLOPES, (0.80, 0.90, 0.98, 1.0))
    posts = on_line(slope, _SLOPES, (0.74, 0.82, 0.87, 1.0))
    duration = _DURATIONS[v["duration"]]
    common = _GRADES[v["grade"]] * duration
    if v["low_durability"] == "yes" and v["location"] != "inside":
        common *= 0.8
    place = common * _PLACES[v["location"]]
    return {
        "bending_strength": bending * place * beams,
        "compressive_strength": squash * place * posts,
        "bearing_strength": bearing * place * beams,
        "shear_strength": horizontal * common * beams,
        "shear_along_grain": along * common * beams,
        "modulus": modulus,
        "column_modulus": duration * modulus,
        "slope_factor": beams,
        "column_slope_factor": posts,
        "duration_factor": duration,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Permissible stresses of structural timber (IS 883)",
        version="1.0.0",
        summary="Permissible stresses of the timber groups A, B and C with the factors for grade, location, durability, slope of grain and duration of load.",
        keywords=(
            "permissible stress",
            "working stress",
            "timber group",
            "grade",
            "slope of grain",
            "duration of load",
            "容许应力",
            "修正系数",
            "纹理斜度",
            "荷载持续时间",
            "IS 883",
            "timber",
            "India",
            "permissible stress",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param(
                "group",
                "Group of the species in Table 1: A is the strongest, for example sal; teak is in group B or C by its origin.",
                kind="choice",
                choices=("A", "B", "C"),
            ),
            Param(
                "grade",
                "Grade of the timber.",
                kind="choice",
                choices=("select", "grade_1", "grade_2"),
                required=False,
                default="grade_1",
                default_reason="the grade of the table",
            ),
            Param(
                "location",
                "inside, outside or wet.",
                kind="choice",
                choices=("inside", "outside", "wet"),
                required=False,
                default="inside",
                default_reason="a dry building",
            ),
            Param(
                "low_durability",
                "yes: timber of low durability, treated. Lowers the stresses outside and in wet places.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="durable timber",
            ),
            Param(
                "grain_slope",
                "Slope of the grain as 1 in this number, for timber that is not graded.",
                symbol="s",
                required=False,
                default=15.0,
                default_reason="graded timber, 1 in 15 or flatter",
                hard_min=10.0,
            ),
            Param(
                "duration",
                "Shortest load in the combination. normal: continuous.",
                kind="choice",
                choices=("normal", "two_months", "seven_days", "wind_earthquake", "impact"),
                required=False,
                default="normal",
                default_reason="permanent load",
            ),
        ),
        outputs=(
            Output(
                "bending_strength", "Permissible bending stress; the same for tension along the grain.", "MPa", "f_b"
            ),
            Output("compressive_strength", "Permissible compression along the grain.", "MPa", "f_cp"),
            Output("bearing_strength", "Permissible compression across the grain.", "MPa", "f_cn"),
            Output("shear_strength", "Permissible horizontal shear, for beams.", "MPa", "f_h"),
            Output("shear_along_grain", "Permissible shear along the grain, for all else.", "MPa", "f_hg"),
            Output("modulus", "Modulus of elasticity, for deflection.", "MPa", "E"),
            Output("column_modulus", "Modulus of elasticity for columns, with the factor for duration.", "MPa", "E_c"),
            Output("slope_factor", "Factor for the slope of grain in beams and ties.", "1", "K_1"),
            Output("column_slope_factor", "The same for posts and columns.", "1", "K_1c"),
            Output("duration_factor", "Factor for the duration of load.", "1", "K_2"),
        ),
        formulas=(
            "f = f_group·K_G·K_L·K_1·K_2",
            "K_G = 1.16 (select), 1.0 (grade I), 0.84 (grade II)",
            "K_L = 1, 5/6 (outside), 2/3 (wet), times 0.8 with low durability",
            "K_2 = 1.0, 1.15, 1.25, 1.33, 2.0 (Table 11)",
            "E_c = K_2·E",
        ),
        assumptions=(
            "The timber is of high or moderate durability, or is treated.",
            "Between the slopes of Table 10 the factor runs on a straight line.",
            "Compression across the grain takes the slope factor of beams, since the code names no other.",
        ),
        limitations=(
            IS_SCOPE,
            "These are the lowest values of each group. The species in Table 1 mostly have higher ones, which may be used with the same factors.",
            "Check the section for the permanent load alone too, with a duration factor of 1.",
        ),
        sources=(
            is883(
                "6.2, 6.3, 6.4, Tables 9, 10 and 11",
                "Stresses of the groups and their factors. The equations were read from a scan of the 1994 edition; the text of 2016 has the same clauses.",
            ),
        ),
        related=(
            "mechanical/J-6601",
            "mechanical/J-6604",
            "mechanical/J-5001",
        ),
        formula=_formula,
    )
)
