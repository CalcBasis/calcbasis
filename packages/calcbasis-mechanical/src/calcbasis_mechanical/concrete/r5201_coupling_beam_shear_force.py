"""mechanical/R-5201 — Design shear force of a coupling beam (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    crushing,
    gb50010,
    jgj3,
)
from ._wall import (
    GAMMA,
    SCOPE_WALL,
    WALL_GRADE,
    coupling_limit,
)

CALC_ID = "mechanical/R-5201"


def _formula(v, ctx):
    b, h, h0, span = v["width"], v["height"], v["effective_depth"], v["clear_span"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    slender = span / h
    grade = v["seismic_grade"]
    quake = grade != "none"
    moments = v["left_moment"] + v["right_moment"]
    if grade in ("four", "none"):
        if v["shear"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: grade {grade} needs shear.",
                hint="Shear force of the load combination, it is used without a factor.",
            )
        factor, demand = 1.0, v["shear"]
    else:
        factor = 1.1 if grade == "one" and v["intensity_9"] == "yes" else {"one": 1.3, "two": 1.2, "three": 1.1}[grade]
        demand = factor * moments * 1000.0 / span + v["gravity_shear"]
        if v["shear"] is not None and v["shear"] > demand:
            ctx.warn(
                "combination_governs",
                "The shear force of the load combination is above the one from the end moments, so it is used.",
            )
            demand = v["shear"]
    gamma = GAMMA if quake else 1.0
    limit = (
        coupling_limit(slender, quake) * crushing(v["concrete"]) * CONCRETE[v["concrete"]][0] * b * h0 / gamma / 1000.0
    )
    result = {
        "design_shear": demand,
        "shear_factor": factor,
        "moment_share": factor * moments * 1000.0 / span,
        "section_limit": limit,
        "utilization": 100.0 * demand / limit,
        "span_ratio": slender,
    }
    if demand > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The shear force is above the limit of the section (7.2.22). A lower beam draws less force, see 7.2.26.",
        )
    if slender >= 5.0:
        ctx.warn("frame_beam", "From a span of five times the height, 7.1.3 asks for the rules of a frame beam.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Design shear force of a coupling beam (JGJ 3)",
        version="1.0.0",
        summary="Design shear force of a concrete coupling beam between shear walls from its end moments, and the limit of its section, to JGJ 3, 7.2.21 and 7.2.22.",
        keywords=(
            "coupling beam",
            "link beam",
            "capacity design",
            "shear wall opening",
            "连梁",
            "连梁剪力设计值",
            "强剪弱弯",
            "连梁剪压比",
            "JGJ 3",
        ),
        inputs=(
            WALL_GRADE,
            not_negative(
                "left_moment",
                "Moment at the left end, turning the same way as the one at the right end. For grade one at intensity 9 the strength with the real bars.",
                "kN*m",
                "M_l",
            ),
            not_negative("right_moment", "Moment at the right end.", "kN*m", "M_r"),
            positive("clear_span", "Clear span between the walls.", "mm", "l_n"),
            zero(
                "gravity_shear",
                "Shear force at the end from gravity, as for a simple beam.",
                "kN",
                "V_Gb",
                "small beside the share of the moments",
            ),
            not_negative(
                "shear",
                "Shear force of the load combination. Needed for grade four and without an earthquake.",
                "kN",
                "V_b",
                False,
            ),
            positive("width", "Width of the beam, mostly the thickness of the wall.", "mm", "b_b"),
            positive("height", "Height of the beam.", "mm", "h_b"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_b0"
            ),
            CONCRETE_GRADE,
            Param(
                "intensity_9",
                "yes: the site has intensity 9.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most places have less",
            ),
        ),
        outputs=(
            Output("design_shear", "Design shear force.", "kN", "V"),
            Output("shear_factor", "Factor on the end moments.", "1", "η_vb"),
            Output("moment_share", "Shear force from the end moments.", "kN", "V_M"),
            Output("section_limit", "Largest shear force for this section.", "kN", "V_max"),
            Output("utilization", "Design shear force over that limit.", "percent", "η"),
            Output("span_ratio", "Clear span over height.", "1", "r_b"),
        ),
        formulas=(
            "V = η_vb·(M_l + M_r)/l_n + V_Gb, V_M = η_vb·(M_l + M_r)/l_n, V at least V_b",
            "η_vb = 1.3, 1.2, 1.1 for grades one, two, three; 1.1 for grade one at intensity 9 with the real strengths",
            "grade four and no earthquake: V = V_b",
            "V_max = k_s·β_c·f_c·b_b·h_b0/γ_RE, k_s = 0.20 for r_b > 2.5, else 0.15, γ_RE = 0.85",
            "without an earthquake V_max = 0.25·β_c·f_c·b_b·h_b0",
            "r_b = l_n/h_b, η = V/V_max",
        ),
        assumptions=("Both ends bend the same way round, as when the walls sway.",),
        limitations=(
            SCOPE_WALL,
            "If the section is too small, a lower beam, a slit at half height or crossed bars can help (7.2.26, 9.3.8).",
        ),
        sources=(
            jgj3("7.2.21, 7.2.22, 7.1.3", "Design shear force and section limit of coupling beams."),
            gb50010("6.3.1", "Factor for high strength concrete."),
        ),
        related=(
            "mechanical/R-5202",
            "mechanical/R-5203",
            "mechanical/R-2801",
        ),
        formula=_formula,
    )
)
