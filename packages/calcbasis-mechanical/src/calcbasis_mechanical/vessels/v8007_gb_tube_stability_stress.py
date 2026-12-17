"""mechanical/V-8007 — allowable axial compressive stress of a heat exchanger tube, GB/T 151-2026 clause 8.3.2.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8007"
SAFETY_FACTOR = 1.5
SUPPORTS = ("no_baffles", "baffled")

GB_832 = Source(
    title="GB/T 151-2026 Heat exchangers, clause 8.3.2.2 (allowable stability stress of plain tubes), formulas "
    "(8-12) to (8-15) and figure 8-2",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2026 edition and restated here in our own words. Coefficient "
    "C_r = π·√(2·E/R_eL) (8-12); radius of gyration of the tube i = 0.25·√(d² + (d − 2δ_t)²) (8-13); for "
    "C_r ≤ l_cr/i the allowable stress is π²·E/(1.5·(l_cr/i)²) (8-14), otherwise "
    "(R_eL/1.5)·(1 − (l_cr/i)/(2·C_r)) (8-15); the result is not above the allowable stress of the tube at "
    "design temperature. Figure 8-2 gives the buckling length: half the length between tubesheets when "
    "there is no baffle; otherwise the largest of the two tubesheet-to-baffle spans divided by √2 and of "
    "the baffle-to-baffle spans the tube crosses. The two branches meet at R_eL/3 when l_cr/i = C_r; the "
    "unit tests check this. The clause covers plain tubes only. The tube axial stress itself (clause 8.4) "
    "is not calculated here. ASME UHX-13 and TEMA were not read for this calculation.",
)


def radius_of_gyration(outside_diameter: float, wall: float) -> float:
    return 0.25 * math.sqrt(outside_diameter**2 + (outside_diameter - 2.0 * wall) ** 2)


def stability_stress(slenderness: float, modulus: float, yield_strength: float) -> float:
    """Formulas (8-14) and (8-15), before the cap at the allowable tensile stress."""
    c_r = math.pi * math.sqrt(2.0 * modulus / yield_strength)
    if c_r <= slenderness:
        return math.pi**2 * modulus / (SAFETY_FACTOR * slenderness**2)
    return (yield_strength / SAFETY_FACTOR) * (1.0 - slenderness / (2.0 * c_r))


def _need(v, name: str, why: str) -> float:
    if v.get(name) is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs {name} {why}.",
            hint=f"Give {name}, read from the tube bundle drawing as in figure 8-2.",
        )
    return v[name]


def _formula(v, ctx):
    d, wall = v["tube_outside_diameter"], v["tube_wall_thickness"]
    if 2.0 * wall >= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: twice the wall ({2.0 * wall:.4g} mm) is not below the outside diameter ({d:.4g} mm).",
            hint="Check the tube outside diameter and wall thickness.",
        )
    if v["support"] == "no_baffles":
        length = _need(v, "tubesheet_span", "when there is no baffle")
        l_cr = length / 2.0
    else:
        end = _need(v, "end_span", "for a baffled bundle")
        l_cr = max(end / math.sqrt(2.0), v.get("baffle_span") or 0.0)
    e, rel = v["elastic_modulus"], v["yield_strength"]
    i = radius_of_gyration(d, wall)
    slenderness = l_cr / i
    c_r = math.pi * math.sqrt(2.0 * e / rel)
    buckling = stability_stress(slenderness, e, rel)
    allowable = min(buckling, v["allowable_stress"])
    if buckling > v["allowable_stress"]:
        ctx.warn("tensile_allowable_governs", "The stability value is above [σ]t of the tube, so [σ]t governs.")
    return {
        "allowable_compressive_stress": allowable,
        "stability_stress": buckling,
        "buckling_length": l_cr,
        "radius_of_gyration": i,
        "slenderness": slenderness,
        "limit_slenderness": c_r,
    }


def _positive(name, text, unit, symbol, required=True):
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Allowable axial compressive stress of exchanger tubes (GB/T 151)",
        version="1.0.0",
        summary=(
            "Gives the allowable axial compressive (stability) stress of a plain heat exchanger tube by "
            "GB/T 151-2026 clause 8.3.2.2, from the tube section, the unsupported spans, the elastic modulus "
            "and the yield strength, capped by the allowable stress of the tube."
        ),
        keywords=(
            "tube buckling",
            "tube axial compression",
            "allowable tube compressive stress",
            "tube stability",
            "unsupported tube span",
            "fixed tubesheet",
            "GB/T 151 8.3.2",
            "换热管稳定许用压应力",
            "换热管轴向稳定",
            "换热管失稳",
            "受压失稳当量长度",
        ),
        inputs=(
            _positive("tube_outside_diameter", "Tube outside diameter d.", "mm", "d"),
            _positive("tube_wall_thickness", "Tube wall thickness δ_t.", "mm", "δ_t"),
            Param(
                "support",
                "Tube support between the tubesheets: no baffle, or baffles or support plates.",
                kind="choice",
                choices=SUPPORTS,
            ),
            _positive(
                "tubesheet_span", "Tube length L between the tubesheets (no baffles).", "mm", "L", required=False
            ),
            _positive(
                "end_span",
                "Larger of the two spans between a tubesheet and the nearest baffle the tube passes through "
                "(baffled bundle).",
                "mm",
                "a",
                required=False,
            ),
            _positive(
                "baffle_span",
                "Largest span between two neighbouring baffles the tube passes through (baffled bundle). "
                "Leave out when the end spans are the only ones.",
                "mm",
                "c",
                required=False,
            ),
            _positive("elastic_modulus", "Elastic modulus of the tube at design temperature.", "MPa", "E^t"),
            _positive("yield_strength", "Yield strength of the tube at design temperature.", "MPa", "R_eL^t"),
            _positive(
                "allowable_stress",
                "Allowable stress of the tube at design temperature, the upper limit of the result.",
                "MPa",
                "[σ]_t^t",
            ),
        ),
        outputs=(
            Output("allowable_compressive_stress", "Allowable axial compressive stress.", "MPa", "[σ]_cr^t"),
            Output("stability_stress", "Stability value before the cap at [σ]t.", "MPa", "σ_st"),
            Output("buckling_length", "Buckling length l_cr of figure 8-2.", "mm", "l_cr", intermediate=True),
            Output("radius_of_gyration", "Radius of gyration i of the tube.", "mm", "i", intermediate=True),
            Output("slenderness", "Slenderness l_cr/i.", "1", "λ", intermediate=True),
            Output("limit_slenderness", "Coefficient C_r.", "1", "C_r", intermediate=True),
        ),
        formulas=(
            "C_r = π·√(2·E/R_eL); i = 0.25·√(d² + (d − 2δ_t)²)",
            "l_cr = L/2 (no baffles); l_cr = max(a/√2, c) (baffled)",
            "[σ]cr = π²·E/(1.5·(l_cr/i)²) (C_r ≤ l_cr/i); [σ]cr = (R_eL/1.5)·(1 − (l_cr/i)/(2·C_r)) (C_r > l_cr/i)",
            "[σ]cr not above [σ]t",
        ),
        assumptions=(
            "Plain tubes expanded or welded into both tubesheets.",
            "The spans are those of the tube with the longest unsupported lengths, such as a tube in the "
            "baffle window.",
        ),
        limitations=(
            "Finned and other enhanced tubes are not covered.",
            "The axial stress in the tubes is not calculated; compare it with this allowable separately.",
        ),
        sources=(GB_832,),
        related=("mechanical/V-8008", "mechanical/V-8401", "mechanical/V-8314"),
        formula=_formula,
    )
)
