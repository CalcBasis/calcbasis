"""mechanical/R-8105 — Keyed joint of precast prestressed beams at a column (JGJ 224)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, positive

CALC_ID = "mechanical/R-8105"
jgj224 = _read(
    "JGJ 224-2010, Technical specification for framed structures comprised of precast prestressed concrete components",
    _MOHURD,
    2010,
    _LIBRARY + "82c7fdc263.html",
)


def _formula(v, ctx):
    level = v["seismic_grade"]
    quake = level != "none"
    lap = v["lap_length"]
    key = max(0.5 * lap + 50.0, 400.0 if quake else 350.0)
    straight = max(0.5 * lap, 350.0 if quake else 300.0)
    one = math.pi * v["bar_diameter"] ** 2 / 4.0
    area = v["bar_count"] * one
    result = {"key_length": key, "bar_length": straight, "bar_area": area, "strand_length": 210.0}
    if not 12.0 <= v["bar_diameter"] <= 20.0:
        ctx.warn("bar_size", "The U-shaped bars should have 12 to 20 mm.")
    share = {"1": 0.55, "2": 0.40, "3": 0.40}.get(level)
    if share is not None:
        needed = share * v["top_bars"]
        result["needed_area"] = needed
        result["needed_count"] = float(math.ceil(needed / one * (1.0 - 1e-9)))
        result["utilization"] = 100.0 * needed / area
        if needed > area * (1.0 + 1e-9):
            ctx.warn("few_bars", "The U-shaped bars are too few for the seismic grade.")
    if v["key_given"] is not None:
        result["key_utilization"] = 100.0 * key / v["key_given"]
        if key > v["key_given"] * (1.0 + 1e-9):
            ctx.warn("short_key", "The key is too short.")
    if v["wall_thickness"] > 0.0 and v["wall_thickness"] < 40.0:
        ctx.warn("thin_wall", "The walls of the key should be 40 mm thick.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Keyed joint of precast prestressed beams at a column (JGJ 224)",
        version="1.0.0",
        summary="Length of the key at the end of a precast prestressed beam, length and area of the U-shaped bars in it, and the limits for the bars and strands, to JGJ 224.",
        keywords=(
            "precast",
            "prestressed frame",
            "keyed joint",
            "U-shaped bars",
            "beam-column joint",
            "lap length",
            "预制预应力混凝土",
            "键槽节点",
            "U形钢筋",
            "装配整体式框架",
            "梁柱节点",
            "世构",
            "JGJ 224",
        ),
        inputs=(
            Param(
                "seismic_grade",
                "Seismic grade of the frame, or none.",
                kind="choice",
                choices=("none", "1", "2", "3", "4"),
            ),
            positive(
                "lap_length",
                "Lap length of the U-shaped bars: l_l, with earthquake l_lE (GB/T 50010, mechanical/R-6403).",
                "mm",
                "l_l",
            ),
            positive("top_bars", "Bars at the top of the beam at the column.", "mm**2", "A_st"),
            positive("bar_diameter", "Diameter of the U-shaped bars.", "mm", "d"),
            Param(
                "bar_count",
                "Number of U-shaped legs that go into the joint at the bottom of the beam.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
            ),
            positive("key_given", "Length of the key on the drawing.", "mm", "L_g", False),
            Param(
                "wall_thickness",
                "Thickness of the walls of the key. 0 if the key has no walls.",
                unit="mm",
                symbol="t_k",
                default=40.0,
                default_reason="5.2.3",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Needed area of the U-shaped bars against the given one.", "percent", "η"),
            Output("key_length", "Least length of the key.", "mm", "L_j"),
            Output("bar_length", "Least straight length of the U-shaped bars in the key.", "mm", "L_u"),
            Output("needed_area", "U-shaped bars that the seismic grade asks for.", "mm**2", "A_n"),
            Output("needed_count", "Number of legs of this size.", "1", "n_n"),
            Output("bar_area", "Given U-shaped bars.", "mm**2", "A_u"),
            Output("key_utilization", "Needed length of the key against the given one.", "percent", "η_L"),
            Output("strand_length", "Least length of the bent strands in the key.", "mm", "l_p"),
        ),
        formulas=(
            "L_j = max(0.5·l_l + 50 mm, 350 mm), with earthquake 400 mm in place of 350 mm",
            "L_u = max(0.5·l_l, 300 mm), with earthquake 350 mm in place of 300 mm",
            "A_n = 0.55·A_st for grade 1, 0.4·A_st for grades 2 and 3",
            "A_u = n·π·d²/4, η = A_n/A_u",
            "l_p = 210 mm",
        ),
        assumptions=("The U-shaped bars lap with the strands of the beam in the key.",),
        limitations=(
            "Follows JGJ 224-2010.",
            "For grade 4 and without earthquake the clause gives no least area. The bars then follow from the moments at the column.",
            "The U-shaped bars must also be anchored in the joint to GB/T 50010. At an edge column they may bend up only past the middle of the column (5.2.3).",
            "The strength of the joint in shear is a separate check (mechanical/R-6002).",
        ),
        sources=(jgj224("5.1.2, 5.1.3, 5.2.3", "Length of the key, area and size of the U-shaped bars."),),
        related=(
            "mechanical/R-6002",
            "mechanical/R-8104",
            "mechanical/R-6403",
        ),
        formula=_formula,
    )
)
