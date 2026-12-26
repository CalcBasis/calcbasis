"""mechanical/J-9304 — safety grade of an existing timber member (GB 50292)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..masonry._common import gb50292
from ._common import missing

CALC_ID = "mechanical/J-9304"


_STRENGTH = {"main": (1.0, 0.95, 0.90), "other": (1.0, 0.90, 0.85)}  # Table 5.5.2
_SPAN = {"truss": (None, 200.0), "beam": (3000.0, 150.0), "joist": (2400.0, 120.0), "rafter": (None, 100.0)}
_GRAIN = {"tension": 0.10, "bending": 0.15, "compression": 0.20}


def _formula(v, ctx):
    out, grades, uses = {}, [], []
    if v["capacity_ratio"] is not None:
        steps = _STRENGTH[v["role"]]
        out["capacity_grade"] = 1.0 + sum(v["capacity_ratio"] < step * (1.0 - 1e-9) for step in steps)
        grades.append(out["capacity_grade"])
    if v["deflection"] is not None:
        square, plain = _SPAN[v["deflection_kind"]]
        if v["span"] is None or (square and v["depth"] is None):
            raise missing(CALC_ID, "the deflection needs span, and depth for beams and joists.", "Give span and depth.")
        length = 1000.0 * v["span"]
        limit = length / plain
        if square:
            limit = min(limit, length**2 / (square * v["depth"]))
        out["deflection_limit"] = limit
        uses.append(v["deflection"] / limit)
    if v["bow"] is not None:
        if v["bow_length"] is None:
            raise missing(CALC_ID, "the bow needs bow_length.", "Give the free length of the post or the span.")
        out["bow_limit"] = 1000.0 * v["bow_length"] / (200.0 if v["bow_kind"] == "column" else 150.0)
        uses.append(v["bow"] / out["bow_limit"])
    if v["grain_slope"] is not None:
        uses.append(v["grain_slope"] / _GRAIN[v["stress_kind"]])
    if v["rot_share"] is not None:
        uses.append(v["rot_share"] / (0.10 if v["pile"] == "yes" else 0.05))
    signs = [name for name in ("heart_rot", "insects", "damp_enclosed") if v[name] == "yes"]
    if not grades and not uses and not signs:
        raise missing(CALC_ID, "nothing to grade.", "Give at least one result of the survey.")
    if uses:
        out["limits_used"] = max(uses)
        grades.append(3.0 if max(uses) > 1.0 + 1e-9 else 1.0)
    if signs:
        grades.append(3.0)
    out["grade"] = max(grades)
    if grades and max(grades[1:] if "capacity_grade" in out else grades, default=1.0) >= 3.0:
        ctx.warn(
            "grade_c_or_d",
            "A limit is passed or damage was found: grade c, or d if it is severe. The surveyor decides.",
        )
    if out.get("capacity_grade", 1.0) >= 3.0:
        ctx.warn("too_weak", "The strength is below the level of grade b: the member needs measures.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Safety grade of an existing timber member (GB 50292)",
        version="1.0.0",
        summary="Grades an existing timber member for safety from its strength, deflection, side bow, slope of grain, rot and insects, and takes the worst.",
        keywords=(
            "existing timber",
            "appraisal",
            "safety grade",
            "rot",
            "decay",
            "slope of grain",
            "insect attack",
            "木构件鉴定",
            "安全性评级",
            "腐朽",
            "虫蛀",
            "斜纹",
            "GB 50292",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "role",
                "main: main member or joint. other: secondary member.",
                kind="choice",
                choices=("main", "other"),
                required=False,
                default="main",
                default_reason="the stricter limits",
            ),
            Param(
                "capacity_ratio",
                "Resistance over design load effect, R/(γ_0·S), with the section that is left.",
                symbol="r_R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "deflection_kind",
                "truss: trusses. beam: main beams. joist: joists and purlins. rafter: rafters.",
                kind="choice",
                choices=("truss", "beam", "joist", "rafter"),
                required=False,
                default="beam",
                default_reason="a main beam",
            ),
            Param(
                "span",
                "Span of the member. Needed with a deflection.",
                unit="m",
                symbol="l_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the section, for beams, joists and purlins.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("deflection", "Measured deflection.", unit="mm", symbol="w", required=False, hard_min=0.0),
            Param(
                "bow_kind",
                "column: posts and other compressed members. beam: rectangular beams.",
                kind="choice",
                choices=("column", "beam"),
                required=False,
                default="column",
                default_reason="a post",
            ),
            Param(
                "bow_length",
                "Free length of the post, or span of the beam. Needed with a bow.",
                unit="m",
                symbol="l_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("bow", "Measured bow sideways.", unit="mm", symbol="e", required=False, hard_min=0.0),
            Param(
                "stress_kind",
                "Kind of stress, for the slope of grain: tension, bending (also with compression off the axis) or compression.",
                kind="choice",
                choices=("tension", "bending", "compression"),
                required=False,
                default="bending",
                default_reason="a beam",
            ),
            Param(
                "grain_slope",
                "Slope of the grain or of slanting cracks, rise over run.",
                symbol="ρ",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "rot_share",
                "Rotten area over the original area of the section.",
                symbol="r_d",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "pile",
                "The member is a timber pile.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a member above ground",
            ),
            Param(
                "heart_rot",
                "Rot in the heart of the member.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="none found",
            ),
            Param(
                "insects",
                "New holes of insects, or hollow sound or cavities found by instruments.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="none found",
            ),
            Param(
                "damp_enclosed",
                "The member or its joint is walled in and has become damp.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="open and dry",
            ),
        ),
        outputs=(
            Output("grade", "Worst grade: 1 = a, 2 = b, 3 = c, 4 = d.", "1", "g"),
            Output("capacity_grade", "Grade for strength.", "1", "g_R"),
            Output(
                "limits_used",
                "Largest use of the limits for deflection, bow, slope of grain and rot. Above 1 the member falls into grade c or d.",
                "1",
                "u",
            ),
            Output("deflection_limit", "Limit of the deflection.", "mm", "w_lim"),
            Output("bow_limit", "Limit of the bow.", "mm", "e_lim"),
        ),
        formulas=(
            "a, b, c for r_R ≥ 1.00, 0.95, 0.90 (main) or 1.00, 0.90, 0.85 (other), else d",
            "w_lim = l_0/200 (truss), min(l_0²/(3000·h), l_0/150) (beam), min(l_0²/(2400·h), l_0/120) (joist), l_0/100 (rafter)",
            "e_lim = l_c/200 (column) or l_c/150 (beam)",
            "ρ ≤ 10 % (tension), 15 % (bending), 20 % (compression); r_d ≤ 5 %, piles 10 %",
        ),
        assumptions=(
            "Items without a survey result are left out. The grade is that of the items given.",
            "Passing one of the limits means grade c or d; 3 stands for the better of the two.",
        ),
        limitations=(
            "Follows GB 50292-2015, section 5.5. GB 55021-2021 applies on top since 2022 and has replaced clause 5.5.3, on details of construction.",
            "Details of construction, such as joints and slenderness, are graded by eye with the code (5.5.3).",
            "The grade of an item that keeps its limit counts as a here; the surveyor may give b.",
            "For historic buildings see GB/T 50165 as well.",
        ),
        sources=(
            gb50292("5.5.2 and 5.5.4 to 5.5.6", "Tables 5.5.2, 5.5.4 and 5.5.6 and the slopes of grain of 5.5.5."),
        ),
        related=(
            "mechanical/J-9301",
            "mechanical/J-6101",
            "mechanical/J-6002",
            "mechanical/J-4504",
        ),
        formula=_formula,
    )
)
