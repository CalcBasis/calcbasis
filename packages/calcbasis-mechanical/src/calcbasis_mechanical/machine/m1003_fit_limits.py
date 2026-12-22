"""mechanical/M-1003 — clearance and interference of a fit from its limit deviations (ISO 286-1)."""

from __future__ import annotations

from calcbasis import Calculation, Check, Output, Param, Source, register

CALC_ID = "mechanical/M-1003"

ISO_286 = Source(
    title="ISO 286-1:1988, ISO system of limits and fits - Part 1: Bases of tolerances, deviations and fits",
    publisher="ISO; read as the identical Indian Standard IS 919 (Part 1):1993",
    license_status="method_cited",
    section="4.3 to 4.10 (definitions); B.3 (worked limits of size)",
    url="https://law.resource.org/pub/in/bis/S01/is.919.1.1993.pdf",
    note="Limits of size are the nominal size plus the limit deviations. Minimum clearance is the smallest hole "
    "minus the largest shaft, maximum clearance the largest hole minus the smallest shaft; a negative "
    "difference is an interference. The variation of a fit is the sum of the two tolerances. ISO 286-1:2010 "
    "replaced this edition and was not read.",
)

NOMINAL_SIZE = Param(
    "nominal_size",
    "Nominal (basic) size shared by the hole and the shaft.",
    unit="mm",
    symbol="D",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def deviation(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=-10.0, hard_max=10.0)


HOLE_UPPER = deviation(
    "hole_upper_deviation", "Upper limit deviation of the hole, with its sign (H7 at 40 mm: +0.025 mm).", "ES"
)
HOLE_LOWER = deviation(
    "hole_lower_deviation", "Lower limit deviation of the hole, with its sign (0 for an H hole).", "EI"
)
SHAFT_UPPER = deviation(
    "shaft_upper_deviation", "Upper limit deviation of the shaft, with its sign (0 for an h shaft).", "es"
)
SHAFT_LOWER = deviation("shaft_lower_deviation", "Lower limit deviation of the shaft, with its sign.", "ei")

ORDER_CHECKS = (
    Check(
        "hole_deviations_in_order",
        "hard",
        "The upper deviation of the hole must not be below its lower deviation (ES ≥ EI).",
        lambda v: v["hole_upper_deviation"] >= v["hole_lower_deviation"],
        hint="Check the signs: for a P7 hole both deviations are negative and ES is the one nearer zero.",
    ),
    Check(
        "shaft_deviations_in_order",
        "hard",
        "The upper deviation of the shaft must not be below its lower deviation (es ≥ ei).",
        lambda v: v["shaft_upper_deviation"] >= v["shaft_lower_deviation"],
        hint="Check the signs: for a g6 shaft both deviations are negative and es is the one nearer zero.",
    ),
)


def fit_type(min_clearance: float, max_clearance: float) -> float:
    """1 clearance fit, 2 transition fit, 3 interference fit (ISO 286-1 4.10.1 to 4.10.3)."""
    if min_clearance >= 0.0:
        return 1.0
    return 3.0 if max_clearance <= 0.0 else 2.0


def _formula(v, ctx):
    d = v["nominal_size"]
    upper_hole, lower_hole = v["hole_upper_deviation"], v["hole_lower_deviation"]
    upper_shaft, lower_shaft = v["shaft_upper_deviation"], v["shaft_lower_deviation"]
    smallest = lower_hole - upper_shaft
    largest = upper_hole - lower_shaft
    out = {
        "max_clearance": largest,
        "min_clearance": smallest,
        "fit_type": fit_type(smallest, largest),
        "fit_variation": largest - smallest,
        "hole_max_size": d + upper_hole,
        "hole_min_size": d + lower_hole,
        "shaft_max_size": d + upper_shaft,
        "shaft_min_size": d + lower_shaft,
        "hole_tolerance": upper_hole - lower_hole,
        "shaft_tolerance": upper_shaft - lower_shaft,
    }
    if smallest < 0.0:
        out["max_interference"] = -smallest
    if largest < 0.0:
        out["min_interference"] = -largest
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fit of a hole and a shaft: clearance, interference and type of fit",
        version="1.0.0",
        summary=(
            "Limits of size, largest and smallest clearance or interference, variation of the fit and type of "
            "fit (clearance, transition or interference) for a hole and shaft whose limit deviations are known, "
            "by the definitions of ISO 286-1. The deviations of a tolerance class such as H7 or g6 are inputs."
        ),
        keywords=(
            "ISO 286",
            "GB/T 1800",
            "limits and fits",
            "clearance fit",
            "transition fit",
            "interference fit",
            "hole and shaft tolerance",
            "H7/g6",
            "配合",
            "极限间隙",
            "极限过盈",
            "间隙配合",
            "过渡配合",
            "过盈配合",
            "孔轴公差",
            "配合公差",
        ),
        inputs=(NOMINAL_SIZE, HOLE_UPPER, HOLE_LOWER, SHAFT_UPPER, SHAFT_LOWER),
        outputs=(
            Output(
                "max_clearance", "Largest clearance; negative when even the loosest pair interferes.", "mm", "S_max"
            ),
            Output("min_clearance", "Smallest clearance; negative when the tightest pair interferes.", "mm", "S_min"),
            Output("max_interference", "Largest interference, when there is one.", "mm", "U_max"),
            Output("min_interference", "Smallest interference, for an interference fit.", "mm", "U_min"),
            Output("fit_type", "1 clearance fit, 2 transition fit, 3 interference fit."),
            Output("fit_variation", "Variation of the fit: sum of the two tolerances.", "mm", "T_f"),
            Output("hole_max_size", "Largest permitted hole.", "mm", "D_max"),
            Output("hole_min_size", "Smallest permitted hole.", "mm", "D_min"),
            Output("shaft_max_size", "Largest permitted shaft.", "mm", "d_max"),
            Output("shaft_min_size", "Smallest permitted shaft.", "mm", "d_min"),
            Output("hole_tolerance", "Tolerance of the hole.", "mm", "T_h", intermediate=True),
            Output("shaft_tolerance", "Tolerance of the shaft.", "mm", "T_s", intermediate=True),
        ),
        formulas=(
            "S_max = ES − ei",
            "S_min = EI − es",
            "U_max = −S_min, U_min = −S_max",
            "T_f = (ES − EI) + (es − ei)",
            "D_max = D + ES, D_min = D + EI, d_max = D + es, d_min = D + ei",
        ),
        assumptions=(
            "Both parts are at the reference temperature of 20 °C.",
            "Form errors stay inside the limits of size (envelope requirement).",
        ),
        limitations=(
            "Does not look up the deviations of a tolerance class; take them from ISO 286-2 or GB/T 1800.2.",
            "The extreme values are rare when both parts are made around the middle of their tolerance; see "
            "mechanical/M-1011 for a statistical estimate.",
        ),
        checks=ORDER_CHECKS,
        sources=(ISO_286,),
        related=("mechanical/M-1014", "mechanical/M-1010", "mechanical/M-1011", "mechanical/B-57"),
        formula=_formula,
    )
)
