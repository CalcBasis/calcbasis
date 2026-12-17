"""mechanical/G-1403 — classification of cross-section parts, EN 1993-1-1 table 5.2."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1403"

# part: (class 1, class 2, class 3 limit as a multiple of ε, or of ε² for tubes)
LIMITS = {
    "internal_compression": (33.0, 38.0, 42.0),
    "internal_bending": (72.0, 83.0, 124.0),
    "outstand_compression": (9.0, 10.0, 14.0),
    "tube": (50.0, 70.0, 90.0),
}

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="5.5 and table 5.2 (2005 edition)",
    note="Maximum width-to-thickness ratios of compression parts for classes 1, 2 and 3, as multiples of "
    "ε = √(235/f_y) (ε² for tubular sections). Method cited; the table is not reproduced. Limits written from "
    "memory of the 2005 edition; the 2022 edition changed some of them.",
)


def classify(part: str, ratio: float, fy: float) -> tuple[int, float, tuple[float, float, float]]:
    eps = math.sqrt(235.0 / fy)
    scale = eps**2 if part == "tube" else eps
    limits = tuple(k * scale for k in LIMITS[part])
    for cls, bound in enumerate(limits, start=1):
        if ratio <= bound:
            return cls, eps, limits
    return 4, eps, limits


def _formula(v, ctx):
    cls, eps, limits = classify(v["part"], v["width_to_thickness"], v["yield_strength"])
    if cls == 4:
        ctx.warn(
            "class_4",
            "The part is class 4: local buckling occurs before yield, and the resistance must be based on "
            "effective widths (EN 1993-1-5) or, for tubes, on shell buckling (EN 1993-1-6).",
        )
    return {
        "section_class": float(cls),
        "epsilon": eps,
        "limit_class_1": limits[0],
        "limit_class_2": limits[1],
        "limit_class_3": limits[2],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cross-section classification, classes 1 to 4 (EN 1993-1-1)",
        version="1.0.0",
        summary=(
            "Class of a compression part of a steel cross-section by EN 1993-1-1 table 5.2, from its "
            "width-to-thickness ratio and the yield strength: internal parts in uniform compression or in "
            "bending, outstand flanges in compression, and tubular sections. It returns the class and the three "
            "limits. The class of the cross-section is the highest class of its parts, and it decides whether "
            "the plastic, elastic or effective resistance may be used."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "section classification",
            "class 1 2 3 4",
            "table 5.2",
            "c/t ratio",
            "epsilon 235/fy",
            "local buckling",
            "欧标",
            "截面分类",
            "截面等级",
            "宽厚比",
            "板件宽厚比",
            "局部屈曲",
        ),
        inputs=(
            Param(
                "part",
                "internal_compression: internal part, such as a web or a box wall, in uniform compression (c/t). "
                "internal_bending: internal part in pure bending, such as the web of a beam (c/t). "
                "outstand_compression: outstand flange in uniform compression (c/t). tube: circular hollow "
                "section in compression or bending (d/t).",
                kind="choice",
                choices=tuple(LIMITS),
            ),
            Param(
                "width_to_thickness",
                "c/t of the part, with c measured clear of root radii or welds, or d/t of a tube.",
                symbol="c/t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength f_y for the grade and thickness. No default: it depends on the steel.",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=700.0,
                range_reason="EN 1993-1-1 covers grades S235 to S460; EN 1993-1-12 extends it to S700.",
            ),
        ),
        outputs=(
            Output("section_class", "Class of the part: 1, 2, 3 or 4.", "1"),
            Output("epsilon", "Material factor √(235/f_y).", "1", "ε"),
            Output("limit_class_1", "Largest ratio for class 1.", "1"),
            Output("limit_class_2", "Largest ratio for class 2.", "1"),
            Output("limit_class_3", "Largest ratio for class 3.", "1"),
        ),
        formulas=(
            "ε = √(235/f_y)",
            "internal part in compression: c/t ≤ 33·ε, 38·ε, 42·ε for classes 1, 2, 3",
            "internal part in bending: c/t ≤ 72·ε, 83·ε, 124·ε",
            "outstand flange in compression: c/t ≤ 9·ε, 10·ε, 14·ε",
            "tube: d/t ≤ 50·ε², 70·ε², 90·ε²",
        ),
        assumptions=("The part is fully in compression, or in pure bending with the neutral axis at mid-depth.",),
        limitations=(
            "Parts under combined bending and compression, outstands under a stress gradient and angles have "
            "other limits in table 5.2 and are not covered.",
            "It classifies one part; the cross-section takes the highest class of its parts.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-2201", "mechanical/G-2202", "mechanical/G-1401", "mechanical/G-1201"),
        formula=_formula,
    )
)
