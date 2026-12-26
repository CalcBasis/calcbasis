"""mechanical/J-4206 — gap between buildings against pounding (IS 4326)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import is4326, scope_error

CALC_ID = "mechanical/J-4206"


_STOREY_GAP = {"box": 15.0, "concrete_frame": 20.0, "steel_frame": 30.0}  # Table 1, mm for a coefficient of 0.12


def _formula(v, ctx):
    drifts = (v["drift_1"], v["drift_2"])
    known = None not in drifts
    if v["height"] is not None and v["height"] > 40.0 and not known:
        raise scope_error(
            CALC_ID,
            "above 40 m the gap needs the deflections of both buildings.",
            "Give drift_1 and drift_2 from a dynamic analysis.",
        )
    each = _STOREY_GAP[v["structure"]] * v["seismic_coefficient"] / 0.12
    width = max(v["storeys"] * each, 25.0)
    if known:
        width = max(width, sum(drifts))
    out = {"gap_width": width, "gap_per_storey": each}
    if v["gap"] is not None:
        out["utilization"] = width / v["gap"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("too_narrow", "The planned gap is too narrow, so the buildings can hit each other.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gap between buildings against pounding (IS 4326)",
        version="1.0.0",
        summary="Width of the gap between two buildings, or two parts of one, that keeps them from hitting each other in an earthquake.",
        keywords=(
            "separation gap",
            "seismic joint",
            "pounding",
            "adjoining buildings",
            "gap width",
            "防震缝",
            "抗震缝",
            "相邻房屋碰撞",
            "缝宽",
            "IS 4326",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "structure",
                "box: load bearing walls or frames with shear walls. concrete_frame: moment resisting concrete frame. steel_frame: moment resisting steel frame. Take the softer of the two buildings.",
                kind="choice",
                choices=("box", "concrete_frame", "steel_frame"),
            ),
            Param(
                "storeys",
                "Number of storeys that can hit each other: those of the lower building.",
                symbol="n",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "seismic_coefficient",
                "Design horizontal seismic coefficient of IS 1893 (Part 1).",
                symbol="A_h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "height",
                "Height of the lower building.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drift_1",
                "Dynamic deflection of the first building at the top of the lower one.",
                unit="mm",
                symbol="D_1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "drift_2",
                "Dynamic deflection of the second building at the same level.",
                unit="mm",
                symbol="D_2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "gap",
                "Gap that is planned.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("gap_width", "Least width of the gap.", "mm", "s_min"),
            Output("gap_per_storey", "Width for each storey at this seismic coefficient.", "mm", "s_1"),
            Output("utilization", "Least gap over the planned one. In order up to 1.", "1", "u"),
        ),
        formulas=(
            "s_1 = k·A_h/0.12, k = 15, 20 or 30 mm",
            "s_min = max(n·s_1, 25 mm, D_1 + D_2)",
        ),
        assumptions=(
            "The number of storeys is that of the lower building, since the gap must hold at the highest level where the two can touch.",
            "With given deflections the larger of the table and of their sum counts.",
        ),
        limitations=(
            "Follows IS 4326:2013. The table was read in a machine-read public copy; compare it with the print.",
            "IS 1893 (Part 1) can ask for more: use the larger gap of the two codes.",
            "The gap runs from the plinth to the top. Footings and plinth beams may go through.",
        ),
        sources=(
            is4326("5.1, Table 1, 5.1.2.1", "Gap for each storey, least gap, and rule for buildings above 40 m."),
        ),
        related=(
            "mechanical/J-4203",
            "mechanical/J-4204",
        ),
        formula=_formula,
    )
)
