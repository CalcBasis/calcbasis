"""mechanical/R-5004 — Design shear force and moment of a concrete wall in an earthquake (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    crushing,
    gb50010,
    jgj3,
)
from ._wall import (
    EDGE_COVER,
    GAMMA,
    GEOMETRY,
    SCOPE_WALL,
    SHORT,
    SLOPE,
    WALL_GRADE,
    ZONE,
    effective_length,
    shear_limit,
)

CALC_ID = "mechanical/R-5004"
BOTTOM = {"one": 1.6, "two": 1.4, "three": 1.2}
SHORT_UPPER = {"one": 1.4, "two": 1.2, "three": 1.1}


def _formula(v, ctx):
    h0 = effective_length(v, CALC_ID)
    grade, bottom = v["seismic_grade"], v["zone"] == "bottom"
    strict = grade == "one" and v["intensity_9"] == "yes" and bottom
    bend = 1.0
    if strict:
        if v["moment_ratio"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: grade one at intensity 9 needs moment_ratio.",
                hint="Moment strength with the real bars and characteristic strengths over the design moment.",
            )
        raise_ = 1.1 * v["moment_ratio"]
    elif bottom:
        raise_ = BOTTOM.get(grade, 1.0)
    else:
        raise_ = 1.3 if grade == "one" else 1.0
        bend = 1.2 if grade == "one" else 1.0
        if v["short_wall"] == "yes":
            raise_ = SHORT_UPPER.get(grade, 1.0)
    pair = 1.25 if v["other_pier_in_tension"] == "yes" and grade != "none" else 1.0
    quake = grade != "none"
    gamma = GAMMA if quake else 1.0
    fc = CONCRETE[v["concrete"]][0]
    limit = shear_limit(v["shear_span_ratio"], quake) * crushing(v["concrete"]) * fc * h0 / gamma / 1000.0
    shear = raise_ * pair * v["shear"]
    result = {
        "design_shear": shear,
        "shear_factor": raise_ * pair,
        "moment_factor": bend * pair,
        "section_limit": limit * v["thickness"],
        "utilization": 100.0 * shear / (limit * v["thickness"]),
        "least_thickness": shear / limit,
    }
    if v["moment"] is not None:
        result["design_moment"] = bend * pair * v["moment"]
    if shear > limit * v["thickness"] * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The shear force is above the limit of the section (7.2.7). The wall must be thicker or longer, or the concrete stronger.",
        )
    if v["short_wall"] == "no" and v["thickness"] <= 300.0 and 4.0 < v["length"] / v["thickness"] <= 8.0:
        ctx.warn(
            "short_wall", "This looks like a short wall (7.1.8). Set short_wall to yes if all its legs are like this."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Design shear force and moment of a concrete wall in an earthquake (JGJ 3)",
        version="1.0.0",
        summary="Raises the shear force and moment of a concrete shear wall by its seismic grade and zone, and compares the shear force with the limit of the section, to JGJ 3, 7.2.2 and 7.2.4 to 7.2.7.",
        keywords=(
            "shear wall design shear",
            "capacity design",
            "amplification factor",
            "section limit",
            "剪力墙剪力设计值",
            "剪力增大系数",
            "底部加强部位",
            "剪压比",
            "短肢剪力墙",
            "JGJ 3",
        ),
        inputs=(
            positive("shear", "Shear force of the load combination, before any factor.", "kN", "V_w"),
            not_negative("moment", "Moment of the load combination, before any factor.", "kN*m", "M_w", False),
            WALL_GRADE,
            ZONE,
            *GEOMETRY,
            EDGE_COVER,
            SLOPE,
            CONCRETE_GRADE,
            SHORT,
            Param(
                "intensity_9",
                "yes: the site has intensity 9.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most places have less",
            ),
            positive(
                "moment_ratio",
                "Moment strength with the real bars, characteristic strengths and γ_RE, over the design moment. Only for grade one at intensity 9.",
                "1",
                "r_M",
                False,
            ),
            Param(
                "other_pier_in_tension",
                "yes: one of two coupled walls, and the other one is in tension.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no pull in the other wall",
            ),
        ),
        outputs=(
            Output("design_shear", "Design shear force.", "kN", "V"),
            Output("shear_factor", "Factor on the shear force.", "1", "k_V"),
            Output("moment_factor", "Factor on the moment.", "1", "k_M"),
            Output("design_moment", "Design moment. Left out without a moment.", "kN*m", "M"),
            Output("section_limit", "Largest shear force for this section.", "kN", "V_max"),
            Output("utilization", "Design shear force over the limit of the section.", "percent", "η"),
            Output("least_thickness", "Thickness at which the limit is just met.", "mm", "b_n"),
        ),
        formulas=(
            "V = k_V·V_w, M = k_M·M_w",
            "bottom zone: k_V = 1.6, 1.4, 1.2 for grades one, two, three; 1.0 for four",
            "bottom zone, grade one at intensity 9: k_V = 1.1·r_M",
            "above it: k_V = 1.3 and k_M = 1.2 for grade one, else 1.0; short walls k_V = 1.4, 1.2, 1.1 for one, two, three",
            "other wall of a pair in tension: k_V and k_M times 1.25",
            "V_max = k_s·β_c·f_c·b_w·h_w0/γ_RE, k_s = 0.20 for λ > 2.5, else 0.15, γ_RE = 0.85",
            "without an earthquake V_max = 0.25·β_c·f_c·b_w·h_w0",
            "η = V/V_max, b_n = b_w·V/V_max, h_w0 = h_w − a'_s",
        ),
        assumptions=("The forces come from an elastic analysis of the whole building.",),
        limitations=(
            SCOPE_WALL,
            "A short wall of grade one above the bottom zone gets 1.4 for the shear force and 1.2 for the moment.",
            "The extra strict class above grade one is not covered.",
        ),
        sources=(
            jgj3(
                "7.2.2, 7.2.4 to 7.2.7, 7.1.8", "Factors on shear force and moment of walls, and limit of the section."
            ),
            gb50010("6.3.1", "Factor for high strength concrete."),
        ),
        related=(
            "mechanical/R-5001",
            "mechanical/R-5003",
            "mechanical/R-5101",
        ),
        formula=_formula,
    )
)
