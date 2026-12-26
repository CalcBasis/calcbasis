"""mechanical/J-7506 — net section, row and group tear-out of wood (NDS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_JOINT_SCOPE, missing, nds2024, scope_error

CALC_ID = "mechanical/J-7506"


def _formula(v, ctx):
    n, rows, hole, thickness = v["in_row"], v["rows"], v["hole_diameter"], v["thickness"]
    if v["spacing"] is None and max(n, v["inner_in_row"] or 1) > 1:
        raise missing(CALC_ID, "several fasteners in a row need spacing.", "Give the distance between them.")
    if rows > 1 and v["row_spacing"] is None:
        raise missing(CALC_ID, "several rows need row_spacing.", "Give the distance between the rows.")
    left = v["width"] - (rows if v["holes_across"] is None else v["holes_across"]) * hole
    if left <= 0.0 or (rows > 1 and (rows - 1) * v["row_spacing"] + hole > v["width"]):
        raise scope_error(CALC_ID, "the rows do not fit into the width.", "Check width, row_spacing and holes.")
    if rows > 1 and v["row_spacing"] <= hole:
        raise scope_error(CALC_ID, "the holes of neighbouring rows overlap.", "Give a larger row_spacing.")
    counted = v["end_distance"] if v["spacing"] is None else min(v["end_distance"], v["spacing"])
    one = v["shear_strength"] * thickness * counted / 1000.0
    inner = n if v["inner_in_row"] is None else v["inner_in_row"]
    net = v["tension_strength"] * thickness * left / 1000.0
    if rows == 1:
        row = group = n * one
    else:
        row = (2 * n + (rows - 2) * inner) * one
        between = (rows - 1) * (v["row_spacing"] - hole)
        group = n * one + v["tension_strength"] * thickness * between / 1000.0
    allowed = min(net, row, group, v["fastener_value"] or math.inf)
    if v["force"] > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The wood or the fasteners fail at the joint.")
    return {
        "utilization": v["force"] / allowed,
        "design_load": allowed,
        "net_section": net,
        "row_tear_out": row,
        "group_tear_out": group,
        "critical_spacing": counted,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Net section, row and group tear-out of wood (NDS)",
        version="1.0.0",
        summary="Capacity of a wood member in tension at its bolts: net section, shear-out of each row and tear-out of the whole group.",
        keywords=(
            "net section",
            "row tear-out",
            "group tear-out",
            "block shear",
            "local stresses",
            "bolted connection",
            "tension member",
            "净截面",
            "行剪",
            "群撕裂",
            "块状撕裂",
            "螺栓连接",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param("width", "Width of the member.", unit="mm", symbol="w", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "thickness", "Thickness of the member.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "hole_diameter",
                "Diameter of the bolt holes.",
                unit="mm",
                symbol="D_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("in_row", "Fasteners in each of the two outer rows.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "rows",
                "Number of rows along the load.",
                symbol="n_r",
                required=False,
                default=1,
                default_reason="one row",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "inner_in_row",
                "Fasteners in each inner row, if it differs.",
                symbol="n_i",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "holes_across",
                "Holes in the net section, if fewer than the rows.",
                symbol="n_h",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "end_distance",
                "Distance from the end of the member to the first fastener.",
                unit="mm",
                symbol="e_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing",
                "Spacing in a row. Needed for two and more.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "row_spacing",
                "Distance between rows. Needed for two and more.",
                unit="mm",
                symbol="s_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tension_strength",
                "Adjusted tension design value along the grain.",
                unit="MPa",
                symbol="F_t'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Adjusted shear design value along the grain, for glulam with C_vr.",
                unit="MPa",
                symbol="F_v'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fastener_value",
                "Adjusted lateral design value of the whole group from J-7504, to compare.",
                unit="kN",
                symbol="P_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force",
                "Tension in the member.",
                unit="kN",
                symbol="T",
                required=False,
                default=0.0,
                default_reason="capacity only",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1. 0 without a force.", "1", "U"),
            Output("design_load", "Least of the capacities.", "kN", "T_r"),
            Output("net_section", "Capacity of the net section.", "kN", "Z_NT"),
            Output("row_tear_out", "Capacity of all rows in row tear-out.", "kN", "Z_RT"),
            Output(
                "group_tear_out", "Capacity in group tear-out. With one row the same as row tear-out.", "kN", "Z_GT"
            ),
            Output("critical_spacing", "Spacing or end distance that counts for shear.", "mm", "s_c"),
        ),
        formulas=(
            "Z_NT = F_t'·t·(w - n_r·D_h)",
            "Z_RT = Σ n_i·F_v'·t·s_c, s_c = min(e_p, s)",
            "Z_GT = Z_RT,1/2 + Z_RT,n/2 + F_t'·t·(n_r - 1)·(s_r - D_h)",
        ),
        assumptions=(
            "The load acts along the grain and through the centre of the group.",
            "Along each shear line the stress falls evenly from F_v' to zero, so half of F_v' counts on each of the two lines of a row.",
        ),
        limitations=(
            NDS_JOINT_SCOPE,
            "Appendix E is a method the standard offers, not a requirement. Timber rivets have their own rules.",
            "Rows at unequal distances need a check of each possible block.",
            "Staggered bolts: give holes_across only if the rows are far enough apart along the grain for 3.1.2.",
        ),
        sources=(nds2024("Appendix E, 3.1.2", "Net section, row tear-out and group tear-out with sample solutions."),),
        related=(
            "mechanical/J-7501",
            "mechanical/J-7504",
            "mechanical/J-5203",
        ),
        formula=_formula,
    )
)
