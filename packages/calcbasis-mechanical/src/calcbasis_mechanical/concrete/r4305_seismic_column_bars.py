"""mechanical/R-4305 — Bars and dense ties of a frame column in an earthquake (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE_GRADE,
    GRADES,
    SCOPE,
    cube,
    gb50010,
    gb50011,
    gb55008,
)
from ._column import (
    SYSTEM,
)

CALC_ID = "mechanical/R-4305"
LEAST = {
    "frame": {"one": 1.00, "two": 0.80, "three": 0.70, "four": 0.60},
    "other": {"one": 0.90, "two": 0.70, "three": 0.60, "four": 0.50},
    "hard": {"one": 1.10, "two": 0.90, "three": 0.80, "four": 0.70},
}


def _formula(v, ctx):
    grade, b = v["seismic_grade"], v["width"]
    h = v["height"] if v["height"] is not None else b
    long, short, d = max(b, h), min(b, h), v["bar_diameter"]
    transfer, corner, foot = v["kind"] == "transfer", v["kind"] == "corner", v["foot"] == "yes"
    clear = v["clear_height"] * 1000.0
    stout = v["shear_span_ratio"] is not None and v["shear_span_ratio"] <= 2.0
    percent = LEAST["hard" if transfer or corner else v["system"]][grade]
    percent += (0.05 if v["steel"] == "HRB400" else 0.0) + (0.10 if cube(v["concrete"]) > 60.0 else 0.0)
    whole = stout or transfer or (corner and grade in ("one", "two"))
    length = clear if whole else max(long, clear / 6.0, 500.0)
    if foot and not whole:
        length = max(length, clear / 3.0)
    times, close = (6.0 if grade == "one" else 8.0), (100.0 if grade in ("one", "two") or foot else 150.0)
    small = 10.0 if grade == "one" else 8.0
    ties, legs = v["tie_diameter"], v["leg_distance"]
    loose = (
        not foot
        and legs is not None
        and ((grade == "one" and ties > 12.0 and legs <= 150.0) or (grade == "two" and ties >= 10.0 and legs <= 200.0))
    )
    spacing = 150.0 if loose else min(times * d, close)
    if grade in ("three", "four") and long <= 400.0:
        small = 6.0
    if stout or transfer:
        spacing = min(spacing, 100.0, 6.0 * d)
    if transfer:
        small = 10.0
    apart = {"one": 200.0, "two": max(250.0, 20.0 * ties), "three": max(250.0, 20.0 * ties), "four": 300.0}[grade]
    result = {
        "least_ratio": percent,
        "least_steel": percent / 100.0 * b * h,
        "least_side": 0.0020 * b * h,
        "dense_length": length / 1000.0,
        "whole_height": 1.0 if whole else 0.0,
        "largest_spacing": spacing,
        "least_diameter": small,
        "largest_leg_distance": apart,
        "outer_spacing": (10.0 if grade in ("one", "two") else 15.0) * d,
    }
    if v["steel_area"] is not None:
        ratio = 100.0 * v["steel_area"] / (b * h)
        result["steel_ratio"] = ratio
        if ratio < percent * (1.0 - 1e-9):
            ctx.warn("too_little_steel", f"All bars together must reach {percent:.3g} % of the section.")
        if ratio > 5.0 * (1.0 + 1e-9):
            ctx.warn("too_much_steel", "All bars together must stay below 5 % of the section.")
    if ties < small:
        ctx.warn("thin_ties", f"The ties at the ends must be at least {small:.0f} mm thick.")
    if v["spacing"] is not None and v["spacing"] > spacing * (1.0 + 1e-9):
        ctx.warn("ties_too_far", f"The ties at the ends may be at most {spacing:.4g} mm apart.")
    if legs is not None and legs > apart * (1.0 + 1e-9):
        ctx.warn("legs_too_far", f"The legs of the ties may be at most {apart:.4g} mm apart.")
    if stout and grade == "one":
        ctx.warn(
            "short_column",
            "In a short column of grade one the bars of one face should stay below 1.2 % of the section (11.4.13).",
        )
    if short < 300.0:
        ctx.warn("too_thin", "A column needs sides of at least 300 mm (GB 55008, 4.4.4).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars and dense ties of a frame column in an earthquake (GB/T 50010)",
        version="1.0.0",
        summary="Least and most bars of a concrete frame column, and length, spacing and diameter of the dense ties at its ends, to GB 55008, 4.4.9, and GB/T 50010, 11.4.12 to 11.4.18.",
        keywords=(
            "seismic detailing",
            "dense ties",
            "confinement zone",
            "minimum reinforcement",
            "column ends",
            "柱箍筋加密区",
            "加密区长度",
            "柱纵筋最小总配筋率",
            "柱根",
            "箍筋肢距",
            "抗震构造",
            "GB 55008",
            "GB 50010",
        ),
        inputs=(
            GRADES,
            SYSTEM,
            Param(
                "kind",
                "Kind of column. transfer: it carries a wall above.",
                kind="choice",
                choices=("inner", "edge", "corner", "transfer"),
            ),
            positive("width", "Side of the section.", "mm", "b"),
            positive("height", "Other side. Left out: a square.", "mm", "h", False),
            positive("clear_height", "Clear height of the column.", "m", "H_n"),
            CONCRETE_GRADE,
            Param("steel", "Grade of the bars along the column.", kind="choice", choices=("HRB400", "HRB500")),
            positive("bar_diameter", "Diameter of the thinnest bar along the column.", "mm", "d"),
            positive("steel_area", "Area of all bars, if it is known.", "mm**2", "A_s", False),
            positive("tie_diameter", "Diameter of the ties.", "mm", "d_v"),
            positive("spacing", "Spacing of the ties at the ends, if it is known.", "mm", "s", False),
            positive(
                "leg_distance", "Distance of the tie legs across the section, if it is known.", "mm", "a_v", False
            ),
            positive("shear_span_ratio", "Shear span ratio of the column. Left out: above 2.", "1", "λ", False),
            Param(
                "foot",
                "yes: the lower end of the column at the footing or the basement.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an end at a floor above",
            ),
        ),
        outputs=(
            Output("least_ratio", "Least ratio of all bars.", "percent", "ρ_min"),
            Output("least_steel", "Least area of all bars.", "mm**2", "A_min"),
            Output("least_side", "Least bars of each face.", "mm**2", "A_f"),
            Output("steel_ratio", "Ratio of the given bars, at most 5 %.", "percent", "ρ"),
            Output("dense_length", "Length of the dense ties from the end of the column.", "m", "l_d"),
            Output("whole_height", "1 if the dense ties go over the whole height, else 0.", "1", "k_h"),
            Output("largest_spacing", "Largest spacing of the dense ties.", "mm", "s_max"),
            Output("least_diameter", "Least diameter of the dense ties.", "mm", "d_min"),
            Output("largest_leg_distance", "Largest distance of the legs.", "mm", "a_max"),
            Output(
                "outer_spacing",
                "Largest spacing of the ties between the dense zones. They need half the amount of the dense ties.",
                "mm",
                "s_o",
            ),
        ),
        formulas=(
            "ρ_min for grades one to four: 0.90, 0.70, 0.60, 0.50 %; frames alone 1.00, 0.80, 0.70, 0.60 %; corner and transfer columns 1.10, 0.90, 0.80, 0.70 %",
            "HRB400: 0.05 % more; above C60: 0.10 % more; A_min = ρ_min·b·h, A_f = 0.20 % of b·h",
            "l_d = max(b, h, H_n/6, 500 mm), at the foot at least H_n/3",
            "l_d = H_n for λ ≤ 2, transfer columns, and corner columns of grades one and two",
            "s_max = min(6·d, 100 mm) for one, min(8·d, 100 mm) for two, min(8·d, 150 mm) for three and four (100 mm at the foot)",
            "150 mm above the foot: grade one with d_v > 12 mm and a_v ≤ 150 mm, grade two with d_v ≥ 10 mm and a_v ≤ 200 mm",
            "λ ≤ 2 or transfer column: s_max ≤ min(6·d, 100 mm)",
            "d_min = 10, 8, 8, 8 mm; 6 mm for three and four with sides up to 400 mm; transfer columns 10 mm",
            "a_max = 200 mm for one, max(250 mm, 20·d_v) for two and three, 300 mm for four; s_o = 10·d for one and two, 15·d for three and four",
        ),
        assumptions=(
            "The ends of the column may yield in a strong earthquake. Dense ties keep the concrete there together.",
        ),
        limitations=(
            SCOPE,
            "The amount of ties by volume follows R-4306.",
            "Dense ties also go 500 mm above and below a stiff floor slab on the ground.",
            "Laps of the bars keep out of the dense zones.",
        ),
        sources=(
            gb55008("4.4.9, 4.4.11", "Least bars and dense ties of columns, and transfer columns."),
            gb50010("11.4.12 to 11.4.15, 11.4.18", "Bars, dense zones, legs and ties between the zones."),
            gb50011("6.3.9", "Dense zone at the foot of the column."),
        ),
        related=(
            "mechanical/R-4306",
            "mechanical/R-4304",
            "mechanical/R-4005",
            "mechanical/L-8116",
        ),
        formula=_formula,
    )
)
