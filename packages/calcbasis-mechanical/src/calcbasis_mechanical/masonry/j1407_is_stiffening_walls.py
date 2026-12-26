"""mechanical/J-1407 — thickness and spacing of stiffening cross walls (IS 1905)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, is1905, missing, scope_error

CALC_ID = "mechanical/J-1407"


def _formula(v, ctx):
    t = v["bearing_thickness"]
    if t < 100.0:
        raise scope_error(CALC_ID, "Table 2 starts at bearing walls of 100 mm.", "Use a thicker wall.")
    if t < 200.0:
        highest, spacing = 3.2, 4.5
        if v["storeys"] == 4:
            raise scope_error(CALC_ID, "Table 2 has no four storeys on walls of 100 mm.", "Use walls of 200 mm.")
    elif t < 300.0:
        highest, spacing = 3.2, 6.0
    else:
        highest, spacing = (3.4 if t <= 300.0 else 5.0), 8.0
    least = 200.0 if v["storeys"] == 4 else 100.0
    shape = v["building_height"] / v["building_width"]
    use = [
        v["spacing"] / spacing,
        least / v["stiffening_thickness"],
        v["storey_height"] / highest,
        shape / 2.0,
    ]
    out = {
        "largest_spacing": spacing,
        "least_thickness": least,
        "highest_storey": highest,
        "proportion": shape,
    }
    if v["opening_height"] is not None:
        if v["solid_length"] is None:
            raise missing(CALC_ID, "an opening needs solid_length.", "Give the solid length beside the opening.")
        out["least_solid_length"] = v["opening_height"] / 5.0
        use.append(out["least_solid_length"] / v["solid_length"])
    if max(use) > 1.0 + 1e-9:
        ctx.warn("not_deemed_stable", "A rule fails. Check the stability by a structural analysis (4.2.2).")
    if v["spacing"] > 8.0:
        ctx.warn("long_wall", "Walls longer than 8 m between cross walls need a structural analysis.")
    return {"utilization": max(use)} | out


register(
    Calculation(
        id=CALC_ID,
        name="Thickness and spacing of stiffening cross walls (IS 1905)",
        version="1.0.0",
        summary="Checks a load-bearing building of up to four storeys against the simple stability rules: cross walls, storey height, proportions and solid length beside openings.",
        keywords=(
            "stiffening wall",
            "cross wall spacing",
            "stability",
            "storey height",
            "横墙间距",
            "加劲墙",
            "墙体稳定",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "bearing_thickness",
                "Nominal thickness of the load-bearing wall.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffening_thickness",
                "Nominal thickness of the cross wall.",
                unit="mm",
                symbol="t_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing",
                "Distance between the cross walls, centre to centre.",
                unit="m",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "storey_height",
                "Height of the storey, centre to centre.",
                unit="m",
                symbol="h_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("storeys", "Number of storeys.", symbol="n", hard_min=1.0, whole=True, hard_max=4.0),
            Param(
                "building_height",
                "Height of the building.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "building_width", "Width of the building.", unit="m", symbol="B", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "opening_height",
                "Height of an opening that cuts the cross wall.",
                unit="m",
                symbol="h_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "solid_length",
                "Solid length of the cross wall next to the bearing wall, up to the opening.",
                unit="m",
                symbol="l_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("largest_spacing", "Largest distance between cross walls.", "m", "S_max"),
            Output("least_thickness", "Least thickness of the cross wall.", "mm", "t_min"),
            Output("highest_storey", "Greatest height of the storey.", "m", "h_max"),
            Output("proportion", "Height over width of the building; at most 2.", "1", "r_H"),
            Output("least_solid_length", "Least solid length beside the opening.", "m", "l_min"),
        ),
        formulas=(
            "H/B ≤ 2",
            "u = max(S/S_max, t_min/t_s, h_s/h_max, H/(2·B), l_min/l_s)",
            "l_min = h_o/5",
        ),
        assumptions=(
            "Cross walls run from outer wall to outer wall or to an inner bearing wall and are bonded, toothed or anchored to the bearing wall.",
            "Floors and roof bear on the cross walls or are anchored to them.",
        ),
        limitations=(
            IS_SCOPE,
            "Walls between two thicknesses of the table use the row of the thinner wall.",
            "In earthquake zones mechanical/J-4203 sets more rules.",
        ),
        sources=(is1905("4.2.2.2", "Table 2 and rules a to d for buildings of up to four storeys."),),
        related=(
            "mechanical/J-1309",
            "mechanical/J-2505",
            "mechanical/J-4203",
        ),
        formula=_formula,
    )
)
