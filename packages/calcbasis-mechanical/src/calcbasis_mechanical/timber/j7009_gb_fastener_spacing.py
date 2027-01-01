"""mechanical/J-7009 — spacing of bolts and nails in timber (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005

CALC_ID = "mechanical/J-7009"


def _formula(v, ctx):
    diameter, ratio = v["diameter"], v["length_ratio"]
    if v["load"] == "along":
        end, edge, spacing, row = (7.0 if v["loaded_end"] == "yes" else 4.0), 1.5, 4.0, 2.0
    elif v["load"] == "across":
        end, edge, spacing = 4.0, (4.0 if v["loaded_edge"] == "yes" else 1.5), 4.0
        row = min(max((5.0 * ratio + 10.0) / 8.0, 2.5), 5.0)
    else:
        end, edge, spacing, row = 4.0, 1.5, 4.0, 4.0
    unit = diameter * (2.0 if v["nail_without_hole"] == "yes" else 1.0)
    needed = {
        "end_distance": end * unit,
        "edge_distance": edge * unit,
        "spacing": spacing * unit,
        "row_spacing": row * unit,
    }
    if v["load"] == "along" and ratio > 6.0:
        rows = needed["row_spacing"] if v["row_spacing"] is None else v["row_spacing"]
        needed["edge_distance"] = max(needed["edge_distance"], rows / 2.0)
    use = max(needed[name] / v[name] if v[name] is not None else 0.0 for name in needed)
    if use > 1.0 + 1e-9:
        ctx.warn("too_close", "At least one of the given distances is too small.")
    result = {f"min_{name}": value for name, value in needed.items()}
    result["utilization"] = use
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Spacing of bolts and nails in timber (GB 50005)",
        version="1.0.0",
        summary="Least end and edge distances and spacing of bolts, dowels, lag screws and nails in timber, with a check of the ones you have.",
        keywords=(
            "spacing",
            "edge distance",
            "end distance",
            "row spacing",
            "bolt",
            "nail",
            "端距",
            "边距",
            "间距",
            "行距",
            "GB 50005",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "diameter",
                "Diameter of the fastener.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "load",
                "along: force along the grain. across: force across the grain. withdrawal: pull on a lag screw.",
                kind="choice",
                choices=("along", "across", "withdrawal"),
            ),
            Param(
                "length_ratio",
                "Length of the fastener in the main member, or in the side members together, over its diameter; the smaller one counts.",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nail_without_hole",
                "yes: nails without predrilled holes, which need twice the distances.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="bolts, dowels, or nails in predrilled holes",
            ),
            Param(
                "loaded_end",
                "yes: the fastener presses towards the end of the member.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a force away from the end",
            ),
            Param(
                "loaded_edge",
                "yes: the fastener presses towards the edge. Counts for a force across the grain.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a force away from the edge",
            ),
            Param(
                "end_distance",
                "Distance to the end of the member, along the grain.",
                unit="mm",
                symbol="e_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "edge_distance",
                "Distance to the edge of the member, across the grain.",
                unit="mm",
                symbol="e_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing",
                "Distance between fasteners in a row in the direction of the force.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "row_spacing",
                "Distance between rows.",
                unit="mm",
                symbol="r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("min_end_distance", "Least distance to the end.", "mm", "e_1u"),
            Output("min_edge_distance", "Least distance to the edge.", "mm", "e_2u"),
            Output("min_spacing", "Least spacing in a row.", "mm", "s_min"),
            Output("min_row_spacing", "Least distance between rows.", "mm", "r_min"),
            Output("utilization", "Largest ratio of a needed to a given distance, 0 if none is given.", "1", "U"),
        ),
        formulas=(
            "along: e_1 = 7·d (loaded) or 4·d, e_2 = 1.5·d, for m > 6 also r/2, s = 4·d, r = 2·d",
            "across: e_1 = 4·d, e_2 = 4·d (loaded) or 1.5·d, s = 4·d, r = 2.5·d (m ≤ 2), (5·m + 10)·d/8, 5·d (m ≥ 6)",
            "withdrawal: e_1 = 4·d, e_2 = 1.5·d, s = r = 4·d",
        ),
        assumptions=(
            "For a force across the grain, Table 6.2.1 prints the loaded and the unloaded edge in the row for the end. They are read here as edge distances, as in the drawing of the table and in the American rule behind it. The end distance is then 4·d.",
            "Without row_spacing the least distance between rows counts for the edge.",
        ),
        limitations=(
            GB_SCOPE,
            "Bolts, dowels and lag screws are at least 6 mm thick.",
            "Rows that are staggered have rules of their own (6.2.2).",
            "For a force at an angle meet both the rules along and across the grain.",
        ),
        sources=(gb50005("6.2.1, 6.2.3, Tables 6.2.1 and 6.2.3", "Least distances."),),
        related=(
            "mechanical/J-7004",
            "mechanical/J-7008",
        ),
        formula=_formula,
    )
)
