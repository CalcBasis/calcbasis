"""mechanical/G-1405 — width-to-thickness grade S1 to S5 of section plates, GB 50017 table 3.5.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1405"

# part: limits for S1..S4 as multiples of ε_k (ε_k² for tubes), then the S5 limit as a plain number or None
LIMITS = {
    "h_flange": ((9.0, 11.0, 13.0, 15.0), 20.0),
    "h_web_beam": ((65.0, 72.0, 93.0, 124.0), 250.0),
    "h_web_beam_column": (None, 250.0),
    "box_wall_beam_column": ((30.0, 35.0, 40.0, 45.0), None),
    "box_flange_beam": ((25.0, 32.0, 37.0, 42.0), None),
    "tube": ((50.0, 70.0, 90.0, 100.0), None),
}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="3.5.1 and table 3.5.1",
    note="Width-to-thickness grades S1 to S5 of the plates of beams and of beam-columns, as multiples of the "
    "steel grade correction factor ε_k = √(235/f_y). Method cited; the table is not reproduced. Limits "
    "checked against a public online copy of the text of GB 50017-2017 on 2026-12-18.",
)


def web_limits(alpha0: float) -> tuple[float, float, float, float]:
    """S1..S4 coefficients of the web of an H-section beam-column for the stress gradient α_0."""
    return (
        33.0 + 13.0 * alpha0**1.3,
        38.0 + 13.0 * alpha0**1.39,
        40.0 + 18.0 * alpha0**1.5,
        45.0 + 25.0 * alpha0**1.66,
    )


def _formula(v, ctx):
    part, ratio = v["part"], v["width_to_thickness"]
    eps = math.sqrt(235.0 / v["yield_strength"])
    coefficients, s5 = LIMITS[part]
    if part == "h_web_beam_column":
        if v["stress_gradient"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the web of a beam-column needs stress_gradient α_0 = (σ_max − σ_min)/σ_max.",
                hint="α_0 is 0 for uniform compression and 2 for pure bending.",
            )
        coefficients = web_limits(v["stress_gradient"])
    scale = eps**2 if part == "tube" else eps
    limits = [k * scale for k in coefficients]
    if s5 is not None and ratio > s5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the ratio {ratio:g} is above the largest value of "
            f"grade S5 ({s5:g}). No result is returned.",
            hint="Thicken the plate or stiffen it; table 3.5.1 has no grade for this ratio.",
        )
    grade = next((i for i, bound in enumerate(limits, start=1) if ratio <= bound), 5)
    if grade >= 4:
        ctx.warn(
            "slender_grade",
            f"The plate is grade S{grade}: the section cannot develop plasticity (γ = 1.0)"
            + (
                ", and at S5 local buckling occurs before yield, so effective widths are needed." if grade == 5 else "."
            ),
        )
    out = {"grade": float(grade), "epsilon_k": eps}
    for i, bound in enumerate(limits, start=1):
        out[f"limit_s{i}"] = bound
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Width-to-thickness grade S1 to S5 (GB 50017)",
        version="1.0.0",
        summary=(
            "Width-to-thickness grade S1 to S5 of a plate of a steel beam or beam-column by GB 50017 table "
            "3.5.1, from its width-to-thickness ratio and the yield strength: flanges and webs of H sections, "
            "walls of box sections and circular tubes. It returns the grade and the limits of S1 to S4. The "
            "grade of the section is the worst grade of its plates; it decides whether plastic design, the "
            "plasticity factor γ or an effective section applies."
        ),
        keywords=(
            "GB 50017",
            "table 3.5.1",
            "width-to-thickness grade",
            "S1 S2 S3 S4 S5",
            "section grade",
            "epsilon k",
            "local buckling",
            "国标",
            "宽厚比等级",
            "板件宽厚比等级",
            "截面板件宽厚比",
            "宽厚比",
            "钢号修正系数",
            "局部稳定",
        ),
        inputs=(
            Param(
                "part",
                "h_flange: outstand flange of an H section, beam or beam-column (b/t, b the free outstand). "
                "h_web_beam: web of an I-section beam (h_0/t_w). h_web_beam_column: web of an H-section "
                "beam-column (h_0/t_w, needs stress_gradient). box_wall_beam_column: wall of a box beam-column "
                "between the webs (b_0/t). box_flange_beam: flange of a box beam between the webs (b_0/t). "
                "tube: circular tube (D/t).",
                kind="choice",
                choices=tuple(LIMITS),
            ),
            Param(
                "width_to_thickness",
                "Width-to-thickness ratio of the plate, or D/t of a tube.",
                symbol="b/t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Nominal yield strength of the steel grade, for example 235 MPa for Q235 and 355 MPa for Q355. "
                "No default: it depends on the steel.",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=500.0,
                range_reason="GB 50017 covers grades Q235 to Q460.",
            ),
            Param(
                "stress_gradient",
                "α_0 = (σ_max − σ_min)/σ_max over the web, compression positive: 0 for uniform compression, 2 "
                "for pure bending. Needed for the web of a beam-column only.",
                symbol="α_0",
                required=False,
                hard_min=0.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("grade", "Grade of the plate: 1 to 5 for S1 to S5.", "1"),
            Output("epsilon_k", "Steel grade correction factor √(235/f_y).", "1", "ε_k"),
            Output("limit_s1", "Largest ratio for S1.", "1"),
            Output("limit_s2", "Largest ratio for S2.", "1"),
            Output("limit_s3", "Largest ratio for S3.", "1"),
            Output("limit_s4", "Largest ratio for S4.", "1"),
        ),
        formulas=(
            "ε_k = √(235/f_y)",
            "flange of an H section: b/t ≤ 9·ε_k, 11·ε_k, 13·ε_k, 15·ε_k for S1 to S4; 20 for S5",
            "web of an I-section beam: h_0/t_w ≤ 65·ε_k, 72·ε_k, 93·ε_k, 124·ε_k; 250 for S5",
            "web of an H-section beam-column, S1: h_0/t_w ≤ (33 + 13·α_0^1.3)·ε_k",
            "web of an H-section beam-column, S2: h_0/t_w ≤ (38 + 13·α_0^1.39)·ε_k",
            "web of an H-section beam-column, S3: h_0/t_w ≤ (40 + 18·α_0^1.5)·ε_k",
            "web of an H-section beam-column, S4: h_0/t_w ≤ (45 + 25·α_0^1.66)·ε_k; 250 for S5",
            "wall of a box beam-column: b_0/t ≤ 30·ε_k, 35·ε_k, 40·ε_k, 45·ε_k",
            "flange of a box beam: b_0/t ≤ 25·ε_k, 32·ε_k, 37·ε_k, 42·ε_k",
            "tube: D/t ≤ 50·ε_k², 70·ε_k², 90·ε_k², 100·ε_k²",
        ),
        assumptions=(
            "Box walls and tubes above the S4 limit are returned as S5, for which the table gives no upper bound.",
        ),
        limitations=(
            "It grades one plate; the section takes the worst grade of its plates.",
            "Axially compressed members use the limits of clause 7.3.1, and seismic design has its own requirements.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-3201", "mechanical/G-1403", "mechanical/G-1402", "mechanical/G-1201"),
        formula=_formula,
    )
)
