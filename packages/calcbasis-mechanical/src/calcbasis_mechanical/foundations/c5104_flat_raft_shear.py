"""mechanical/C-5104 — Shear of a flat raft beside a column or a core (GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, gb55003, jgj6, positive, shear_depth_factor
from ._raft_slab import depth_in_metres

CALC_ID = "mechanical/C-5104"
SCOPE = "Follows GB 50007-2011, 8.4.9 and 8.4.10 with its commentary."
NEEDS = {
    "inner_support": ("span", "support_size"),
    "corner_column": ("corner_x", "corner_y", "panel_x", "panel_y"),
    "beside_core": ("loaded_area", "column_loads", "strip_width"),
}


def _formula(v, ctx):
    place, p = v["place"], v["net_pressure"]
    _, h0 = depth_in_metres(v, CALC_ID)
    wanted = NEEDS[place]
    missing = [n for n in wanted if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {place} needs {', '.join(missing)}.", hint="Each place has its own sizes."
        )
    extra = [n for k, names in NEEDS.items() if k != place for n in names if v[n] is not None]
    if extra:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: {place} does not use {', '.join(extra)}.", hint="Leave these inputs out."
        )
    if place == "inner_support":
        if v["support_size"] >= v["span"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the support is as wide as the span.",
                hint="span runs from centre to centre.",
            )
        reach = v["span"] / 2.0 - v["support_size"] / 2.0 - h0
        area, width = max(reach, 0.0), 1.0
        shear = p * area
    elif place == "corner_column":
        x, y = v["panel_x"], v["panel_y"]
        if v["corner_x"] >= x or v["corner_y"] >= y:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the inner corner of the column lies past the middle of the panel.",
                hint="Measure all four sizes from the outer corner of the raft.",
            )
        cut = v["corner_x"] + v["corner_y"] + math.sqrt(2.0) * h0  # the line x + y = cut
        if cut >= x + y:
            area, width = 0.0, 1.0
        else:
            before = (cut**2 - max(cut - x, 0.0) ** 2 - max(cut - y, 0.0) ** 2) / 2.0
            area = x * y - before
            width = math.sqrt(2.0) * (min(cut, x) - max(cut - y, 0.0))
        shear = 1.2 * p * area / width
    else:
        area, width = v["loaded_area"], v["strip_width"]
        shear = (p * area - v["column_loads"]) / width
        if shear <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the edge columns carry more than the pressure on this area.",
                hint="Check loaded_area and column_loads. The rule is for a wide bay between core and edge columns.",
            )
    factor = shear_depth_factor(v["effective_depth"])
    capacity = 700.0 * factor * v["tensile_strength"] * h0
    use = 100.0 * shear / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("shear_too_high", f"The shear uses {use:.4g} % of the capacity. Make the raft thicker there.")
    if v["height"] > 2000.0 * (1.0 + 1e-9):
        ctx.warn(
            "mesh_in_the_middle",
            "A raft thicker than 2000 mm should have a mesh of at least 12 mm bars at 300 mm or less in the middle of its thickness (8.4.10).",
        )
    if v["height"] < 500.0:
        ctx.warn("raft_too_thin", "A flat raft must be at least 500 mm thick (8.4.7).")
    return {
        "utilization": use,
        "shear": shear,
        "capacity": capacity,
        "depth_factor": factor,
        "pressed_area": area,
        "section_length": width,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear of a flat raft beside a column or a core (GB 50007)",
        version="1.0.0",
        summary="Shear of a flat raft at the distance h_0 from an inner column, a core or a corner column, and between a core and the edge columns, against the strength of GB 50007-2011, 8.4.10.",
        keywords=(
            "raft shear",
            "one-way shear",
            "flat raft",
            "shear at d from the face",
            "corner column",
            "core",
            "筏板受剪",
            "平板式筏基",
            "距柱边h0",
            "角柱",
            "核心筒",
            "受剪承载力",
            "GB 50007",
        ),
        inputs=(
            Param(
                "place",
                "Section to check. inner_support: beside an inner column or a core. corner_column: across the corner of the raft. beside_core: between a core and the edge columns.",
                kind="choice",
                choices=("inner_support", "corner_column", "beside_core"),
                default="inner_support",
                default_reason="an inner column or a core with equal bays",
            ),
            positive(
                "net_pressure",
                "Net design pressure of the ground, without the weight of the raft and of the fill on it.",
                "kPa",
                "p_n",
            ),
            positive("height", "Thickness of the raft.", "mm", "h"),
            positive("effective_depth", "Effective depth of the raft.", "mm", "h_0"),
            positive("tensile_strength", "Design tensile strength of the concrete (GB/T 50010).", "MPa", "f_t"),
            positive("span", "inner_support: distance between the centres of the supports.", "m", "l", False),
            positive("support_size", "inner_support: side of the column or core along the span.", "m", "c", False),
            positive(
                "corner_x",
                "corner_column: from the corner of the raft to the inner face of the column, along x.",
                "m",
                "x_c",
                False,
            ),
            positive("corner_y", "corner_column: the same along y.", "m", "y_c", False),
            positive(
                "panel_x",
                "corner_column: from the corner of the raft to the middle of the panel, along x.",
                "m",
                "x_p",
                False,
            ),
            positive("panel_y", "corner_column: the same along y.", "m", "y_p", False),
            positive(
                "loaded_area",
                "beside_core: area of the raft outside the section at h_0 from the core, within the strip.",
                "m**2",
                "A",
                False,
            ),
            positive("column_loads", "beside_core: design loads of the edge columns on this area.", "kN", "N_e", False),
            positive(
                "strip_width",
                "beside_core: width of the strip, between the middles of the bays on both sides of the core.",
                "m",
                "b",
                False,
            ),
        ),
        outputs=(
            Output("utilization", "Shear over the capacity.", "percent", "η"),
            Output("shear", "Design shear per metre of the section.", "kN/m", "V_s"),
            Output("capacity", "Shear that a metre of the raft carries.", "kN/m", "V_R"),
            Output("depth_factor", "Factor for thick rafts.", "1", "β_hs"),
            Output("pressed_area", "Area that the pressure acts on; for inner_support per metre.", "m**2", "A_p"),
            Output("section_length", "Length of the section that carries it; 1 m for inner_support.", "m", "b_s"),
        ),
        formulas=(
            "V_s ≤ V_R = 0.7·β_hs·f_t·h_0",
            "β_hs = (800/h_0)^(1/4), 800 mm ≤ h_0 ≤ 2000 mm",
            "inner_support: V_s = p_n·(l/2 − c/2 − h_0)",
            "corner_column: V_s = 1.2·p_n·A_p/b_s, behind the line x + y = s",
            "s = x_c + y_c + √2·h_0",
            "A_p = x_p·y_p − (s² − max(s − x_p, 0)² − max(s − y_p, 0)²)/2",
            "b_s = √2·(min(s, x_p) − max(s − y_p, 0))",
            "beside_core: V_s = (p_n·A − N_e)/b",
        ),
        assumptions=(
            "The mean net pressure acts everywhere on the raft.",
            "The section beside a corner column runs at 45 degrees, at the distance h_0 from the inner corner of the column.",
        ),
        limitations=(
            SCOPE,
            "beside_core is for a wide bay with one row of edge columns. The commentary asks for care with two rows or a narrow bay.",
            "Where the raft changes its thickness, check the thinner side as well.",
            "Steel for shear is not counted.",
        ),
        sources=(
            gb50007(
                "8.4.10 with Figures 22 to 25 of the commentary",
                "Strength and places of the sections; the factor 1.2 for corners.",
            ),
            jgj6("6.2.4", "The same strength."),
            gb55003("6.3.2", "A flat raft must resist shear beside columns and cores and where its thickness changes."),
        ),
        related=(
            "mechanical/C-5102",
            "mechanical/C-5103",
            "mechanical/C-1406",
            "mechanical/C-5105",
        ),
        formula=_formula,
    )
)
