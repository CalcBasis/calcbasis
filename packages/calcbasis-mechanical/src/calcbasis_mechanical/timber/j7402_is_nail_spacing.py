"""mechanical/J-7402 — spacing and layout of nails in timber joints (IS 2366)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import is2366, missing, scope_error, whole_up

CALC_ID = "mechanical/J-7402"


def _formula(v, ctx):
    d, kind = v["diameter"], v["force_type"]
    if v["width"] < 10.0 * d * (1.0 - 1e-9):
        raise scope_error(CALC_ID, "the member is narrower than 10 diameters.", "Take a wider member or thinner nails.")
    lines = 1 + math.floor((v["width"] - 10.0 * d) / (5.0 * d) + 1e-9)
    wanted = v["nails"] or lines
    needed = whole_up(wanted / lines)
    out = {"edge_distance": 5.0 * d, "spacing_across": 5.0 * d, "lines": lines}
    if v["joint"] == "lengthening":
        end, along = (10.0 * d, 5.0 * d) if kind == "compression" else (12.0 * d, 10.0 * d)
        if v["nails"] is not None and wanted < 2:
            ctx.warn("too_few", "A splice needs at least 4 nails, 2 on each side.")
        length = 2.0 * (2.0 * end + (needed - 1) * along)
        extra = {"loaded_edge": 0.0, "rows": needed, "fit": needed * lines, "least_size": length}
        return out | extra | {"end_distance": end, "spacing_along": along}
    if v["chord_depth"] is None:
        raise missing(CALC_ID, "a node needs chord_depth.", "Give the depth of the chord.")
    edges = (20.0 if kind == "reversal" else 15.0) * d
    if v["chord_depth"] < edges * (1.0 - 1e-9):
        raise scope_error(CALC_ID, "no nail fits in this chord.", f"Take a chord at least {edges:g} mm deep.")
    rows = 1 + math.floor((v["chord_depth"] - edges) / (5.0 * d) + 1e-9)
    if wanted > rows * lines:
        ctx.warn("too_many", "These nails do not fit: make the chord deeper or the web member wider.")
    return out | {
        "end_distance": 0.0 if kind == "compression" else 10.0 * d,
        "loaded_edge": 10.0 * d,
        "spacing_along": 5.0 * d,
        "rows": rows,
        "fit": rows * lines,
        "least_size": edges + (needed - 1) * 5.0 * d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Spacing and layout of nails in timber joints (IS 2366)",
        version="1.0.0",
        summary="Smallest end, edge and spacing distances of nails in splices and node joints, the nails that fit, and the length of the splice plates.",
        keywords=(
            "nail spacing",
            "end distance",
            "edge distance",
            "splice plate",
            "node joint",
            "nail layout",
            "钉距",
            "端距",
            "边距",
            "钉的排列",
            "IS 2366",
            "timber",
            "India",
            "Indian standard",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param(
                "diameter", "Shank diameter of the nails.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "joint",
                "lengthening: splice in line with the member. node: web member on a chord.",
                kind="choice",
                choices=("lengthening", "node"),
            ),
            Param(
                "force_type",
                "tension, compression, or reversal: both in turn.",
                kind="choice",
                choices=("tension", "compression", "reversal"),
                required=False,
                default="reversal",
                default_reason="the largest distances",
            ),
            Param(
                "width",
                "Width of the member: of the spliced member, or of the web member at a node.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chord_depth",
                "Depth of the chord, for a node.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nails",
                "Nails wanted. For a splice: on each side.",
                symbol="n",
                required=False,
                hard_min=1.0,
                hard_max=500.0,
                whole=True,
            ),
        ),
        outputs=(
            Output(
                "end_distance",
                "Smallest distance to the end of a member. At a node: from the last nail to the end of the web member, 0 in compression.",
                "mm",
                "a_e",
            ),
            Output(
                "edge_distance",
                "Smallest distance to the edge of the member; at a node of the web member.",
                "mm",
                "a_b",
            ),
            Output("loaded_edge", "At a node: distance to the loaded edge of the chord, else 0.", "mm", "a_l"),
            Output("spacing_along", "Smallest spacing along the force.", "mm", "s_1"),
            Output("spacing_across", "Smallest spacing across the force.", "mm", "s_2"),
            Output("lines", "Nails side by side across the member.", "1", "m"),
            Output("rows", "Rows one behind the other, needed in a splice or possible at a node.", "1", "n_r"),
            Output("fit", "Nails that fit at a node, or in the rows of the splice.", "1", "n_f"),
            Output(
                "least_size",
                "Length of each splice plate, or smallest depth of the chord for these nails.",
                "mm",
                "l_p",
            ),
        ),
        formulas=(
            "splice in tension: a_e = 12·d, s_1 = 10·d",
            "splice in compression: a_e = 10·d, s_1 = 5·d",
            "a_b = 5·d, s_2 = 5·d",
            "m = 1 + (b - 10·d)/(5·d), rounded down",
            "l_p = 2·(2·a_e + (n_r - 1)·s_1), n_r = n/m, rounded up",
            "node: a_l = 10·d, other edge 5·d, or 10·d with reversal",
        ),
        assumptions=(
            "Forces that change sign in a splice take the larger distances, those for tension.",
            "The splice plates have the same end distances as the member, on both sides of the joint.",
            "At a node the distances of a sloping web member are measured across it, as in the figures of the code.",
        ),
        limitations=(
            "Drill the holes first in hard species, about 0.5 to 1.5 mm smaller than the nail; Table 3 of the code gives the sizes.",
            "The table of nail loads needs nails that pass through all members.",
        ),
        sources=(
            is2366(
                "5.7.1, 5.7.2, Figures 6 to 9",
                "End, edge and spacing distances. The distances at nodes are read from the figures.",
            ),
        ),
        related=(
            "mechanical/J-7401",
            "mechanical/J-7403",
            "mechanical/J-7008",
        ),
        formula=_formula,
    )
)
