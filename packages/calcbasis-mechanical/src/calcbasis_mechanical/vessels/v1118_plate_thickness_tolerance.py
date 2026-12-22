"""mechanical/V-1118 — thickness tolerances of hot-rolled steel plate (EN 10029 classes A to D)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1118"

EN10029 = Source(
    title="EN 10029:2010, Hot-rolled steel plates 3 mm thick or above: tolerances on dimensions and shape, "
    "clause 6.1 and table 1",
    license_status="method_cited",
    note="Lower and upper limits on the nominal thickness for classes A, B, C and D in nine thickness ranges "
    "from 3 mm to 400 mm, restated in this project's own table; if the order names no class, class A applies "
    "(6.1). Read on 2026-12-22 in the public preview of SIST EN 10029:2011 (the Slovenian adoption of "
    "EN 10029:2010, standards.iteh.ai), whose table 1 also agrees with the values quoted in issue 460. Each "
    "range includes its lower bound; the last range includes 400 mm. Version 1.0.0 used the withdrawn 1991 "
    "edition (taken from a supplier's reproduction that named no edition), with a table of the thickness "
    "difference within one plate that the 2010 edition no longer contains. GB/T 709 and ASME SA-20 tolerances "
    "were not read and are not included.",
)

# (lower bound of the range, upper bound) -> per class (minus, plus) in mm
RANGES = (
    (3.0, 5.0, {"A": (0.3, 0.7), "B": (0.3, 0.7), "C": (0.0, 1.0), "D": (0.5, 0.5)}),
    (5.0, 8.0, {"A": (0.4, 0.8), "B": (0.3, 0.9), "C": (0.0, 1.2), "D": (0.6, 0.6)}),
    (8.0, 15.0, {"A": (0.5, 0.9), "B": (0.3, 1.1), "C": (0.0, 1.4), "D": (0.7, 0.7)}),
    (15.0, 25.0, {"A": (0.6, 1.0), "B": (0.3, 1.3), "C": (0.0, 1.6), "D": (0.8, 0.8)}),
    (25.0, 40.0, {"A": (0.7, 1.3), "B": (0.3, 1.7), "C": (0.0, 2.0), "D": (1.0, 1.0)}),
    (40.0, 80.0, {"A": (0.9, 1.7), "B": (0.3, 2.3), "C": (0.0, 2.6), "D": (1.3, 1.3)}),
    (80.0, 150.0, {"A": (1.1, 2.1), "B": (0.3, 2.9), "C": (0.0, 3.2), "D": (1.6, 1.6)}),
    (150.0, 250.0, {"A": (1.2, 2.4), "B": (0.3, 3.3), "C": (0.0, 3.6), "D": (1.8, 1.8)}),
    (250.0, 400.0, {"A": (1.3, 3.5), "B": (0.3, 4.5), "C": (0.0, 4.8), "D": (2.4, 2.4)}),
)


def thickness_range(thickness: float) -> int:
    for i, (low, high, _) in enumerate(RANGES):
        if low <= thickness < high or (i == len(RANGES) - 1 and thickness == high):
            return i
    raise ValueError(thickness)


def _formula(v, ctx):
    t = v["nominal_thickness"]
    i = thickness_range(t)
    minus, plus = RANGES[i][2][v["tolerance_class"]]
    out = {
        "lower_tolerance": minus,
        "upper_tolerance": plus,
        "minimum_thickness": t - minus,
        "maximum_thickness": t + plus,
    }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thickness tolerances of hot-rolled steel plate (EN 10029)",
        version="2.0.0",
        summary=(
            "Lower and upper thickness limits of a hot-rolled steel plate by EN 10029 tolerance class A, B, C or "
            "D (2010 edition), and the smallest and largest thickness that may be delivered."
        ),
        keywords=(
            "plate thickness tolerance",
            "EN 10029",
            "plate under-tolerance",
            "class B plate",
            "minimum plate thickness",
            "mill tolerance plate",
            "钢板厚度偏差",
            "钢板负偏差",
            "厚度公差",
            "钢板厚度允许偏差",
        ),
        inputs=(
            Param(
                "nominal_thickness",
                "Nominal (ordered) plate thickness.",
                unit="mm",
                symbol="t_n",
                hard_min=3.0,
                hard_max=400.0,
            ),
            Param(
                "tolerance_class",
                "Tolerance class ordered: A, B (fixed minus 0.3 mm), C (no minus) or D (symmetrical).",
                kind="choice",
                choices=("A", "B", "C", "D"),
            ),
        ),
        outputs=(
            Output("minimum_thickness", "Smallest thickness that may be delivered.", "mm", "t_min"),
            Output("maximum_thickness", "Largest thickness that may be delivered.", "mm", "t_max"),
            Output("lower_tolerance", "Minus tolerance on the nominal thickness.", "mm", "c_1"),
            Output("upper_tolerance", "Plus tolerance on the nominal thickness.", "mm", "c_+"),
        ),
        formulas=("t_min = t_n − c_1, t_max = t_n + c_+   (c_1, c_+ from the table by thickness range and class)",),
        assumptions=(
            "The class is the one agreed in the order; if none is named, the 2010 edition applies class A, but no default is assumed here.",
        ),
        limitations=(
            "Hot-rolled plate of 3 mm to 400 mm only; strip, sheet and clad plate follow other standards.",
            "EN 10029:2010 only (the 1991 edition had other values); GB/T 709 and ASME SA-20 are not included.",
        ),
        sources=(EN10029,),
        related=("mechanical/V-1003", "mechanical/V-2012", "mechanical/V-1004"),
        formula=_formula,
    )
)
