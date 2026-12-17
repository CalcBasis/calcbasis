"""mechanical/V-1118 — thickness tolerances of hot-rolled steel plate (EN 10029 classes A to D)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1118"

EN10029 = Source(
    title="EN 10029, Hot-rolled steel plates 3 mm thick or above: tolerances on dimensions and shape",
    license_status="method_cited",
    note="Lower and upper limits on the nominal thickness for classes A, B, C and D in eight thickness ranges "
    "from 3 mm to 250 mm, and the largest thickness difference within one plate by plate width, restated in "
    "this project's own table. The standard was not read: the values were taken from a supplier's public "
    "reproduction of its tables (Zhejiang Guanyu, tubingchina.com), which does not say which edition it "
    "follows. Each range is taken to include its lower bound. GB/T 709 and ASME SA-20 tolerances were not "
    "read and are not included.",
)

# (lower bound of the range, upper bound) -> per class (minus, plus) in mm
RANGES = (
    (3.0, 5.0, {"A": (0.4, 0.8), "B": (0.3, 0.9), "C": (0.0, 1.2), "D": (0.6, 0.6)}),
    (5.0, 8.0, {"A": (0.4, 1.1), "B": (0.3, 1.2), "C": (0.0, 1.5), "D": (0.75, 0.75)}),
    (8.0, 15.0, {"A": (0.5, 1.2), "B": (0.3, 1.4), "C": (0.0, 1.7), "D": (0.85, 0.85)}),
    (15.0, 25.0, {"A": (0.6, 1.3), "B": (0.3, 1.6), "C": (0.0, 1.9), "D": (0.95, 0.95)}),
    (25.0, 40.0, {"A": (0.8, 1.4), "B": (0.3, 1.9), "C": (0.0, 2.2), "D": (1.1, 1.1)}),
    (40.0, 80.0, {"A": (1.0, 1.8), "B": (0.3, 2.5), "C": (0.0, 2.8), "D": (1.4, 1.4)}),
    (80.0, 150.0, {"A": (1.0, 2.2), "B": (0.3, 2.9), "C": (0.0, 3.2), "D": (1.6, 1.6)}),
    (150.0, 250.0, {"A": (1.2, 2.4), "B": (0.3, 3.3), "C": (0.0, 3.6), "D": (1.8, 1.8)}),
)
# plate width ranges (lower bounds, mm) and, per thickness range, the largest thickness difference in a plate
WIDTHS = (600.0, 2000.0, 2500.0, 3000.0, 3500.0, 4000.0)
DIFFERENCE = (
    (0.8, 0.9, 0.9, None, None, None),
    (0.9, 0.9, 1.0, 1.0, None, None),
    (0.9, 1.0, 1.0, 1.1, 1.1, 1.2),
    (1.0, 1.1, 1.2, 1.2, 1.3, 1.4),
    (1.1, 1.2, 1.2, 1.3, 1.3, 1.4),
    (1.2, 1.3, 1.4, 1.4, 1.5, 1.6),
    (1.3, 1.4, 1.5, 1.5, 1.6, 1.7),
    (1.4, 1.5, 1.6, 1.6, 1.7, None),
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
    width = v["plate_width"]
    if width is not None:
        j = max(k for k, low in enumerate(WIDTHS) if width >= low)
        difference = DIFFERENCE[i][j]
        if difference is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the table has no value for a {width:g} mm wide plate "
                f"of {t:g} mm. No result is returned.",
                hint="Leave plate_width out to get the thickness limits alone.",
            )
        out["thickness_difference"] = difference
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thickness tolerances of hot-rolled steel plate (EN 10029)",
        version="1.0.0",
        summary=(
            "Lower and upper thickness limits of a hot-rolled steel plate by EN 10029 tolerance class A, B, C or "
            "D, the smallest and largest thickness that may be delivered, and the largest thickness difference "
            "within one plate."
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
                hard_max=250.0,
            ),
            Param(
                "tolerance_class",
                "Tolerance class ordered: A, B (fixed minus 0.3 mm), C (no minus) or D (symmetrical).",
                kind="choice",
                choices=("A", "B", "C", "D"),
            ),
            Param(
                "plate_width",
                "Plate width, for the thickness difference within the plate (optional).",
                unit="mm",
                symbol="w",
                required=False,
                hard_min=600.0,
                hard_max=5500.0,
            ),
        ),
        outputs=(
            Output("minimum_thickness", "Smallest thickness that may be delivered.", "mm", "t_min"),
            Output("maximum_thickness", "Largest thickness that may be delivered.", "mm", "t_max"),
            Output("lower_tolerance", "Minus tolerance on the nominal thickness.", "mm", "c_1"),
            Output("upper_tolerance", "Plus tolerance on the nominal thickness.", "mm", "c_+"),
            Output("thickness_difference", "Largest thickness difference within one plate.", "mm", "Δt"),
        ),
        formulas=("t_min = t_n − c_1, t_max = t_n + c_+   (c_1, c_+ from the table by thickness range and class)",),
        assumptions=("The class is the one agreed in the order; the standard itself has no default class.",),
        limitations=(
            "Hot-rolled plate of 3 mm to 250 mm only; strip, sheet and clad plate follow other standards.",
            "EN 10029 only; GB/T 709 and ASME SA-20 are not included.",
        ),
        sources=(EN10029,),
        related=("mechanical/V-1003", "mechanical/V-2012", "mechanical/V-1004"),
        formula=_formula,
    )
)
