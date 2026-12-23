"""mechanical/C-4101 — punching of a column or an upper step through a footing (GB 50007, 8.2.8)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import EFFECTIVE_DEPTH, NET, SCOPE, TENSILE, gb50007, gb55003, positive, punching_depth_factor

CALC_ID = "mechanical/C-4101"


def _formula(v, ctx):
    b, length, bt, at = v["width"], v["length"], v["column_width"], v["column_length"]
    h0 = v["effective_depth"] / 1000.0
    if bt >= b or at >= length or v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column must be smaller than the base and effective_depth below height.",
            hint="column_width goes with width, column_length with length.",
        )
    ab = at + 2.0 * h0
    if ab >= length:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the punching cone is {ab:.4g} m wide and reaches past the side of {length:g} m.",
            hint="Shear decides in this case: use mechanical/C-4102.",
        )
    strip = (b - bt) / 2.0 - h0
    side = (length - ab) / 2.0
    if strip <= 0.0:
        area = 0.0
        ctx.warn("inside_cone", "The punching cone covers the whole overhang, so no soil pressure acts outside it.")
    elif side <= strip:
        area = strip * length - side**2
    else:
        area = strip * (ab + strip)
    force = v["net_pressure"] * area
    beta = punching_depth_factor(v["height"])
    capacity = 0.7 * beta * v["tensile_strength"] * 1000.0 * (at + ab) / 2.0 * h0
    use = 100.0 * force / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("punching_exceeded", f"The punching force uses {use:.4g} % of the capacity: make the footing thicker.")
    return {
        "utilization": use,
        "punching_force": force,
        "punching_capacity": capacity,
        "loaded_area": area,
        "cone_width": ab,
        "mean_width": (at + ab) / 2.0,
        "depth_factor": beta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a column through a footing (GB 50007)",
        version="1.0.0",
        summary=(
            "Punching check of a square or rectangular footing on one side of the column, or below an upper step, from the net "
            "soil pressure outside the cone of 45°, to GB 50007-2011, 8.2.8."
        ),
        keywords=(
            "punching shear footing",
            "two-way shear",
            "column punching",
            "footing thickness",
            "基础冲切",
            "受冲切承载力",
            "冲切破坏锥体",
            "独立基础",
            "GB 50007",
        ),
        inputs=(
            positive("width", "Side of the base in the direction of the overhang that is checked.", "m", "b"),
            positive("length", "Side of the base at right angles to it.", "m", "l"),
            positive("column_width", "Side of the column, or of the upper step, along width.", "m", "b_t"),
            positive("column_length", "Side of the column, or of the upper step, along length.", "m", "a_t"),
            positive("height", "Height of the footing at this section.", "mm", "h"),
            EFFECTIVE_DEPTH,
            positive(
                "net_pressure",
                "Net soil pressure, design value. For an eccentric load use the largest value at the edge.",
                "kPa",
                "p_j",
            ),
            TENSILE,
        ),
        outputs=(
            Output("utilization", "Punching force over capacity.", "percent", "η"),
            Output("punching_force", "Punching force on this side.", "kN", "F_l"),
            Output("punching_capacity", "Punching capacity on this side.", "kN", "F_c"),
            Output("loaded_area", "Part of the base whose pressure punches.", "m**2", "A_l"),
            Output("cone_width", "Width of the cone at the bottom.", "m", "a_b"),
            Output("mean_width", "Mean width of the inclined face.", "m", "a_m", intermediate=True),
            Output("depth_factor", "Factor for the height of the section.", "1", "β_hp", intermediate=True),
        ),
        formulas=(
            "F_l = p_j·A_l, F_c = 0.7·β_hp·f_t·a_m·h_0, η = F_l/F_c",
            "a_b = a_t + 2·h_0, a_m = (a_t + a_b)/2",
            "A_l = c·l − s², c = (b − b_t)/2 − h_0, s = (l − a_b)/2 ≤ c",
            "A_l = c·(a_b + c) for s > c",
            "β_hp = 1.0 for h ≤ 800 mm, 0.9 for h ≥ 2000 mm, linear between",
        ),
        assumptions=(
            "Load is shared between the four sides at 45°, so one side is checked on its own.",
            NET,
        ),
        limitations=(
            SCOPE,
            "Check both directions of a rectangular footing, and every step with its own height.",
            "Where the cone reaches past the side of the base, shear decides (mechanical/C-4102).",
        ),
        sources=(
            gb50007(
                "8.2.8, expressions (8.2.8-1) to (8.2.8-3), Figure 8.2.8",
                "Capacity, loaded area and depth factor.",
            ),
            gb55003("6.2.1", "Punching has to be checked at the column and at each step."),
        ),
        related=("mechanical/C-4102", "mechanical/C-4103", "mechanical/C-2001"),
        formula=_formula,
    )
)
