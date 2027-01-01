"""mechanical/C-8701 — Anchor bolts of a machine: depth, edges and pockets (GB 50040)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive

CALC_ID = "mechanical/C-8701"
SCOPE = "Follows GB 50040-2020 for foundations of machines. The maker of the machine or of the bolts may ask for more."


def _formula(v, ctx):
    d = v["bolt_diameter"]
    depth = (25.0 if v["bolt_type"] == "type_1_or_2" else 20.0) * d
    pocket = v["pocket_size"]
    if (pocket is not None) != (v["placing"] == "pocket"):
        raise CalcError(
            "missing_input" if pocket is None else "invalid_value",
            f"{CALC_ID}: pocket_size belongs to bolts in a pocket.",
            hint="Set placing to pocket and give the size of the pocket, or leave it out.",
        )
    axis = max(5.0 * d, 150.0)
    below = 50.0
    bottom = max(depth, v["embedment"] or 0.0)
    if pocket is not None:
        if pocket <= d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the pocket is not wider than the bolt.",
                hint="pocket_size is the side or the diameter of the pocket.",
            )
        axis = max(axis, 100.0 + pocket / 2.0)
        below = 100.0
        if v["pocket_depth"] is not None:
            if v["pocket_depth"] < bottom * (1.0 - 1e-9):
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the pocket of {v['pocket_depth']:g} mm is shorter than the bolt in it, {bottom:g} mm.",
                    hint="Make the pocket deeper than the embedment.",
                )
            bottom = v["pocket_depth"]
    elif v["pocket_depth"] is not None:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: pocket_depth belongs to bolts in a pocket.", hint="Set placing to pocket."
        )
    needed = bottom + below
    if v["embedment"] is not None and v["embedment"] < depth * (1.0 - 1e-9):
        ctx.warn("too_short", f"The bolt goes {v['embedment']:g} mm deep and needs {depth:g} mm.")
    if v["edge_distance"] is not None and v["edge_distance"] < axis * (1.0 - 1e-9):
        ctx.warn(
            "too_close_to_the_edge", f"The bolt stands {v['edge_distance']:g} mm from the edge and needs {axis:g} mm."
        )
    if v["block_height"] is not None and v["block_height"] < needed * (1.0 - 1e-9):
        ctx.warn("block_too_low", f"The foundation is {v['block_height']:g} mm high and needs {needed:g} mm.")
    return {"least_embedment": depth, "least_edge_distance": axis, "least_cover_below": below, "least_height": needed}


register(
    Calculation(
        id=CALC_ID,
        name="Anchor bolts of a machine: depth, edges and pockets (GB 50040)",
        version="1.0.0",
        summary="Least embedment of cast-in anchor bolts and bolts in grouted pockets, their distance to the edge and the concrete below them, to GB 50040-2020, 3.2.5.",
        keywords=(
            "anchor bolt embedment",
            "anchor bolt edge distance",
            "anchor bolt pocket",
            "grout pocket",
            "machine anchor bolt",
            "foundation bolt",
            "地脚螺栓",
            "锚固长度",
            "预留孔",
            "地脚螺栓边距",
            "埋深",
            "设备基础",
            "二次灌浆",
            "GB 50040",
        ),
        inputs=(
            positive("bolt_diameter", "Diameter of the bolt.", "mm", "d", metric_thread=True),
            Param(
                "bolt_type",
                "Type of the bolt in the standard.",
                kind="choice",
                choices=("type_1_or_2", "type_3"),
                default="type_1_or_2",
                default_reason="the longer embedment",
            ),
            Param(
                "placing",
                "cast_in: the bolt is set before the pour. pocket: it is grouted into a pocket later.",
                kind="choice",
                choices=("cast_in", "pocket"),
            ),
            positive("pocket_size", "Side of a square pocket or diameter of a round one.", "mm", "a_p", False),
            positive("pocket_depth", "Depth of the pocket, when it is known.", "mm", "h_p", False),
            positive("embedment", "Embedment that is planned, to check it.", "mm", "l", False),
            positive(
                "edge_distance",
                "Distance from the axis of the bolt to the edge that is planned, to check it.",
                "mm",
                "c",
                False,
            ),
            positive("block_height", "Height of the foundation that is planned, to check it.", "mm", "h", False),
        ),
        outputs=(
            Output("least_embedment", "Least embedment of the bolt.", "mm", "l_min"),
            Output(
                "least_edge_distance",
                "Least distance from the axis of the bolt to the edge of the foundation.",
                "mm",
                "c_min",
            ),
            Output("least_cover_below", "Concrete below the bolt or the pocket.", "mm", "t_min"),
            Output("least_height", "Least height of the foundation at the bolt.", "mm", "h_min"),
        ),
        formulas=(
            "l_min = 25·d (types 1 and 2), 20·d (type 3)",
            "c_min = max(5·d, 150 mm), with a pocket also a_p/2 + 100 mm",
            "h_min = max(l_min, l) + 50 mm (cast in), h_p + 100 mm (pocket)",
        ),
        assumptions=(
            "Without pocket_depth the pocket ends with the bolt.",
            "The rules are for layout. They do not depend on the load.",
        ),
        limitations=(
            SCOPE,
            "The strength of the bolt and of the concrete around it is a separate check.",
            "Leave room for hooks, plates and tolerances when you choose the size of the pocket.",
            "The second pour below the machine is at least 50 mm thick and one grade stronger than the foundation (3.2.4). C-8708 gives its volume.",
        ),
        sources=(gb50040("3.2.4, 3.2.5", "Embedment, distance to the edge and concrete below the bolts."),),
        related=(
            "mechanical/C-8708",
            "mechanical/C-8704",
            "mechanical/C-4508",
            "mechanical/C-4503",
        ),
        formula=_formula,
    )
)
