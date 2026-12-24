"""mechanical/R-5106 — Short-leg shear walls (JGJ 3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    jgj3,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-5106"


def _formula(v, ctx):
    t, grade, bottom = v["thickness"], v["seismic_grade"], v["zone"] == "bottom"
    ratio = v["longest_leg"] / t
    short = t <= 300.0 and 4.0 < ratio <= 8.0
    least = 200.0 if bottom else 180.0
    strict = grade in ("one", "two")
    percent = (1.2 if strict else 1.0) if bottom else (1.0 if strict else 0.8)
    result = {
        "short_leg": 1.0 if short else 0.0,
        "leg_ratio": ratio,
        "least_thickness": least,
        "steel_ratio": percent,
        "needed_steel": percent / 100.0 * v["wall_area"],
        "shear_factor": (
            {"one": 1.6, "two": 1.4, "three": 1.2} if bottom else {"one": 1.4, "two": 1.2, "three": 1.1}
        ).get(grade, 1.0),
    }
    if not short:
        ctx.warn("not_short_leg", "This is not a short-leg wall. The other values count only for short-leg walls.")
        if ratio <= 4.0:
            ctx.warn("column", "With a ratio of 4 or less the wall should be designed as a frame column (7.1.7).")
    if short and t < least:
        ctx.warn("too_thin", "The wall is thinner than 7.2.2 allows.")
    if grade != "four":
        limit = {"one": 0.45, "two": 0.50, "three": 0.55}[grade] - (0.1 if v["straight"] == "yes" else 0.0)
        result["axial_limit"] = limit
        if v["axial_ratio"] is not None:
            result["axial_utilization"] = 100.0 * v["axial_ratio"] / limit
            if short and v["axial_ratio"] > limit * (1.0 + 1e-9):
                ctx.warn("axial_ratio_too_high", "The axial force ratio is above the limit for short-leg walls.")
    if v["straight"] == "yes" and short:
        ctx.warn("straight", "A short-leg wall should not be a plain straight one. Give it flanges.")
    if v["given_steel"] is not None:
        result["steel_utilization"] = 100.0 * result["needed_steel"] / v["given_steel"]
        if short and v["given_steel"] < result["needed_steel"] * (1.0 - 1e-9):
            ctx.warn("too_little_steel", "The upright bars are too few.")
    if v["moment_share"] is not None:
        many = v["moment_share"] >= 30.0
        result["many_short_legs"] = 1.0 if many else 0.0
        if v["moment_share"] > 50.0:
            ctx.warn("too_many_short_legs", "Short-leg walls should not take more than half of the overturning moment.")
        if many:
            if v["intensity"] == "9":
                ctx.warn("not_allowed", "At intensity 9 a building must not have many short-leg walls.")
            elif v["intensity"] in ("7", "8_020g", "8_030g"):
                high = {"7": 100.0, "8_020g": 80.0, "8_030g": 60.0}[v["intensity"]]
                result["largest_building"] = high
                if v["building_height"] is not None and v["building_height"] > high:
                    ctx.warn("building_too_high", "The building is too high for so many short-leg walls.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Short-leg shear walls (JGJ 3)",
        version="1.0.0",
        summary="Tells whether a wall is a short-leg wall, gives its least thickness, bars and factors, and checks the share of such walls in the overturning moment, to JGJ 3, 7.1.8 and 7.2.2.",
        keywords=(
            "short-leg shear wall",
            "short pier wall",
            "wall layout",
            "minimum reinforcement",
            "earthquake",
            "JGJ 3",
            "短肢剪力墙",
            "墙肢高厚比",
            "倾覆力矩",
            "最小配筋率",
            "轴压比限值",
        ),
        inputs=(
            positive("thickness", "Thickness of the wall.", "mm", "b_w"),
            positive("longest_leg", "Length of the leg with the largest ratio of length to thickness.", "mm", "h_w"),
            positive("wall_area", "Area of the whole wall section with all legs.", "mm**2", "A_w"),
            Param(
                "seismic_grade",
                "Seismic grade, one is the strictest.",
                kind="choice",
                choices=("one", "two", "three", "four"),
            ),
            Param(
                "zone",
                "bottom: the strengthened zone at the foot of the wall (R-5101). upper: above it.",
                kind="choice",
                choices=("bottom", "upper"),
            ),
            Param(
                "straight",
                "Is it a plain straight wall without flanges?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="legs in two directions",
            ),
            positive("axial_ratio", "Axial force ratio of the wall, from R-5102.", "1", "μ_N", False),
            positive("given_steel", "Area of all upright bars, for a check.", "mm**2", "A_s", False),
            positive(
                "moment_share",
                "Share of all short-leg walls in the overturning moment at the base.",
                "percent",
                "p_M",
                False,
            ),
            Param(
                "intensity",
                "Seismic intensity, with the ground acceleration for intensity 8.",
                kind="choice",
                choices=("6", "7", "8_020g", "8_030g", "9"),
                default="7",
                default_reason="a common value",
            ),
            positive("building_height", "Height of the building.", "m", "H", False),
        ),
        outputs=(
            Output("short_leg", "1 for a short-leg wall, else 0.", "1", "k_s"),
            Output("leg_ratio", "Length over thickness.", "1", "r_w"),
            Output("least_thickness", "Least thickness.", "mm", "b_min"),
            Output("steel_ratio", "Least ratio of all upright bars.", "percent", "ρ_min"),
            Output("needed_steel", "Least area of all upright bars.", "mm**2", "A_min"),
            Output("steel_utilization", "Least bars over the given bars.", "percent", "η_s"),
            Output("shear_factor", "Factor on the shear force.", "1", "k_V"),
            Output("axial_limit", "Limit of the axial force ratio.", "1", "μ_lim"),
            Output("axial_utilization", "Axial force ratio over its limit.", "percent", "η_N"),
            Output("many_short_legs", "1 if the building has many short-leg walls, else 0.", "1", "k_m"),
            Output("largest_building", "Largest height of a building with many short-leg walls.", "m", "H_max"),
        ),
        formulas=(
            "r_w = h_w/b_w, k_s = 1 for 4 < r_w ≤ 8 and b_w ≤ 300 mm",
            "b_min = 200 mm at the bottom, 180 mm above",
            "ρ_min = 1.2 % at the bottom and 1.0 % above for grades one and two, 1.0 % and 0.8 % for three and four",
            "A_min = ρ_min·A_w, η_s = A_min/A_s",
            "k_V = 1.6, 1.4, 1.2 at the bottom, 1.4, 1.2, 1.1 above, for grades one to three",
            "μ_lim = 0.45, 0.50, 0.55 for grades one to three, 0.1 less for a straight wall",
            "η_N = μ_N/μ_lim",
            "k_m = 1 for p_M ≥ 30 %",
            "H_max = 100, 80, 60 m for intensity 7, 8 (0.20 g), 8 (0.30 g)",
        ),
        assumptions=("A wall with openings and stiff coupling beams does not count leg by leg.",),
        limitations=(
            SCOPE_WALL,
            "At intensity 9 the shear factor of a wall of grade one at the bottom comes from its real bars, see R-5004.",
            "The thickness must also meet 7.2.1, see R-5105.",
            "A high building of class B should have no short-leg walls.",
        ),
        sources=(
            jgj3("7.1.8", "Short-leg walls: definition, share and height of the building."),
            jgj3("7.2.2", "Design of short-leg walls."),
            jgj3("7.2.6 and 7.1.7", "Shear factors at the bottom, and walls that count as columns."),
        ),
        related=(
            "mechanical/R-5004",
            "mechanical/R-5102",
            "mechanical/R-5105",
        ),
        formula=_formula,
    )
)
