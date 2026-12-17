"""mechanical/V-8306 — channel pass partition plate thickness, GB/T 151-2026 clause 8.1.4."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8306"

GB_814 = Source(
    title="GB/T 151-2026 Heat exchangers, clause 8.1.4 (pass partitions), formula (8-7), tables 8-2 and 8-3",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2026 edition and restated here in our own words. Calculated thickness of a "
    "channel pass partition δ = b·√(Δp·B/(1.5·[σ]t)) (8-7): b is the plate dimension shown in table 8-2, Δp "
    "the pressure difference across the partition (twice the calculated pressure drop between the two sides "
    "unless specified otherwise, with the impact of the inlet flow added where needed), [σ]t the allowable "
    "stress of the plate at design temperature and B the dimension factor of table 8-2, read for the edge "
    "conditions (three edges fixed and one simply supported; long edges fixed and short edges simply "
    "supported; short edges fixed and long edges simply supported) and the ratio a/b, with interpolation. "
    "Table 8-2 is not reproduced, so B is an input. Table 8-3 gives the minimum nominal thickness by "
    "nominal diameter and material; it is not reproduced either, and the result still has to be compared "
    "with it. Clause 8.1.4.3: a longitudinal baffle in the shell is at least 6 mm thick when sealed to the "
    "shell by sealing strips and at least 8 mm when welded to it, and may be checked by the same formula "
    "(V-8317). TEMA RCB-9.13 was not read.",
)


def partition_thickness(width: float, pressure_difference: float, factor: float, allowable: float) -> float:
    """Formula (8-7), mm."""
    return width * math.sqrt(pressure_difference * factor / (1.5 * allowable))


def allowable_difference(width: float, thickness: float, factor: float, allowable: float) -> float:
    """Formula (8-7) solved for Δp, MPa."""
    return 1.5 * allowable * thickness**2 / (factor * width**2)


def positive(name, text, unit, symbol, required=True):
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


PLATE_WIDTH = positive(
    "plate_dimension", "Plate dimension b as defined in table 8-2 for the edge conditions.", "mm", "b"
)
PRESSURE_DIFFERENCE = positive(
    "pressure_difference",
    "Pressure difference Δp across the plate (twice the calculated pressure drop unless specified otherwise).",
    "MPa",
    "Δp",
)
SIZE_FACTOR = Param(
    "dimension_factor",
    "Dimension factor B read from table 8-2 for the edge conditions and a/b (between 0.020 and 0.750).",
    unit="1",
    symbol="B",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_min=0.02,
    soft_max=0.75,
)
ALLOWABLE = positive("allowable_stress", "Allowable stress of the plate at design temperature.", "MPa", "[σ]^t")
THICKNESS = positive(
    "plate_thickness",
    "Thickness of the plate less corrosion on both sides; give it to get the allowable pressure difference.",
    "mm",
    "δ_n",
    required=False,
)


def evaluate(v, ctx, minimum: float = 0.0):
    calculated = partition_thickness(
        v["plate_dimension"], v["pressure_difference"], v["dimension_factor"], v["allowable_stress"]
    )
    out = {"calculated_thickness": calculated, "required_thickness": max(calculated, minimum)}
    if v.get("plate_thickness") is not None:
        t = v["plate_thickness"]
        out["allowable_pressure_difference"] = allowable_difference(
            v["plate_dimension"], t, v["dimension_factor"], v["allowable_stress"]
        )
        if t < out["required_thickness"] * (1.0 - 1.0e-9):
            ctx.warn("thickness_below_required", "The plate is thinner than the required thickness.")
    return out


def _formula(v, ctx):
    out = evaluate(v, ctx)
    del out["required_thickness"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pass partition plate thickness (GB/T 151)",
        version="1.0.0",
        summary=(
            "Gives the calculated thickness of a channel pass partition plate by GB/T 151-2026 formula (8-7) "
            "from the plate dimension, the pressure difference across it, the dimension factor B of table 8-2 "
            "and the allowable stress, and the allowable pressure difference of a chosen thickness."
        ),
        keywords=(
            "pass partition",
            "partition plate thickness",
            "channel partition",
            "pass partition pressure difference",
            "GB/T 151 8.1.4",
            "分程隔板",
            "分程隔板厚度",
            "管箱隔板",
            "隔板两侧压差",
        ),
        inputs=(PLATE_WIDTH, PRESSURE_DIFFERENCE, SIZE_FACTOR, ALLOWABLE, THICKNESS),
        outputs=(
            Output("calculated_thickness", "Calculated thickness of the partition.", "mm", "δ"),
            Output(
                "allowable_pressure_difference", "Pressure difference the given thickness can carry.", "MPa", "Δp_max"
            ),
        ),
        formulas=("δ = b·√(Δp·B/(1.5·[σ]t))", "Δp_max = 1.5·[σ]t·δ_n²/(B·b²)"),
        assumptions=(
            "Flat rectangular plate with the edge conditions for which B was read.",
            "B is read from table 8-2 of GB/T 151-2026 with interpolation on a/b.",
        ),
        limitations=(
            "The minimum nominal thickness of table 8-3 is not checked; compare the result with it.",
            "Corrosion allowance (both sides of the plate) is not added.",
            "Partitions with stiffeners are not covered.",
        ),
        sources=(GB_814,),
        related=("mechanical/V-8317", "mechanical/V-8308", "mechanical/V-9103"),
        formula=_formula,
    )
)
