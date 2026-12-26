"""mechanical/J-8202 — racking strength of a timber frame wall, method A (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, FASTENER_CAPACITY, FASTENER_SPACING, RACKING_FORCE, WALL_HEIGHT, en1995, missing

CALC_ID = "mechanical/J-8202"


def _formula(v, ctx):
    height = v["height"]
    flow = 1.2 * v["fastener_capacity"] / (v["spacing"] / 1000.0)
    if v["second_side"] == "same":
        flow *= 2.0
    elif v["second_side"] != "none":
        if v["second_capacity"] is None or v["second_spacing"] is None:
            raise missing(CALC_ID, "other sheets need second_capacity and second_spacing.", "Give both values.")
        other = 1.2 * v["second_capacity"] / (v["second_spacing"] / 1000.0)
        flow = max(flow, other) + (0.75 if v["second_side"] == "similar" else 0.5) * min(flow, other)
    counted, steepest = 0.0, 0.0
    for row in v["panels"]:
        if row["width"] < height / 4.0 * (1.0 - 1e-9):
            ctx.warn("narrow_panel", "A panel narrower than a quarter of the height does not count.")
            continue
        factor = min(1.0, 2.0 * row["width"] / height)
        counted += row["count"] * row["width"] * factor
        steepest = max(steepest, factor)  # the uplift of a panel is its share of the force times h/b
    if counted == 0.0:
        raise missing(CALC_ID, "no panel is wide enough.", "Panels need at least a quarter of the height.")
    if v["stud_gap"] is not None and v["sheet_thickness"] is not None and v["stud_gap"] > 100.0 * v["sheet_thickness"]:
        ctx.warn(
            "sheet_buckling", "The studs stand more than 100 sheet thicknesses apart: check the sheet for buckling."
        )
    capacity = flow * counted
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The wall is not strong enough.")
    return {
        "design_capacity": capacity,
        "utilization": v["force"] / capacity,
        "uplift": v["force"] / counted * steepest * height,
        "capacity_per_length": flow,
        "counted_width": counted,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Racking strength of a timber frame wall, method A (Eurocode 5)",
        version="1.0.0",
        summary="Horizontal force that a sheathed timber frame wall with tied-down ends carries, from the nails at the sheets, with the uplift at its panels.",
        keywords=(
            "racking",
            "shear wall",
            "timber frame wall",
            "wall diaphragm",
            "sheathing",
            "tie-down",
            "剪力墙",
            "木骨架墙",
            "抗侧",
            "覆面板",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "panels",
                "Panels of the wall without door or window, one row per width.",
                kind="table",
                fields=(
                    Param("width", "Width of the panel.", unit="m", symbol="b", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "count",
                        "Number of such panels.",
                        symbol="n",
                        required=False,
                        default=1.0,
                        default_reason="one panel",
                        hard_min=1.0,
                        whole=True,
                    ),
                ),
                min_rows=1,
                max_rows=50,
            ),
            WALL_HEIGHT,
            FASTENER_CAPACITY,
            FASTENER_SPACING,
            Param(
                "second_side",
                "Sheets on the other side. none. same: same sheets and nails. similar: other sheets, nails with a similar slip. other: anything else.",
                kind="choice",
                choices=("none", "same", "similar", "other"),
                required=False,
                default="none",
                default_reason="sheets on one side",
            ),
            Param(
                "second_capacity",
                "Design shear capacity of one nail on the other side. Needed for similar and other.",
                unit="kN",
                symbol="F_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_spacing",
                "Spacing of the nails on the other side.",
                unit="mm",
                symbol="s_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stud_gap",
                "Clear distance between the studs. Brings the check against buckling of the sheet.",
                unit="mm",
                symbol="b_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sheet_thickness",
                "Thickness of the sheet.",
                unit="mm",
                symbol="t_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            RACKING_FORCE,
        ),
        outputs=(
            Output("design_capacity", "Design racking capacity of the wall.", "kN", "F_v,d"),
            Output("utilization", "Utilization, 0 without a force.", "1", "U"),
            Output(
                "uplift", "Largest tension at the end of a panel from the force, before vertical loads.", "kN", "F_t"
            ),
            Output(
                "capacity_per_length",
                "Capacity per length of a panel that is at least half as wide as high.",
                "kN/m",
                "v_d",
            ),
            Output("counted_width", "Width of all panels that count, reduced for narrow ones.", "m", "b_ef"),
        ),
        formulas=(
            "F_v,d = Σ(1.2·F_f·b_i·c_i/s)",
            "c_i = min(1, 2·b_i/h), 0 for b_i < h/4",
            "same sheets on both sides: 2·F_v,d",
            "other sheets: stronger side + 0.75 (similar nails) or 0.5 of the weaker",
            "F_t = F_i·h/b_i",
        ),
        assumptions=(
            "The end studs are tied to the structure below, and the nails stand at even distances around every sheet.",
            "The panels share the force in proportion to their capacity.",
        ),
        limitations=(
            EC5_SCOPE,
            "The capacity of a nail must not contain the factor 1.2 for the edges yet.",
            "Check the end studs for compression, the bearing on the bottom rail and the shear at the foot of the wall.",
            "Nails at the inner studs stand at most twice as far apart as at the edges.",
        ),
        sources=(en1995("9.2.4.2", "Equations 9.20 to 9.23 and the rules for sheets on both sides."),),
        related=(
            "mechanical/J-7201",
            "mechanical/J-8201",
            "mechanical/J-8203",
        ),
        formula=_formula,
    )
)
