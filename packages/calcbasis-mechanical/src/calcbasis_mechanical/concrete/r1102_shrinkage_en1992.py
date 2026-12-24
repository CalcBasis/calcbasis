"""mechanical/R-1102 — Shrinkage of concrete (EN 1992-1-1)."""

from __future__ import annotations

import itertools
import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    CEMENT,
    CYLINDER,
    check_range,
    en1992,
)

CALC_ID = "mechanical/R-1102"


def _formula(v, ctx):
    f, moist, age, start = v["concrete_strength"], v["humidity"], v["age"], v["drying_age"]
    check_range("en1992", f, None, CALC_ID)
    if not 20.0 * (1 - 1e-9) <= moist <= 100.0 * (1 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the humidity must be 20 to 100 %.",
            hint="Use about 50 % inside and 80 % outside.",
        )
    if age < start:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: age must not be below drying_age.", hint="Both count from the day of casting."
        )
    size = 2.0 * v["area"] / v["perimeter"]
    first, second = {"slow": (3.0, 0.13), "normal": (4.0, 0.12), "rapid": (6.0, 0.11)}[v["cement_class"]]
    damp = 1.55 * (1.0 - (moist / 100.0) ** 3)
    basic = 0.85 * (220.0 + 110.0 * first) * math.exp(-second * (f + 8.0) / 10.0) * damp / 1e3
    points = ((100.0, 1.0), (200.0, 0.85), (300.0, 0.75), (500.0, 0.70))
    thick = 0.70
    if size <= 100.0:
        thick = 1.0
    else:
        for (x0, y0), (x1, y1) in itertools.pairwise(points):
            if x0 < size <= x1:
                thick = y0 + (y1 - y0) * (size - x0) / (x1 - x0)
    gone = (age - start) / (age - start + 0.04 * math.sqrt(size**3))
    own = 2.5 * (f - 10.0) / 1e3
    done = 1.0 - math.exp(-0.2 * math.sqrt(age))
    drying = gone * thick * basic
    result = {
        "shrinkage": drying + done * own,
        "drying_shrinkage": drying,
        "own_shrinkage": done * own,
        "final_shrinkage": thick * basic + own,
        "basic_drying": basic,
        "notional_size": size,
        "size_factor": thick,
        "drying_share": gone,
        "own_share": done,
    }
    if v["length"] is not None:
        result["shortening"] = result["shrinkage"] * v["length"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shrinkage of concrete (EN 1992-1-1)",
        version="1.0.0",
        summary="Drying shrinkage and autogenous shrinkage of concrete at any age, to EN 1992-1-1, 3.1.4 and Annex B.",
        keywords=(
            "concrete slab shrinks",
            "dries and shortens",
            "混凝土板干燥",
            "干燥缩短",
            "shrinkage",
            "drying shrinkage",
            "autogenous shrinkage",
            "shrinkage strain",
            "relative humidity",
            "notional size",
            "EN 1992",
            "Eurocode 2",
            "混凝土收缩",
            "干燥收缩",
            "自收缩",
            "收缩应变",
        ),
        inputs=(
            CYLINDER,
            positive(
                "humidity",
                "Relative humidity of the air around the member, about 50 % inside and 80 % outside.",
                "percent",
                "RH",
            ),
            positive("area", "Area of the concrete section.", "mm**2", "A_c"),
            positive("perimeter", "Length of the edge of the section that dries.", "mm", "u"),
            positive("drying_age", "Age at which drying begins, normally the end of curing.", "day", "t_s"),
            Param(
                "age",
                "Age at which you want the shrinkage.",
                unit="day",
                symbol="t",
                default=25550.0,
                default_reason="70 years",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            CEMENT,
            positive("length", "Length of a member that can shorten freely.", "m", "L", False),
        ),
        outputs=(
            Output("shrinkage", "Total shrinkage strain at this age.", "mm/m", "ε_cs"),
            Output("drying_shrinkage", "Part from drying.", "mm/m", "ε_cd"),
            Output("own_shrinkage", "Autogenous part, from the hardening itself.", "mm/m", "ε_ca"),
            Output("final_shrinkage", "Total shrinkage strain after a very long time.", "mm/m", "ε_inf"),
            Output("basic_drying", "Drying shrinkage of a thin member after a very long time.", "mm/m", "ε_cd0"),
            Output("notional_size", "Notional size of the member.", "mm", "h_0"),
            Output("size_factor", "Factor for the size.", "1", "k_h"),
            Output("drying_share", "Part of the drying shrinkage that has happened.", "1", "β_ds"),
            Output("own_share", "Part of the autogenous shrinkage that has happened.", "1", "β_as"),
            Output("shortening", "Shortening of the length, if given.", "mm", "ΔL"),
        ),
        formulas=(
            "ε_cs = ε_cd + ε_ca",
            "ε_cd = β_ds·k_h·ε_cd0",
            "ε_cd0 = 0.85·(220 + 110·α_1)·exp(−α_2·f_cm/10)·β_RH·10⁻³, f_cm = f_ck + 8",
            "α_1 = 3, 4, 6 and α_2 = 0.13, 0.12, 0.11 for slow, normal and rapid cement",
            "β_RH = 1.55·[1 − (RH/100)³]",
            "k_h = 1.0, 0.85, 0.75, 0.70 for h_0 = 100, 200, 300, 500 mm and more, linear between, h_0 = 2·A_c/u",
            "β_ds = (t − t_s)/[(t − t_s) + 0.04·√h_0³]",
            "ε_ca = β_as·2.5·(f_ck − 10)·10⁻³, β_as = 1 − exp(−0.2·√t)",
            "ε_inf = k_h·ε_cd0 + 2.5·(f_ck − 10)·10⁻³",
            "ΔL = ε_cs·L",
        ),
        assumptions=(
            "Nothing holds the member back.",
            "The strain is in mm/m, so 0.5 means half a millimetre on each metre.",
        ),
        limitations=(
            "Annex B is informative. A National Annex may give other values.",
            "Real drying shrinkage differs from the mean value by about 30 % either way.",
            "Members that dry on one side only bend. This is not covered.",
            "If something holds the member back, shrinkage gives tension and cracks, see mechanical/R-2510.",
        ),
        sources=(
            en1992("3.1.4 (6)", "Total shrinkage, size and time."),
            en1992("Annex B.2", "Basic drying shrinkage."),
        ),
        related=(
            "mechanical/R-1101",
            "mechanical/R-2510",
            "mechanical/R-2513",
        ),
        formula=_formula,
    )
)
