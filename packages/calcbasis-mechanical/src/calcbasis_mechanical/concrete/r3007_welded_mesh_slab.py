"""mechanical/R-3007 — Slab with welded mesh (JGJ 114)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    cube,
    gb50010,
    one_side_steel,
)

CALC_ID = "mechanical/R-3007"
jgj114 = _read(
    "JGJ 114-2014, Technical specification for concrete structures reinforced with welded steel fabric",
    _MOHURD,
    2014,
    _LIBRARY + "7fb0e6d585.html",
)
# strength, modulus, limit of the pressed zone up to C50 (3.1.5, 3.1.6, 4.2.2)
MESH = {
    "CRB550": (400.0, 1.9e5, 0.36),
    "CRB600H": (415.0, 1.9e5, 0.36),
    "HRB400": (360.0, 2.0e5, 0.52),
    "HRB500": (435.0, 2.0e5, 0.48),
}
# anchorage length over diameter for C20, C25, C30, C35 and C40: without and with a cross bar (Table 5.1.3)
LENGTHS = {
    "HRB500": ((55.0, 48.0, 43.0, 39.0, 36.0), (39.0, 34.0, 30.0, 27.0, 25.0)),
    "other": ((45.0, 40.0, 35.0, 32.0, 30.0), (32.0, 28.0, 25.0, 22.0, 21.0)),
}


def _formula(v, ctx):
    grade, steel, d = v["concrete"], v["mesh_steel"], v["bar_diameter"]
    fy, modulus, limit = MESH[steel]
    if cube(grade) > 50.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: concrete above C50 is not covered.",
            hint="The limits of the pressed zone here are for concrete up to C50.",
        )
    fc, ft, ftk = CONCRETE[grade]
    h, cover = v["thickness"], v["cover"]
    depth = h - cover - d / 2.0
    if depth <= h / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the mesh lies in the upper half of the section.",
            hint="Check thickness and cover, both in mm.",
        )
    area = 1000.0 * math.pi * d**2 / 4.0 / v["bar_spacing"]
    x = fy * area / (fc * 1000.0)
    if x > limit * depth * (1.0 + 1e-9):
        ctx.warn(
            "too_much_steel", "The pressed zone is too deep, so the strength is taken at its limit. Use a thicker slab."
        )
        x = limit * depth
    strength = fc * 1000.0 * x * (depth - x / 2.0) / 1e6
    least = max(0.0015, 0.45 * ft / fy) * 1000.0 * h
    result = {
        "moment_strength": strength,
        "bar_area": area,
        "effective_depth": depth,
        "pressed_depth": x,
        "limit_ratio": limit,
    }
    if area < least * (1.0 - 1e-9):
        ctx.warn("too_little_steel", "The mesh is below the smallest steel ratio.")
    result["least_area"] = least
    if v["moment"] is not None:
        result["utilization"] = 100.0 * v["moment"] / strength
        if v["moment"] > strength * (1.0 + 1e-9):
            ctx.warn("overloaded", "The moment is above the bending strength.")
        needed = one_side_steel(v["moment"] * 1e6, 1000.0, depth, fc, fy)
        if needed is not None and needed[1] <= limit * depth:
            result["needed_area"] = max(needed[0], least)
    if v["lasting_moment"] is not None:
        ratio = max(area / (0.5 * 1000.0 * h), 0.01)
        stress = v["lasting_moment"] * 1e6 / (0.87 * area * depth)
        uneven = min(max(1.05 - 0.65 * ftk / (ratio * stress), 0.2), 1.0) if stress > 0.0 else 0.2
        width = 1.9 * uneven * stress / modulus * (1.9 * max(cover, 20.0) + 0.08 * d / ratio)
        result.update(
            {"crack_width": width, "bar_stress": stress, "crack_utilization": 100.0 * width / v["allowed_width"]}
        )
        if width > v["allowed_width"] * (1.0 + 1e-9):
            ctx.warn("crack_too_wide", "The cracks are too wide. Use thinner bars at a smaller distance.")
    place = min(int((cube(grade) - 20.0) // 5.0), 4)
    flat, crossed = (row[place] for row in LENGTHS["HRB500" if steel == "HRB500" else "other"])
    extra = 5.0 * d if d >= 12.0 else 0.0
    result.update(
        {
            "anchorage": max(crossed * d, 200.0),
            "anchorage_without_cross_bar": max(flat * d, 200.0),
            "lap": max(1.3 * max(crossed * d, 200.0), 200.0) + extra,
            "flat_lap": max(1.3 * max(flat * d, 200.0), 300.0) + extra,
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Slab with welded mesh (JGJ 114)",
        version="1.0.0",
        summary="Bending strength, needed steel, crack width and lap length of a slab with a welded mesh of ribbed bars, to JGJ 114.",
        keywords=(
            "welded mesh",
            "welded wire fabric",
            "slab",
            "crack width",
            "lap length",
            "cold-rolled ribbed bar",
            "钢筋焊接网",
            "冷轧带肋钢筋",
            "CRB550",
            "CRB600H",
            "搭接长度",
            "裂缝宽度",
            "楼板",
            "JGJ 114",
        ),
        inputs=(
            CONCRETE_GRADE,
            Param("mesh_steel", "Steel of the mesh.", kind="choice", choices=("CRB550", "CRB600H", "HRB400", "HRB500")),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("cover", "Cover of the bars that carry the moment.", "mm", "c_s"),
            positive("bar_diameter", "Diameter of these bars.", "mm", "d"),
            positive("bar_spacing", "Distance of these bars.", "mm", "s"),
            positive("moment", "Design moment.", "kN*m/m", "M", False),
            not_negative(
                "lasting_moment", "Moment under the quasi-permanent loads, for the crack width.", "kN*m/m", "M_q", False
            ),
            Param(
                "allowed_width",
                "Largest crack width.",
                unit="mm",
                symbol="w_lim",
                default=0.3,
                default_reason="dry rooms, Table 4.1.5",
                hard_min=0.05,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("moment_strength", "Bending strength.", "kN*m/m", "M_u"),
            Output("utilization", "Moment over strength.", "percent", "η"),
            Output("needed_area", "Steel that the moment needs, at least the smallest area.", "mm**2/m", "A_n"),
            Output("bar_area", "Steel area of the mesh.", "mm**2/m", "A_s"),
            Output("least_area", "Smallest steel area.", "mm**2/m", "A_smin"),
            Output("effective_depth", "Effective depth.", "mm", "h_0"),
            Output("pressed_depth", "Depth of the pressed zone.", "mm", "x"),
            Output("limit_ratio", "Largest value of x/h_0.", "1", "ξ_b"),
            Output("crack_width", "Crack width under lasting loads.", "mm", "w"),
            Output("crack_utilization", "Crack width over the largest one.", "percent", "η_w"),
            Output("bar_stress", "Stress of the bars under lasting loads.", "MPa", "σ_sq"),
            Output(
                "lap",
                "Lap of two sheets, one on top of the other, with a cross bar of each sheet in the lap.",
                "mm",
                "l_1",
            ),
            Output("flat_lap", "Lap of two sheets in one plane, without cross bars in the lap.", "mm", "l_2"),
            Output("anchorage", "Anchorage length with a cross bar.", "mm", "l_a1"),
            Output("anchorage_without_cross_bar", "Anchorage length without a cross bar.", "mm", "l_a2"),
        ),
        formulas=(
            "f_c·b·x = f_y·A_s, x ≤ ξ_b·h_0, b = 1 m, h_0 = h − c_s − d/2",
            "ξ_b = 0.36 for CRB550 and CRB600H, 0.52 for HRB400, 0.48 for HRB500",
            "M_u = f_c·b·x·(h_0 − x/2)",
            "A_smin = max(0.15 %, 0.45·f_t/f_y)·b·h",
            "w = 1.9·ψ·σ_sq/E_s·(1.9·c_s + 0.08·d/ρ_te), c_s ≥ 20 mm",
            "ψ = 1.05 − 0.65·f_tk/(ρ_te·σ_sq), 0.2 ≤ ψ ≤ 1",
            "σ_sq = M_q/(0.87·A_s·h_0), ρ_te = A_s/(0.5·b·h) ≥ 0.01",
            "l_a1 and l_a2 are multiples of d from Table 5.1.3, at least 200 mm",
            "l_1 = 1.3·l_a1, l_2 = 1.3·l_a2 ≥ 300 mm, both 5·d longer for d ≥ 12 mm",
        ),
        assumptions=("A strip of 1 m without steel on the pressed side.",),
        limitations=(
            "Follows JGJ 114-2014. No newer edition was found in December 2026; check before use.",
            "The strengths of Table 3.1.5 have been replaced by GB 55008 since April 2022. We kept the values of the table, which are the same as in GB/T 50010 for HRB400 and HRB500; check those of CRB550 and CRB600H.",
            "Cantilever slabs have a higher smallest steel ratio.",
            "Put laps where the moment is small. The outer cross bars of the two sheets must be at least 50 mm apart in a lap.",
            "In dry rooms no crack check is needed for bars up to 10 mm with a cover up to 20 mm and concrete of at least C20 (4.3.2).",
        ),
        sources=(
            jgj114("3.1.5, 3.1.6 and 4.2.2", "Strength of the mesh and bending."),
            jgj114("4.3.1", "Crack width."),
            jgj114("5.1.2, 5.1.3 and 5.1.7", "Smallest steel, anchorage and lap."),
            gb50010("4.1.3 and 4.1.4", "Strength of the concrete."),
        ),
        related=(
            "mechanical/R-3001",
            "mechanical/R-6403",
        ),
        formula=_formula,
    )
)
