"""mechanical/V-1115 — allowable stress of clad plate counting the cladding, GB/T 150.1-2024 clause 5.4.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1115"

GB_543 = Source(
    title="GB/T 150.1-2024 Pressure vessels, Part 1: General requirements, clause 5.4.3 (allowable stress of "
    "clad plate), formula (2)",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. For clad plate whose bond "
    "between cladding and base reaches grade 2 or better of NB/T 47002, the strength of the cladding may be "
    "counted in design, with the allowable stress at design temperature "
    "[σ]t = ([σ]1·δ1 + [σ]2·δ2)/(δ1 + δ2) (2): [σ]1 and [σ]2 the allowable stresses of base and cladding "
    "at design temperature, δ1 the nominal thickness of the base and δ2 the thickness of the cladding "
    "without its corrosion allowance. NB/T 47002 was not read. The casting quality factor of ASME UG-24 and "
    "the cladding rules of ASME UCL-23 are not covered: no readable source was found for them.",
)


def _formula(v, ctx):
    s1, s2, t1, t2 = v["base_allowable_stress"], v["clad_allowable_stress"], v["base_thickness"], v["clad_thickness"]
    total = t1 + t2
    combined = (s1 * t1 + s2 * t2) / total
    return {
        "allowable_stress": combined,
        "total_thickness": total,
        "ratio_to_base": combined / s1,
        "equivalent_base_thickness": combined * total / s1,
    }


def _positive(name, text, unit, symbol):
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Allowable stress of clad plate counting the cladding (GB/T 150.1)",
        version="1.0.0",
        summary=(
            "Gives the allowable stress of clad plate when the cladding is counted in the strength, by "
            "GB/T 150.1-2024 clause 5.4.3: the thickness-weighted mean of the allowable stresses of base and "
            "cladding at design temperature."
        ),
        keywords=(
            "clad plate",
            "cladding strength",
            "clad allowable stress",
            "composite plate",
            "stainless clad",
            "GB/T 150.1 5.4.3",
            "复合板",
            "复合板许用应力",
            "覆层",
            "基层",
            "覆层计入强度",
        ),
        inputs=(
            _positive(
                "base_allowable_stress",
                "Allowable stress of the base material at design temperature.",
                "MPa",
                "[σ]_1^t",
            ),
            _positive(
                "clad_allowable_stress", "Allowable stress of the cladding at design temperature.", "MPa", "[σ]_2^t"
            ),
            _positive("base_thickness", "Nominal thickness of the base plate.", "mm", "δ_1"),
            _positive("clad_thickness", "Thickness of the cladding without its corrosion allowance.", "mm", "δ_2"),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress of the clad plate.", "MPa", "[σ]^t"),
            Output("total_thickness", "Thickness δ1 + δ2 that goes with it.", "mm", "δ_1+δ_2"),
            Output("ratio_to_base", "Allowable stress over that of the base material.", "1", "[σ]^t/[σ]_1^t"),
            Output(
                "equivalent_base_thickness",
                "Thickness of base material alone with the same strength, [σ]t(δ1 + δ2)/[σ]1.",
                "mm",
                "δ_eq",
                intermediate=True,
            ),
        ),
        formulas=("[σ]t = ([σ]1·δ1 + [σ]2·δ2)/(δ1 + δ2)", "δ_eq = [σ]t·(δ1 + δ2)/[σ]1"),
        assumptions=(
            "The bond between cladding and base reaches grade 2 or better of NB/T 47002.",
            "Both allowable stresses are taken at the design temperature.",
        ),
        limitations=(
            "When the cladding is not counted, design on the base plate alone; this calculation is not needed.",
            "Weld overlay and loose linings are not covered.",
            "The corrosion allowance of the cladding is taken off before it is given here.",
        ),
        sources=(GB_543,),
        related=("mechanical/V-1003", "mechanical/V-1111", "mechanical/V-7110"),
        formula=_formula,
    )
)
