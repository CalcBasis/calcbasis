"""mechanical/C-4102 — shear of a narrow footing at the column face (GB 50007, 8.2.9)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import (
    EFFECTIVE_DEPTH,
    NET,
    SCOPE,
    SECTION,
    TENSILE,
    equivalent_width,
    gb50007,
    gb55003,
    positive,
    shear_depth_factor,
)

CALC_ID = "mechanical/C-4102"


def _formula(v, ctx):
    b, length, bt = v["width"], v["length"], v["column_width"]
    if bt >= b or v["column_length"] > length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column must be smaller than the base.",
            hint="column_width goes with width, column_length with length.",
        )
    h0 = v["effective_depth"]
    cone = v["column_length"] + 2.0 * h0 / 1000.0
    if length > cone * (1.0 + 1e-9):
        ctx.warn(
            "punching_decides",
            f"The side of {length:g} m is wider than the cone of {cone:.4g} m: check punching with mechanical/C-4101.",
        )
    width = equivalent_width(v, length, CALC_ID)
    area = (b - bt) / 2.0 * length
    force = v["net_pressure"] * area
    beta = shear_depth_factor(h0)
    capacity = 0.7 * beta * v["tensile_strength"] * width * h0
    use = 100.0 * force / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("shear_exceeded", f"The shear force uses {use:.4g} % of the capacity: make the footing thicker.")
    return {
        "utilization": use,
        "shear_force": force,
        "shear_capacity": capacity,
        "loaded_area": area,
        "equivalent_width": width,
        "section_area": width * h0 / 1000.0,
        "cone_width": cone,
        "depth_factor": beta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear of a footing at the column face (GB 50007)",
        version="1.0.0",
        summary=(
            "Shear check of a footing that is not wider than the column plus twice the effective depth, at the column face or "
            "at a step, with stepped and sloped sections, to GB 50007-2011, 8.2.9 and Appendix U."
        ),
        keywords=(
            "one-way shear footing",
            "footing shear",
            "narrow footing",
            "stepped footing section",
            "基础受剪",
            "柱与基础交接处",
            "折算宽度",
            "受剪切承载力",
            "GB 50007",
        ),
        inputs=(
            positive("width", "Side of the base in the direction of the overhang that is checked.", "m", "b"),
            positive("length", "Side of the base at right angles to it, usually the shorter one.", "m", "l"),
            positive("column_width", "Side of the column, or of the upper step, along width.", "m", "b_t"),
            positive("column_length", "Side of the column, or of the upper step, along length.", "m", "a_t"),
            EFFECTIVE_DEPTH,
            *SECTION,
            positive("net_pressure", "Mean net soil pressure, design value.", "kPa", "p_j"),
            TENSILE,
        ),
        outputs=(
            Output("utilization", "Shear force over capacity.", "percent", "η"),
            Output("shear_force", "Shear force at the section.", "kN", "V_s"),
            Output("shear_capacity", "Shear capacity of the section.", "kN", "V_c"),
            Output("loaded_area", "Area of the overhang.", "m**2", "A_j"),
            Output("equivalent_width", "Width of the equal rectangle.", "m", "b_e"),
            Output("section_area", "Area of the section that works.", "m**2", "A_0", intermediate=True),
            Output("cone_width", "Column side plus twice the effective depth.", "m", "a_b", intermediate=True),
            Output("depth_factor", "Factor for the height of the section.", "1", "β_hs", intermediate=True),
        ),
        formulas=(
            "V_s = p_j·A_j, A_j = l·(b − b_t)/2",
            "V_c = 0.7·β_hs·f_t·A_0, A_0 = b_e·h_0, η = V_s/V_c",
            "β_hs = (800/h_0)^(1/4), h_0 between 800 and 2000 mm",
            "stepped: b_e = [l·(h_0 − h_1) + b_2·h_1]/h_0",
            "sloped: b_e = l·[1 − 0.5·(h_1/h_0)·(1 − b_2/l)]",
        ),
        assumptions=(
            "The force is the mean net pressure of the base times the overhang, as in Figure 8.2.9 of the code.",
            NET,
        ),
        limitations=(
            SCOPE,
            "Meant for l ≤ a_t + 2·h_0. For wider footings punching decides (mechanical/C-4101).",
            "For a large eccentricity, use the mean net pressure on the overhang to stay on the safe side.",
        ),
        sources=(
            gb50007("8.2.9, expressions (8.2.9-1) and (8.2.9-2), Figure 8.2.9", "Shear force and capacity."),
            gb50007("Appendix U, U.0.1 and U.0.2", "Equal rectangle for stepped and sloped sections."),
            gb55003("6.2.1", "Shear has to be checked for narrow footings."),
        ),
        related=("mechanical/C-4101", "mechanical/C-4103", "mechanical/C-4005"),
        formula=_formula,
    )
)
