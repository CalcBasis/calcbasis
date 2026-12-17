"""mechanical/V-1107 — nominal design stress from the European rules (PED Annex I 7.1.2, EN 13445-3 clause 6)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1107"

PED = Source(
    title="Directive 2014/68/EU (Pressure Equipment Directive), Annex I, 7.1 Allowable stresses",
    license_status="public_domain",
    note="Section 7.1.2 was read at legislation.gov.uk: for predominantly static loads below the creep range "
    "the general membrane stress may not exceed the smaller of 2/3·R_e/t and 5/12·R_m/20 for ferritic steel; "
    "2/3·R_e/t for austenitic steel with elongation above 30 %, or alternatively the smaller of 5/6·R_e/t and "
    "1/3·R_m/t when elongation is above 35 %; 10/19·R_e/t and 1/3·R_m/20 for cast steel; 2/3·R_e/t for "
    "aluminium; 2/3·R_e/t and 5/12·R_m/20 for aluminium alloys that are not precipitation hardened. R_e/t is "
    "the 1.0 % proof strength for austenitic steel and unalloyed aluminium and the upper yield or 0.2 % proof "
    "strength otherwise.",
)
EN13445 = Source(
    title="EN 13445-3, Unfired pressure vessels, Part 3: Design, clause 6: maximum allowed values of the "
    "nominal design stress",
    license_status="method_cited",
    note="The harmonised standard takes these fractions for the normal operating load cases (safety factors "
    "1.5 on yield and 2.4 on tensile strength for ferritic steel, 1.5, 1.2 and 3 for austenitic steel). The "
    "standard was not read; the values here come from the Directive. Its limits for testing and exceptional "
    "load cases and its alternative route for ferritic steels are not included.",
)

MATERIALS = (
    "ferritic_steel",
    "austenitic_steel_elongation_30_to_35",
    "austenitic_steel_elongation_above_35",
    "cast_steel",
    "aluminium",
    "aluminium_alloy_not_precipitation_hardened",
)


def design_stress(material: str, yield_t: float, tensile_20: float | None, tensile_t: float | None, calc_id: str):
    """(f, value from yield, value from tensile strength or None)."""

    def need(value, name, why):
        if value is None:
            raise CalcError(
                "missing_input", f"{calc_id}: {name} is needed for {why}.", hint="See the material standard."
            )
        return value

    if material == "ferritic_steel" or material == "aluminium_alloy_not_precipitation_hardened":
        a, b = 2.0 / 3.0 * yield_t, 5.0 / 12.0 * need(tensile_20, "tensile_strength_20", "this material")
        return min(a, b), a, b
    if material == "cast_steel":
        a, b = 10.0 / 19.0 * yield_t, need(tensile_20, "tensile_strength_20", "cast steel") / 3.0
        return min(a, b), a, b
    if material == "austenitic_steel_elongation_above_35":
        a = 2.0 / 3.0 * yield_t
        b = min(
            5.0 / 6.0 * yield_t, need(tensile_t, "tensile_strength_t", "austenitic steel above 35 % elongation") / 3.0
        )
        return max(a, b), a, b
    return 2.0 / 3.0 * yield_t, 2.0 / 3.0 * yield_t, None


def _formula(v, ctx):
    f, from_yield, other = design_stress(
        v["material"], v["yield_strength_t"], v["tensile_strength_20"], v["tensile_strength_t"], CALC_ID
    )
    out = {"design_stress": f, "yield_based_stress": from_yield}
    if other is not None:
        out["tensile_based_stress"] = other
    return out


def _stress(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Nominal design stress by the European rules (PED Annex I, EN 13445-3)",
        version="1.0.0",
        summary=(
            "Maximum general membrane stress allowed by the Pressure Equipment Directive, Annex I 7.1.2, which "
            "EN 13445-3 uses as the nominal design stress f for normal operation: from yield or proof strength "
            "at temperature and tensile strength, for ferritic, austenitic and cast steel and aluminium."
        ),
        keywords=(
            "nominal design stress",
            "EN 13445 design stress",
            "PED allowable stress",
            "Rp0.2/1.5",
            "Rm/2.4",
            "austenitic design stress",
            "欧标名义设计应力",
            "许用应力 EN 13445",
            "设计应力 f",
            "PED 许用应力",
        ),
        inputs=(
            Param(
                "material",
                "Material class; austenitic steel by its elongation after rupture.",
                kind="choice",
                choices=MATERIALS,
            ),
            _stress(
                "yield_strength_t",
                "Yield or proof strength at the calculation temperature: 1.0 % proof strength for austenitic "
                "steel and unalloyed aluminium, upper yield or 0.2 % proof strength otherwise.",
                "R_e/t",
            ),
            _stress(
                "tensile_strength_20",
                "Minimum tensile strength at 20 °C (not needed for austenitic steel or aluminium).",
                "R_m/20",
                False,
            ),
            _stress(
                "tensile_strength_t",
                "Tensile strength at the calculation temperature (austenitic steel above 35 % elongation).",
                "R_m/t",
                False,
            ),
        ),
        outputs=(
            Output("design_stress", "Nominal design stress for normal operation.", "MPa", "f"),
            Output("yield_based_stress", "Value from the yield or proof strength.", "MPa", "f_y", intermediate=True),
            Output(
                "tensile_based_stress",
                "Value from the tensile strength, or the alternative for austenitic steel.",
                "MPa",
                "f_m",
                intermediate=True,
            ),
        ),
        formulas=(
            "ferritic steel, aluminium alloys: f = min(2/3·R_e/t, 5/12·R_m/20)",
            "austenitic steel, A > 30 %: f = 2/3·R_e/t; A > 35 %: f = max[2/3·R_e/t, min(5/6·R_e/t, 1/3·R_m/t)]",
            "cast steel: f = min(10/19·R_e/t, 1/3·R_m/20); aluminium: f = 2/3·R_e/t",
        ),
        assumptions=("Predominantly static loading at a temperature below the creep range.",),
        limitations=(
            "Testing and exceptional load cases, the alternative route for ferritic steels, fine-grained and "
            "specially heat-treated steels and creep are not covered.",
            "The strength values come from the material standard; none are stored here.",
        ),
        sources=(PED, EN13445),
        related=("mechanical/V-2006", "mechanical/V-1304", "mechanical/V-1102", "mechanical/V-1005"),
        formula=_formula,
    )
)
