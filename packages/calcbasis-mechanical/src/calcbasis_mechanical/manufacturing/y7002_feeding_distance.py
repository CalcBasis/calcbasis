"""mechanical/Y-7002 — feeding distance of a riser on steel castings."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IOWA_FEED, IOWA_RED, scope_error

CALC_ID = "mechanical/Y-7002"


SAND = {"furan": 1.0, "green": 1.09, "zircon": 0.96, "chromite": 0.88}
STEEL = {
    "1025": 1.0,
    "1522": 0.97,
    "4125": 0.98,
    "4135": 0.97,
    "8620": 0.96,
    "8630": 0.95,
    "4330": 0.97,
    "4340": 0.86,
}
CHILL = {"none": (1.0, 1.0), "end": (1.19, 1.38), "drag": (0.95, 1.0)}


def _curve(x: float, factors: tuple[float, ...], last: float, limit: float) -> float:
    if x > last:
        return limit
    value = 0.0
    for factor in factors:
        value = value * x + factor
    return value


def _formula(v, ctx):
    thick, ratio = v["thickness"], v["width"] / v["thickness"]
    if ratio < 1.0:
        raise scope_error(CALC_ID, "the width is smaller than the thickness.", "Exchange the two sizes.")
    if not 25.4 * (1 - 1e-9) <= thick <= 304.8 * (1 + 1e-9):
        ctx.warn("outside_tested_thickness", "The rules were made for sections of 25.4 to 304.8 mm (1 to 12 in).")
    base = _curve(ratio, (-4.29e-4, 0.01741, -0.2661, 1.991, 1.97), 15.0, 9.0)
    riser = _curve(ratio, (2.803e-4, -2.874e-3, -0.03551, 0.5726, 1.094), 7.0, 3.05)
    end = _curve(ratio, (-1.269e-3, 0.02856, -0.2761, 1.446, 0.852), 7.0, 4.2)
    far, zone = CHILL[v["chill"]]
    # table of the source: 0.94, 1, 1.06 and 1.12 at 30, 60, 90 and 120 K
    factor = SAND[v["sand"]] * STEEL[v["steel"]] * (1.0 + 0.002 * (v["superheat"] - 60.0))
    distance = base * far * factor * thick
    length = 0.0
    if v["riser_diameter"] is not None:
        half = 0.5 * v["riser_diameter"]
        square = (half + distance) ** 2 - 0.25 * v["width"] ** 2
        if square < half**2:
            ctx.warn("corner_not_reached", "The riser does not reach the corners of this wide section.")
        else:
            length = math.sqrt(square) - half
    return {
        "feeding_distance": distance,
        "base_ratio": base,
        "condition_factor": factor,
        "riser_zone": riser * thick,
        "end_zone": end * zone * thick,
        "section_length": length,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Feeding distance of a riser on steel castings",
        version="1.0.0",
        summary="Feeding distance, riser zone and end zone of plates and bars of carbon and low alloy steel from width over thickness, with factors for sand, steel and superheat and the effect of chills.",
        keywords=(
            "feeding distance",
            "riser zone",
            "end zone",
            "chill",
            "steel casting",
            "补缩距离",
            "冒口区",
            "末端区",
            "冷铁",
        ),
        inputs=(
            Param(
                "thickness", "Thickness of the section.", unit="mm", symbol="T", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "width",
                "Width of the section, at least the thickness.",
                unit="mm",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("sand", "Kind of sand.", kind="choice", choices=("furan", "green", "zircon", "chromite")),
            Param(
                "steel",
                "Kind of steel.",
                kind="choice",
                choices=("1025", "1522", "4125", "4135", "8620", "8630", "4330", "4340"),
            ),
            Param(
                "superheat",
                "Pouring temperature above liquidus.",
                unit="delta_degC",
                symbol="ΔT",
                hard_max=120.0,
                hard_min=30.0,
            ),
            Param(
                "chill",
                "Chill at the end, or in the drag midway between two risers.",
                kind="choice",
                choices=("none", "end", "drag"),
                required=False,
                default="none",
                default_reason="no chill",
            ),
            Param(
                "riser_diameter",
                "Diameter of the riser, to get the length along the section.",
                unit="mm",
                symbol="D_R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("feeding_distance", "Feeding distance from the edge of the riser to the far corner.", "mm", "FD"),
            Output("base_ratio", "Feeding distance over thickness for the base conditions.", "1", "f_0"),
            Output("condition_factor", "Product of the factors for sand, steel and superheat.", "1", "C_t"),
            Output("riser_zone", "Length kept sound by the riser alone, base conditions.", "mm", "RZL"),
            Output("end_zone", "Length kept sound by the end, base conditions.", "mm", "EZL"),
            Output(
                "section_length",
                "Length along the middle of the section that one riser feeds on one side; zero without a riser diameter.",
                "mm",
                "L_s",
            ),
        ),
        formulas=(
            "f_0 = −4.29·10⁻⁴·x⁴ + 0.01741·x³ − 0.2661·x² + 1.991·x + 1.97, x = W/T ≤ 15, then 9.0",
            "FD = f_0·C_t·T (·1.19 with an end chill, ·0.95 with a drag chill)",
            "L_s = √((D_R/2 + FD)² − W²/4) − D_R/2",
        ),
        assumptions=(
            "Plate or bar of constant section with a free end, riser on one side.",
            "The section is judged sound when no shrinkage shows on an X-ray film.",
        ),
        limitations=(
            "For carbon and low alloy steel only; high alloy steel, iron and light metals follow other rules.",
            "Factors between the tabulated superheats are taken on a straight line.",
            "Between two risers there is no end zone; use the riser zone on each side.",
        ),
        sources=(
            IOWA_FEED,
            IOWA_RED,
        ),
        related=(
            "mechanical/Y-7003",
            "mechanical/Y-7001",
            "mechanical/Y-7005",
        ),
        formula=_formula,
    )
)
