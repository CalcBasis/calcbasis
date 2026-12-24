"""mechanical/C-5201 — Height, walls and slab of a box foundation (JGJ 6)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import jgj6, positive

CALC_ID = "mechanical/C-5201"
SCOPE = "Follows JGJ 6-2011. GB 55003-2021 overrides it where the two differ; regional codes may set other values."


def _formula(v, ctx):
    length, width, height = v["length"], v["width"], v["height"]
    if length < width:
        raise CalcError("invalid_value", f"{CALC_ID}: length must be the longer side.", hint="Swap length and width.")
    plan = length * width
    walls, main = v["wall_area"], v["longitudinal_wall_area"]
    if main > walls * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the longitudinal walls have more area than all walls.",
            hint="wall_area holds the walls in both directions.",
        )
    least_height = max(length / 20.0, 3.0)
    least_slab = max(400.0, 1000.0 * v["slab_span"] / 14.0)
    uses = {
        "height_utilization": least_height / height,
        "wall_utilization": plan / 12.0 / walls,
        "slab_utilization": least_slab / v["slab_thickness"],
        "outer_wall_utilization": 250.0 / v["outer_wall"],
        "inner_wall_utilization": 200.0 / v["inner_wall"],
    }
    if length > 4.0 * width * (1.0 + 1e-9):
        uses["longitudinal_utilization"] = plan / 18.0 / main
    words = {
        "height_utilization": f"The box must be at least {least_height:.4g} m high.",
        "wall_utilization": f"All walls together need {plan / 12.0:.4g} m2 in plan.",
        "slab_utilization": f"The bottom slab must be at least {least_slab:.4g} mm thick.",
        "outer_wall_utilization": "Outer walls must be at least 250 mm thick.",
        "inner_wall_utilization": "Inner walls should be at least 200 mm thick.",
        "longitudinal_utilization": f"The walls along the length need {plan / 18.0:.4g} m2 in plan.",
    }
    for name, use in uses.items():
        if use > 1.0 + 1e-9:
            ctx.warn(name.replace("_utilization", "_too_small"), words[name])
    return {
        "utilization": 100.0 * max(uses.values()),
        "wall_ratio": 100.0 * walls / plan,
        "longitudinal_ratio": 100.0 * main / plan,
        "least_height": least_height,
        "least_wall_area": plan / 12.0,
        "least_slab": least_slab,
        **{name: 100.0 * use for name, use in uses.items()},
    }


register(
    Calculation(
        id=CALC_ID,
        name="Height, walls and slab of a box foundation (JGJ 6)",
        version="1.0.0",
        summary="Checks the height, the share of walls in plan, the thickness of the bottom slab and of the walls of a box foundation against JGJ 6-2011, 6.3.",
        keywords=(
            "how high must a box foundation be",
            "箱形基础要做多高",
            "box foundation",
            "wall area ratio",
            "foundation height",
            "bottom slab thickness",
            "basement walls",
            "stiffness",
            "箱形基础",
            "箱基",
            "墙体面积率",
            "箱基高度",
            "底板厚度",
            "墙身厚度",
            "JGJ 6",
        ),
        inputs=(
            positive("length", "Length of the box without the overhang of the bottom slab.", "m", "L"),
            positive("width", "Width of the box without the overhang.", "m", "B"),
            positive("height", "Height of the box, bottom of the slab to top of the roof.", "m", "H"),
            positive("wall_area", "Area of all walls in plan. Openings need not be taken off.", "m**2", "A_w"),
            positive("longitudinal_wall_area", "Part of it in walls along the length.", "m**2", "A_wl"),
            positive("slab_thickness", "Thickness of the bottom slab.", "mm", "h"),
            positive("slab_span", "Shorter clear span of the largest slab field.", "m", "l_n1"),
            positive("outer_wall", "Thickness of the outer walls.", "mm", "t_o"),
            positive("inner_wall", "Thickness of the inner walls.", "mm", "t_i"),
        ),
        outputs=(
            Output("utilization", "Largest of all uses.", "percent", "η"),
            Output("wall_ratio", "Walls over the area of the box.", "percent", "ρ_w"),
            Output("longitudinal_ratio", "Longitudinal walls over this area.", "percent", "ρ_l"),
            Output("least_height", "Least height of the box.", "m", "H_min"),
            Output("least_wall_area", "Least area of all walls in plan.", "m**2", "A_min"),
            Output("least_slab", "Least thickness of the bottom slab.", "mm", "h_min"),
            Output("height_utilization", "Least over given height.", "percent", "η_H"),
            Output("wall_utilization", "Least over given wall area.", "percent", "η_w"),
            Output(
                "longitudinal_utilization", "The same for the longitudinal walls, for L/B above 4.", "percent", "η_l"
            ),
            Output("slab_utilization", "Least over given slab thickness.", "percent", "η_h"),
            Output("outer_wall_utilization", "250 mm over the outer walls.", "percent", "η_o"),
            Output("inner_wall_utilization", "200 mm over the inner walls.", "percent", "η_i"),
        ),
        formulas=(
            "H_min = max(L/20, 3 m)",
            "A_min = L·B/12; for L/B > 4 also A_wl ≥ L·B/18",
            "h_min = max(400 mm, l_n1/14)",
            "t_o ≥ 250 mm, t_i ≥ 200 mm",
        ),
        assumptions=(
            "The structure above is a frame or a frame with shear walls. The rule for the wall area is written for these.",
        ),
        limitations=(
            SCOPE,
            "Punching and shear of the bottom slab follow the same formulas as a raft with beams: mechanical/C-5105.",
            "A door opening should take at most 1/6 of column distance times box height, and stay 1.2 m away from the columns above.",
            "Below shear walls or in weak ground the box may need more.",
        ),
        sources=(jgj6("6.3.1, 6.3.2, 6.3.4, 6.3.6", "Walls, height, bottom slab and wall thickness."),),
        related=(
            "mechanical/C-5105",
            "mechanical/C-5101",
            "mechanical/C-3008",
        ),
        formula=_formula,
    )
)
