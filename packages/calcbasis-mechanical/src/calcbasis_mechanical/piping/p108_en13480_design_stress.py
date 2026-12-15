"""mechanical/P-108 — EN 13480-3 time-independent design stress from yield and tensile strength."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-108"
CLASSES = ("non_austenitic", "austenitic_a30_to_35", "austenitic_a35_or_more", "cast_steel")

EN13480_5 = Source(
    title="EN 13480-3, Metallic industrial piping, Part 3: Design and calculation, clause 5.2 "
    "(time-independent nominal design stress)",
    license_status="method_cited",
    note="Steels other than austenitic, and austenitic steels with elongation A below 30 %: f = min(R_eH,t or "
    "R_p0.2,t /1.5; R_m/2.4). Austenitic, 30 % ≤ A < 35 %: f = min(R_p1.0,t/1.5; R_m/2.4). Austenitic, "
    "A ≥ 35 %: f = R_p1.0,t/1.5, or, when R_m,t is available, min(R_p1.0,t/1.2; R_m,t/3) if that is higher. "
    "Cast steel: f = min(R_p0.2,t/1.9; R_m/3). The standard was not read; the rules are restated from general "
    "knowledge of it (they parallel EN 13445-3 Table 6-1). A public comparison report by G. Antaki for the U.S. "
    "Department of Energy (PRE-L-02, 2024) confirms the 1.5 and 2.4 divisors, the 1.2 divisor for austenitic "
    "steel with A ≥ 35 % and the 1.9 and 3 divisors for castings; it quotes R_m/2.4 rather than R_m,t/3 "
    "alongside the 1.2 divisor, which differs from what is implemented here and could not be resolved without "
    "the standard.",
    url="https://www.energy.gov/sites/default/files/2024-08/"
    "Report%20-%20EN%2013480%2C%20ASME%20B31%20Comparison%20-%2021%20A.pdf",
)


def _formula(v, ctx):
    kind = v["material_class"]
    proof, rm, rm_t = v["proof_strength"], v["tensile_strength"], v["tensile_strength_at_temperature"]
    if kind != "austenitic_a35_or_more" and rm is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: material_class {kind} needs tensile_strength (minimum R_m at room temperature).",
            hint="Take R_m from the material standard, for example EN 10216-2 or EN 10217.",
        )
    if rm is not None and proof > rm:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the proof strength ({proof:g} MPa) is above the tensile strength ({rm:g} MPa).",
            hint="Check that the two values were not swapped.",
        )
    out = {}
    if kind in ("non_austenitic", "austenitic_a30_to_35"):
        by_yield, by_tensile = proof / 1.5, rm / 2.4
    elif kind == "cast_steel":
        by_yield, by_tensile = proof / 1.9, rm / 3.0
    else:
        by_yield, by_tensile = proof / 1.5, None
        if rm_t is not None:
            alternative = min(proof / 1.2, rm_t / 3.0)
            out["alternative_design_stress"] = alternative
            if alternative > by_yield:
                by_yield = alternative
                ctx.warn(
                    "alternative_rule_governs",
                    "The design stress is set by min(R_p1.0,t/1.2; R_m,t/3), which is higher than "
                    "R_p1.0,t/1.5. At this stress level austenitic steel deforms plastically by up to about "
                    "1 %; check that flanged joints and close-tolerance parts can accept it.",
                )
    f = by_yield if by_tensile is None else min(by_yield, by_tensile)
    out["design_stress"] = f
    out["stress_from_proof_strength"] = by_yield
    if by_tensile is not None:
        out["stress_from_tensile_strength"] = by_tensile
    return out


register(
    Calculation(
        id=CALC_ID,
        name="EN 13480-3 design stress from proof and tensile strength",
        version="1.0.0",
        summary=(
            "Time-independent nominal design stress f of a piping material by EN 13480-3 clause 5.2, from its "
            "minimum proof (yield) strength at the calculation temperature and its tensile strength, for "
            "non-austenitic steel, austenitic steel by elongation class, and cast steel."
        ),
        keywords=(
            "EN 13480 design stress",
            "nominal design stress f",
            "Rp0.2 over 1.5",
            "Rm over 2.4",
            "austenitic Rp1.0 design stress",
            "欧标设计应力",
            "许用应力 EN 13480",
            "Rp0.2/1.5 Rm/2.4",
        ),
        inputs=(
            Param(
                "material_class",
                "non_austenitic: ferritic, martensitic and duplex steels, and austenitic steels with elongation "
                "A below 30 %. austenitic_a30_to_35 and austenitic_a35_or_more: austenitic steels by minimum "
                "elongation after fracture. cast_steel: steel castings. No default.",
                kind="choice",
                choices=CLASSES,
            ),
            Param(
                "proof_strength",
                "Minimum proof or yield strength at the calculation temperature: R_eH,t or R_p0.2,t for "
                "non-austenitic and cast steel, R_p1.0,t for austenitic steel.",
                unit="MPa",
                symbol="R_p,t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tensile_strength",
                "Minimum tensile strength R_m at room temperature. Needed except for austenitic steel with A ≥ 35 %.",
                unit="MPa",
                symbol="R_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tensile_strength_at_temperature",
                "Austenitic steel with A ≥ 35 % only: minimum tensile strength R_m,t at the calculation "
                "temperature, to apply the alternative rule min(R_p1.0,t/1.2; R_m,t/3). Optional.",
                unit="MPa",
                symbol="R_m,t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_stress", "Time-independent nominal design stress.", "MPa", "f"),
            Output(
                "stress_from_proof_strength",
                "Value from the proof strength rule that applies.",
                "MPa",
                intermediate=True,
            ),
            Output("stress_from_tensile_strength", "Value from the tensile strength rule.", "MPa", intermediate=True),
            Output(
                "alternative_design_stress",
                "min(R_p1.0,t/1.2; R_m,t/3) for austenitic steel with A ≥ 35 %, when R_m,t is given.",
                "MPa",
                intermediate=True,
            ),
        ),
        formulas=(
            "f = min(R_p0.2,t/1.5; R_m/2.4)   (non-austenitic)",
            "f = min(R_p1.0,t/1.5; R_m/2.4)   (austenitic, 30 % ≤ A < 35 %)",
            "f = max(R_p1.0,t/1.5; min(R_p1.0,t/1.2; R_m,t/3))   (austenitic, A ≥ 35 %)",
            "f = min(R_p0.2,t/1.9; R_m/3)   (cast steel)",
        ),
        assumptions=(
            "The strengths are the minimum specified values of the material standard for the product form and "
            "thickness.",
            "Temperature below the creep range.",
        ),
        limitations=(
            "The creep range is not covered: there the design stress is also limited by the creep rupture "
            "strength divided by a safety factor, and the lower value governs.",
            "Does not hold material data; it does not give the design stress for testing conditions.",
            "Not for non-ferrous metals, nickel alloys or bolting, which have their own rules.",
        ),
        sources=(EN13480_5,),
        related=("mechanical/P-206", "mechanical/P-107", "mechanical/P-229"),
        formula=_formula,
    )
)
