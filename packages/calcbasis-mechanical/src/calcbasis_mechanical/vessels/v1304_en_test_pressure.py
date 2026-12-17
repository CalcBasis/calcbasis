"""mechanical/V-1304 — hydrostatic test pressure by the Pressure Equipment Directive and EN 13445-5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1304"

PED = Source(
    title="Directive 2014/68/EU (Pressure Equipment Directive), Annex I, sections 3.2.2 and 7.4",
    license_status="public_domain",
    note="Section 7.4: for pressure vessels the hydrostatic test pressure of section 3.2.2 is no less than the "
    "greater of (a) the maximum loading to which the equipment may be subject in service, taking into account "
    "its maximum allowable pressure and its maximum allowable temperature, multiplied by 1,25, and (b) the "
    "maximum allowable pressure multiplied by 1,43. Read on 2026-12-17 in the consolidated text linked here. "
    "The directive is European Union law and free to reuse.",
    url="https://legislation.gov.uk/eudr/2014/68/annexes?view=plain",
)
EN13445 = Source(
    title="EN 13445-5 Unfired pressure vessels, Part 5: Inspection and testing, clause 10.2.3 (standard "
    "hydrostatic test)",
    license_status="method_cited",
    note="The harmonised standard writes requirement (a) of the directive as 1.25·P_d·f_a/f_t, with f_a the "
    "nominal design stress at the test temperature and f_t at the design temperature: the test at ambient "
    "temperature must load the vessel as the design pressure does at the design temperature. Restated from "
    "general knowledge of the standard, which was not read; its further rules (testing groups, static head, "
    "limit on the stress during the test) are not reproduced.",
)


def _formula(v, ctx):
    ps = v["maximum_allowable_pressure"]
    ratio = v["design_stress_test"] / v["design_stress_design"]
    if ratio < 1.0 - 1e-12:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the design stress at the test temperature is lower than at the design temperature.",
            hint="The test is made near ambient temperature, where the design stress is the higher of the "
            "two; check that the two values are not exchanged.",
        )
    by_stress = 1.25 * ps * ratio
    by_pressure = 1.43 * ps
    if ratio > 3.0:
        ctx.warn(
            "high_stress_ratio",
            f"A stress ratio of {ratio:.3g} is unusually high; when the design temperature is in the creep "
            "range the standard has separate rules, and the test pressure can overstress the cold vessel.",
        )
    return {
        "test_pressure": max(by_stress, by_pressure),
        "pressure_by_stress_ratio": by_stress,
        "pressure_by_factor": by_pressure,
        "stress_ratio": ratio,
        "stress_ratio_governs": 1.0 if by_stress > by_pressure else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydrostatic test pressure (PED and EN 13445-5)",
        version="1.0.0",
        summary=(
            "Minimum hydrostatic test pressure of a pressure vessel under the European Pressure Equipment "
            "Directive, as written in EN 13445-5: the greater of 1.25·PS·f_a/f_t and 1.43·PS, with f_a and "
            "f_t the nominal design stresses at test and design temperature."
        ),
        keywords=(
            "hydrostatic test pressure",
            "PED test pressure",
            "EN 13445 test pressure",
            "1.43 PS",
            "1.25 stress ratio",
            "proof test",
            "Pressure Equipment Directive",
            "欧标水压试验压力",
            "耐压试验",
            "液压试验压力",
            "试验压力",
            "承压设备指令",
        ),
        inputs=(
            Param(
                "maximum_allowable_pressure",
                "Maximum allowable pressure PS of the vessel (the design pressure P_d of the chamber).",
                unit="MPa",
                symbol="PS",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_stress_test",
                "Nominal design stress f_a at the test temperature of the material that gives the highest ratio.",
                unit="MPa",
                symbol="f_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_stress_design",
                "Nominal design stress f_t at the maximum allowable (design) temperature of the same material.",
                unit="MPa",
                symbol="f_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("test_pressure", "Minimum hydrostatic test pressure.", "MPa", "P_t"),
            Output("pressure_by_stress_ratio", "Value (a): 1.25·PS·f_a/f_t.", "MPa", "P_t,a"),
            Output("pressure_by_factor", "Value (b): 1.43·PS.", "MPa", "P_t,b"),
            Output("stress_ratio", "Ratio of the design stresses at test and design temperature.", "1", "f_a/f_t"),
            Output(
                "stress_ratio_governs",
                "1 when value (a) governs, 0 when value (b) governs.",
                "1",
                "k_a",
                intermediate=True,
            ),
        ),
        formulas=(
            "P_t = max(1.25·PS·f_a/f_t, 1.43·PS)",
            "value (a) governs when f_a/f_t > 1.43/1.25 = 1.144",
        ),
        assumptions=(
            "The maximum loading in service is the design pressure at the design temperature, so that "
            "requirement (a) becomes the stress ratio; other loadings are not considered.",
            "The material entered is the one of the main pressure-bearing parts with the highest ratio the "
            "standard asks for.",
        ),
        limitations=(
            "The static head of the test liquid, the limit of the standard on the stress in each part during "
            "the test, testing group 4 vessels and vessels in the creep range are not covered.",
            "A pneumatic or combined test, allowed only where a hydrostatic test is harmful or impractical, "
            "is not covered.",
            "The directive sets essential requirements; the manufacturer's chosen code may ask for more.",
        ),
        sources=(PED, EN13445),
        related=("mechanical/V-1301", "mechanical/V-1305", "mechanical/V-1002"),
        formula=_formula,
    )
)
