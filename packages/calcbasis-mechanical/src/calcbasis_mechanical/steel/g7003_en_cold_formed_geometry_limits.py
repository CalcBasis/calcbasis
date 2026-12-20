"""mechanical/G-7003 — maximum width-to-thickness ratios and lip proportions, EN 1993-1-3 5.2 and table 5.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7003"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# element: (b/t limit, c/t limit, d/t limit)
LIMITS = {
    "unstiffened_flange": (50.0, None, None),
    "single_lip_flange": (60.0, 50.0, None),
    "double_lip_flange": (90.0, 60.0, 50.0),
    "internal_element": (500.0, None, None),
}
ELEMENTS = tuple(LIMITS) + ("web",)

EN_1993_1_3 = Source(
    title="EN 1993-1-3, Eurocode 3: Design of steel structures — Part 1-3: Supplementary rules for cold-formed "
    "members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="5.2, table 5.1 and expressions (5.2a), (5.2b) (2006 edition)",
    note="Maximum ratios for design by calculation: flange with one free edge b/t ≤ 50; with a single edge "
    "fold b/t ≤ 60, c/t ≤ 50; with a double edge fold b/t ≤ 90, c/t ≤ 60, d/t ≤ 50; internal element "
    "b/t ≤ 500; web 45° ≤ φ ≤ 90° and h/t ≤ 500·sin φ. Edge stiffeners: 0.2 ≤ c/b ≤ 0.6 and 0.1 ≤ d/b ≤ 0.3; "
    "with c/b < 0.2 or d/b < 0.1 the lip is ignored. Larger ratios are allowed when verified by testing. "
    "Method cited; text not reproduced. Checked against a public copy of EN 1993-1-3:2006 (PDF pages 22 and "
    "23) on 2026-12-20.",
)


def _formula(v, ctx):
    element, t = v["element"], v["thickness"]
    b = v["width"]
    out = {}
    worst = 0.0
    if element == "web":
        phi = v["web_angle"]
        if phi is None:
            raise CalcError(
                "invalid_value", "A web needs its inclination φ.", hint="Enter web_angle, 90 for a vertical web."
            )
        limit = 500.0 * math.sin(math.radians(phi))
        out["width_ratio"] = b / t
        out["width_limit"] = limit
        worst = b / t / limit
        if not 45.0 <= phi <= 90.0:
            ctx.warn("web_angle_outside", f"φ = {phi:.0f}° is outside 45° to 90° of table 5.1.")
            worst = max(worst, 1.0 + 1e-9)
    else:
        bl, cl, dl = LIMITS[element]
        out["width_ratio"] = b / t
        out["width_limit"] = bl
        worst = b / t / bl
        c, d = v["lip_depth"], v["second_lip_depth"]
        if cl is not None:
            if c is None:
                raise CalcError("invalid_value", "A lipped flange needs the lip depth c.", hint="Enter lip_depth.")
            out["lip_ratio"] = c / t
            out["lip_limit"] = cl
            out["lip_to_width"] = c / b
            worst = max(worst, c / t / cl)
            if c / b < 0.2:
                ctx.warn("lip_ignored", f"c/b = {c / b:.3f} < 0.2: the lip should be ignored (c = 0).")
            elif c / b > 0.6:
                ctx.warn("lip_too_deep", f"c/b = {c / b:.3f} > 0.6, outside expression (5.2a).")
        if dl is not None:
            if d is None:
                raise CalcError(
                    "invalid_value", "A double edge fold needs the second lip depth d.", hint="Enter second_lip_depth."
                )
            out["second_lip_ratio"] = d / t
            out["second_lip_limit"] = dl
            out["second_lip_to_width"] = d / b
            worst = max(worst, d / t / dl)
            if d / b < 0.1:
                ctx.warn("second_lip_ignored", f"d/b = {d / b:.3f} < 0.1: the second fold should be ignored (d = 0).")
            elif d / b > 0.3:
                ctx.warn("second_lip_too_deep", f"d/b = {d / b:.3f} > 0.3, outside expression (5.2b).")
    out["governing_ratio"] = worst
    if worst > 1.0:
        ctx.warn(
            "outside_table_5_1",
            "The proportions are outside table 5.1; design by calculation in EN 1993-1-3 needs verification by testing.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Width-to-thickness limits of cold-formed elements (EN 1993-1-3 table 5.1)",
        version="1.0.0",
        summary=(
            "Checks a plane element of a cold-formed section against the maximum ratios of EN 1993-1-3 table "
            "5.1 for design by calculation: flanges with no lip (b/t ≤ 50), a single lip (b/t ≤ 60, c/t ≤ 50) "
            "or a double lip (b/t ≤ 90, c/t ≤ 60, d/t ≤ 50), internal elements (b/t ≤ 500) and webs "
            "(45° ≤ φ ≤ 90°, h/t ≤ 500·sin φ), and the edge stiffener proportions 0.2 ≤ c/b ≤ 0.6 and "
            "0.1 ≤ d/b ≤ 0.3 of clause 5.2(2)."
        ),
        keywords=(
            "EN 1993-1-3",
            "cold-formed",
            "table 5.1",
            "width to thickness",
            "maximum b/t",
            "lip proportions",
            "edge stiffener",
            "c/b",
            "Eurocode 3",
            "欧标",
            "冷弯型钢",
            "宽厚比限值",
            "卷边",
            "几何比例",
        ),
        inputs=(
            Param(
                "element",
                "unstiffened_flange: one free edge. single_lip_flange: flange with an edge fold c. "
                "double_lip_flange: flange with folds c and d. internal_element: supported on both edges "
                "(including trapezoidal sheeting flanges). web: inclined or vertical web of height h.",
                kind="choice",
                choices=ELEMENTS,
            ),
            Param(
                "width",
                "Width b of the flange or element, or the web height h, as defined in table 5.1.",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param("thickness", "Design core thickness t.", unit="mm", symbol="t", **_POS),
            Param("lip_depth", "Edge fold c (lipped flanges).", unit="mm", symbol="c", required=False, **_POS),
            Param(
                "second_lip_depth", "Second edge fold d (double lip).", unit="mm", symbol="d", required=False, **_POS
            ),
            Param(
                "web_angle",
                "Web inclination φ to the flange (webs).",
                unit="deg",
                symbol="φ",
                required=False,
                **_POS,
                hard_max=180.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("governing_ratio", "Largest ratio of a dimension to its table 5.1 limit; above 1 is outside.", "1"),
            Output("width_ratio", "b/t (or h/t).", "1", "b/t"),
            Output("width_limit", "Table 5.1 limit for b/t (or h/t).", "1"),
            Output("lip_ratio", "c/t.", "1", "c/t"),
            Output("lip_limit", "Table 5.1 limit for c/t.", "1"),
            Output("lip_to_width", "c/b, between 0.2 and 0.6.", "1", "c/b"),
            Output("second_lip_ratio", "d/t.", "1", "d/t"),
            Output("second_lip_limit", "Table 5.1 limit for d/t.", "1"),
            Output("second_lip_to_width", "d/b, between 0.1 and 0.3.", "1", "d/b"),
        ),  # fmt: skip
        formulas=(
            "no lip: b/t ≤ 50;   single lip: b/t ≤ 60, c/t ≤ 50",
            "double lip: b/t ≤ 90, c/t ≤ 60, d/t ≤ 50",
            "internal element: b/t ≤ 500;   web: 45° ≤ φ ≤ 90°,  h/t ≤ 500·sin φ",
            "0.2 ≤ c/b ≤ 0.6   (5.2a);   0.1 ≤ d/b ≤ 0.3   (5.2b)",
        ),
        assumptions=("Dimensions are measured as drawn in table 5.1.",),
        limitations=(
            "Outside these limits the resistance and serviceability are to be verified by testing.",
            "The lip proportions of 5.2(2) do not apply where effective section properties are determined by testing and calculations.",
        ),
        sources=(EN_1993_1_3,),
        related=("mechanical/G-7001", "mechanical/G-7002"),
        formula=_formula,
    )
)
