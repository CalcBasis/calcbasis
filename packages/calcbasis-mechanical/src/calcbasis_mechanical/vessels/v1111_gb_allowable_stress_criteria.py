"""mechanical/V-1111 — allowable stress from the GB/T 150.1 safety factors (Table 1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1111"

TABLE_1 = Source(
    title="GB/T 150.1-2024 Pressure vessels, Part 1: General requirements, clause 5.4.1 and Table 1 (basis of "
    "allowable stress for materials other than bolting; clause 4.4 in the 2011 edition)",
    license_status="method_cited",
    note="The allowable stress is the lowest of: R_m/2.7 (R_m/3.0 for aluminium, copper and their alloys); "
    "R_eL (or R_p0.2)/1.5; the yield or proof strength at design temperature over 1.5; and, for steels, "
    "titanium and nickel, the 100 000 h rupture strength R_D^t/1.5 and the 1 % in 100 000 h creep limit "
    "R_n^t/1.0. Note 1: for austenitic high-alloy steel below the creep range, where slight permanent "
    "deformation is acceptable, the allowable stress may be raised to 0.9·R_p0.2^t, not above R_p0.2/1.5; "
    "not for flanges and other parts where slight deformation causes leakage. First read from the public copy of the 2011 "
    "edition at law.resource.org (marked as the draft for approval), where the cap in note 1 is garbled. Checked "
    "on 2026-12-17 against Table 1 of the 2024 edition: the factors are the same and the cap R_p0.2/1.5 is "
    "confirmed; the 2024 table lists zirconium with the factors of aluminium and copper, and lets "
    "R_p1.0 be used as the yield strength where GB/T 150.2 gives it. Bolting (Table 2) is not covered.",
)

MATERIALS = ("carbon_low_alloy_steel", "high_alloy_steel", "titanium", "nickel", "aluminium", "copper")
NO_CREEP = ("aluminium", "copper")


def _formula(v, ctx):
    material = v["material"]
    tensile, yield_ = v["tensile_strength"], v["yield_strength"]
    if yield_ > tensile:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the yield strength cannot be above the tensile strength.",
            hint="Check the two room-temperature values.",
        )
    factor = 3.0 if material in NO_CREEP else 2.7
    criteria = {"tensile_criterion": tensile / factor, "yield_criterion": yield_ / 1.5}
    hot = v["yield_at_temperature"]
    nine_tenths = v["yield_basis"] == "nine_tenths"
    if nine_tenths and material != "high_alloy_steel":
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the 0.9·R_p0.2 basis is only for austenitic high-alloy steel.",
            hint="Set yield_basis to two_thirds.",
        )
    if nine_tenths and hot is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the 0.9·R_p0.2 basis needs the proof strength at design temperature.",
            hint="Give yield_at_temperature or set yield_basis to two_thirds.",
        )
    if hot is not None:
        if nine_tenths:
            criteria["hot_yield_criterion"] = 0.9 * hot
            ctx.warn(
                "higher_deformation_values",
                "The 0.9·R_p0.2 basis allows slight permanent deformation; it is not for flanges and other parts "
                "where that causes leakage.",
            )
        else:
            criteria["hot_yield_criterion"] = hot / 1.5
    rupture, creep = v["rupture_strength"], v["creep_limit"]
    if material in NO_CREEP and (rupture is not None or creep is not None):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: Table 1 has no creep criteria for aluminium and copper.",
            hint="Leave rupture_strength and creep_limit out.",
        )
    if rupture is not None:
        criteria["rupture_criterion"] = rupture / 1.5
    if creep is not None:
        criteria["creep_criterion"] = creep
    governing = min(criteria, key=criteria.get)
    allowable = criteria[governing]
    ctx.warn("governing_criterion", f"Governing criterion: {governing.replace('_', ' ')} ({allowable:.1f} MPa).")
    return {"allowable_stress": allowable, "ratio_to_tensile": allowable / tensile, **criteria}


def _stress(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Allowable stress from GB/T 150.1 safety factors",
        version="1.0.1",
        summary=(
            "Allowable stress to GB/T 150.1 Table 1 from the material strengths: tensile over 2.7 (3.0 for "
            "aluminium and copper), yield over 1.5 at room and design temperature, rupture strength over 1.5 "
            "and the creep limit, with the governing criterion named."
        ),
        keywords=(
            "GB 150 allowable stress",
            "safety factor",
            "tensile over 2.7",
            "yield over 1.5",
            "GB/T 150.1 Table 1",
            "国标许用应力",
            "安全系数",
            "许用应力确定准则",
        ),
        inputs=(
            Param("material", "Material family of Table 1.", kind="choice", choices=MATERIALS),
            _stress("tensile_strength", "Lower limit of the standard tensile strength at room temperature.", "R_m"),
            _stress("yield_strength", "Yield or 0.2 % proof strength at room temperature.", "R_eL"),
            _stress(
                "yield_at_temperature",
                "Yield or 0.2 % proof strength at design temperature (optional).",
                "R_eL^t",
                required=False,
            ),
            Param(
                "yield_basis",
                "Fraction of the proof strength at temperature: two thirds, or 0.9 (austenitic high-alloy steel).",
                kind="choice",
                choices=("two_thirds", "nine_tenths"),
                default="two_thirds",
                default_reason="the 1.5 safety factor suits every part, including flanges",
            ),
            _stress(
                "rupture_strength", "Rupture strength for 100 000 h at design temperature (optional).", "R_D^t", False
            ),
            _stress(
                "creep_limit", "Stress for 1 % creep in 100 000 h at design temperature (optional).", "R_n^t", False
            ),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress, the lowest criterion.", "MPa", "[σ]^t"),
            Output("ratio_to_tensile", "Allowable stress over the tensile strength.", "1", "[σ]^t/R_m"),
            Output("tensile_criterion", "R_m/2.7 or R_m/3.0.", "MPa", "S_1", intermediate=True),
            Output("yield_criterion", "R_eL/1.5.", "MPa", "S_2", intermediate=True),
            Output("hot_yield_criterion", "Yield at temperature over 1.5, or 0.9 times it.", "MPa", "S_4"),
            Output("rupture_criterion", "R_D^t/1.5.", "MPa", "S_6", intermediate=True),
            Output("creep_criterion", "R_n^t/1.0.", "MPa", "S_5", intermediate=True),
        ),
        formulas=("[σ]^t = min(R_m/2.7, R_eL/1.5, R_eL^t/1.5 or 0.9·R_p0.2^t, R_D^t/1.5, R_n^t/1.0)",),
        assumptions=("The strengths are the guaranteed minimum values of the material standard.",),
        limitations=(
            "Bolting uses other safety factors (Table 2) and is not covered.",
            "The tabulated allowable stresses of GB/T 150.2 are rounded and govern in design.",
        ),
        sources=(TABLE_1,),
        related=("mechanical/V-1102", "mechanical/V-1305", "mechanical/V-1004"),
        formula=_formula,
    )
)
