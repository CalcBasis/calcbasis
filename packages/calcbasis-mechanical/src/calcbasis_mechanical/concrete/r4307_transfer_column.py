"""mechanical/R-4307 — Forces and sizes of a transfer column (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    crushing,
    gb55008,
    jgj3,
)
from ._wall import GAMMA, SCOPE_WALL

CALC_ID = "mechanical/R-4307"
AXIAL = {"one": 1.5, "two": 1.2}
BEND = {"one": 1.5, "two": 1.3}


def _formula(v, ctx):
    grade = v["seismic_grade"]
    corner = 1.1 if v["corner"] == "yes" else 1.0
    bend = BEND.get(grade, 1.0) * corner
    side = v["side"]
    result = {
        "design_axial": v["gravity_force"] + AXIAL.get(grade, 1.0) * v["quake_force"],
        "axial_factor": AXIAL.get(grade, 1.0),
        "design_moment": bend * v["moment"],
        "moment_factor": bend,
        "least_width": 450.0,
        "least_depth": max(1000.0 * v["beam_span"] / 12.0, 450.0),
        "tie_spacing": min(100.0, 6.0 * v["bar_diameter"]),
        "least_tie_volume": 1.5,
    }
    if grade not in BEND:
        ctx.warn(
            "no_factor",
            "10.2.11 names no factors on force and moment for this grade. The rules of an ordinary column count (R-4301).",
        )
    if v["frame_supported"] == "yes":
        if v["base_shear"] is None or v["column_shear"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: frame_supported needs base_shear and column_shear.",
                hint="Characteristic shear forces from the earthquake.",
            )
        few = v["frame_storeys"] <= 2
        count = v["column_count"]
        share = (0.02 if few else 0.03) if count <= 10 else (0.20 if few else 0.30) / count
        least = share * v["base_shear"]
        factor = max(least / v["column_shear"], 1.0) if v["column_shear"] > 0.0 else 1.0
        result.update({"least_shear": least, "shear_factor": factor, "adjusted_shear": max(least, v["column_shear"])})
    if v["design_shear"] is not None:
        shear = corner * v["design_shear"]
        limit = (
            0.15
            * crushing(v["concrete"])
            * CONCRETE[v["concrete"]][0]
            * v["width"]
            * v["effective_depth"]
            / GAMMA
            / 1000.0
        )
        result.update({"raised_shear": shear, "section_limit": limit, "utilization": 100.0 * shear / limit})
        if shear > limit * (1.0 + 1e-9):
            ctx.warn(
                "section_too_small",
                "The shear force is above the limit of the section. Make the column larger or use stronger concrete.",
            )
    if v["width"] < 450.0 * (1.0 - 1e-9) or side < result["least_depth"] * (1.0 - 1e-9):
        ctx.warn("column_too_small", "The column is smaller than 10.2.11 asks for.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Forces and sizes of a transfer column (JGJ 3)",
        version="1.0.0",
        summary="Raises the axial force, moments and shear force of a column below a transfer beam for earthquakes, and gives its least size and ties, to JGJ 3, 10.2.11 and 10.2.17.",
        keywords=(
            "transfer column",
            "frame-supported column",
            "amplification",
            "soft storey",
            "earthquake",
            "JGJ 3",
            "转换柱",
            "框支柱",
            "内力调整",
            "轴力增大系数",
            "框支层剪力",
        ),
        inputs=(
            Param(
                "seismic_grade",
                "Seismic grade, one is the strictest.",
                kind="choice",
                choices=("one", "two", "three", "four"),
            ),
            not_negative("gravity_force", "Design axial force from gravity, with its load factor.", "kN", "N_G"),
            not_negative("quake_force", "Design axial force from the earthquake, with its load factor.", "kN", "N_E"),
            not_negative(
                "moment",
                "Design moment at the end next to the transfer beam, or at the foot of the lowest storey, from the load combination.",
                "kN*m",
                "M_0",
            ),
            Param(
                "corner",
                "Is this a corner column?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an inner or edge column",
            ),
            positive("width", "Width of the column.", "mm", "b"),
            positive("side", "Depth of the column in the direction of the beam.", "mm", "h"),
            positive("effective_depth", "Effective depth of the column.", "mm", "h_0"),
            CONCRETE_GRADE,
            positive("beam_span", "Span of the transfer beam.", "m", "L_b"),
            positive("bar_diameter", "Diameter of the bars along the column.", "mm", "d"),
            not_negative(
                "design_shear",
                "Design shear force with its seismic factor (R-4302), before the factor for corner columns.",
                "kN",
                "V_0",
                False,
            ),
            Param(
                "frame_supported",
                "Does the column stand below walls that end here (a building with some frame-supported walls)?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="columns that carry columns",
            ),
            not_negative(
                "base_shear", "Characteristic seismic shear force at the base of the building.", "kN", "V_b", False
            ),
            not_negative(
                "column_shear",
                "Characteristic seismic shear force of this column from the analysis.",
                "kN",
                "V_c",
                False,
            ),
            Param(
                "column_count",
                "Number of such columns in the storey.",
                whole=True,
                unit="1",
                symbol="n_c",
                hard_min=1,
                default=10,
                default_reason="up to ten columns",
            ),
            Param(
                "frame_storeys",
                "Number of storeys with such columns at the bottom of the building.",
                whole=True,
                unit="1",
                symbol="n_s",
                hard_min=1,
                default=1,
                default_reason="one open storey",
            ),
        ),
        outputs=(
            Output("design_axial", "Axial force for the strength check.", "kN", "N"),
            Output("axial_factor", "Factor on the force from the earthquake.", "1", "k_N"),
            Output("design_moment", "Moment for the strength check.", "kN*m", "M"),
            Output("moment_factor", "Factor on the moment.", "1", "k_M"),
            Output("raised_shear", "Shear force for the strength check.", "kN", "V"),
            Output("section_limit", "Largest shear force of the section.", "kN", "V_max"),
            Output("utilization", "Shear force over this limit.", "percent", "η"),
            Output("least_shear", "Least characteristic shear force of one column.", "kN", "V_min"),
            Output("adjusted_shear", "Characteristic shear force that counts.", "kN", "V_c1"),
            Output(
                "shear_factor",
                "Factor on the characteristic shear force and on the moments that belong to it.",
                "1",
                "k_V",
            ),
            Output("least_width", "Least width of the column.", "mm", "b_min"),
            Output("least_depth", "Least depth of the column.", "mm", "h_min"),
            Output("tie_spacing", "Largest spacing of the ties, over the whole height.", "mm", "s_max"),
            Output("least_tie_volume", "Least amount of ties by volume.", "percent", "ρ_v"),
        ),
        formulas=(
            "N = N_G + k_N·N_E, k_N = 1.5, 1.2 for grade one, two",
            "M = k_M·M_0, k_M = 1.5, 1.3 for grade one, two, 1.1 times as much for a corner column",
            "V = V_0, 1.1·V_0 for a corner column",
            "V_max = 0.15·β_c·f_c·b·h_0/γ_RE, γ_RE = 0.85, η = V/V_max",
            "n_c ≤ 10: V_min = 2 % of V_b for n_s ≤ 2, 3 % for more",
            "n_c > 10: V_min = 20 % of V_b/n_c for n_s ≤ 2, 30 % for more",
            "V_c1 = max(V_c, V_min), k_V = V_c1/V_c",
            "b_min = 450 mm, h_min = max(L_b/12, 450 mm)",
            "s_max = min(100 mm, 6·d), ρ_v = 1.5 %",
        ),
        assumptions=("The columns of the storey share the shear force evenly if there are more than ten.",),
        limitations=(
            SCOPE_WALL,
            "For the axial force ratio use the force without the factor k_N.",
            "If the least shear force governs, raise the moments of the column and of its frame beams too, but not the axial force.",
            "The characteristic value for the ties must be 0.02 above that of an ordinary column (GB 55008, 4.4.11), see R-4306.",
            "The extra strict class above grade one is not covered.",
        ),
        sources=(
            jgj3("10.2.11", "Sizes, factors and section limit of transfer columns."),
            jgj3("10.2.17", "Least shear force of frame-supported columns."),
            gb55008("4.4.11", "Ties of transfer columns."),
        ),
        related=(
            "mechanical/R-4301",
            "mechanical/R-4302",
            "mechanical/R-5404",
        ),
        formula=_formula,
    )
)
