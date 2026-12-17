"""mechanical/V-1103 — allowable stress on the ASME VIII-2 basis (tensile over 2.4)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1103"

APPENDIX_10 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section II, Part D, Mandatory Appendix 10: basis for establishing "
    "maximum allowable stress values for Tables 5A and 5B (Section VIII, Division 2)",
    license_status="method_cited",
    note="For wrought or cast materials other than bolting the allowable stress is the lowest of: S_T/2.4; "
    "S_y/1.5; R_y·S_y/1.5 at temperature, or for austenitic stainless steels and nickel alloys 0.9·S_y·R_y "
    "but not above S_y/1.5; and in the creep range 100 % of the average stress for a creep rate of 0.01 % per "
    "1000 h, F_avg times the average stress for rupture in 100 000 h (F_avg = 0.67 up to 815 °C) and 80 % of "
    "the minimum stress for rupture in 100 000 h. The appendix was not read; the criteria are restated from "
    "memory. Division 1 uses 3.5 on tensile strength (V-1102).",
)

CLASSES = ("general", "austenitic_or_nickel")


def _formula(v, ctx):
    tensile, yield_ = v["tensile_strength"], v["yield_strength"]
    if yield_ > tensile:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the yield strength cannot be above the tensile strength.",
            hint="Check the two room-temperature values.",
        )
    nine_tenths = v["yield_basis"] == "nine_tenths"
    if nine_tenths and v["material_class"] != "austenitic_or_nickel":
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the 0.9·S_y·R_y basis is only for austenitic stainless steels and nickel alloys.",
            hint="Set yield_basis to two_thirds.",
        )
    hot = v["yield_at_temperature"]
    if nine_tenths and hot is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the 0.9·S_y·R_y basis needs the yield strength at temperature.",
            hint="Give yield_at_temperature or set yield_basis to two_thirds.",
        )
    criteria = {"tensile_criterion": tensile / 2.4, "yield_criterion": yield_ / 1.5}
    if hot is not None:
        criteria["hot_yield_criterion"] = 0.9 * hot if nine_tenths else hot / 1.5
        if nine_tenths:
            ctx.warn(
                "higher_deformation_values",
                "The 0.9·S_y·R_y basis can give permanent strain of about 0.1 %; it is not for flanges and other "
                "parts where small distortion causes leakage.",
            )
    if v["creep_rate_stress"] is not None:
        criteria["creep_rate_criterion"] = v["creep_rate_stress"]
    if v["average_rupture_stress"] is not None:
        criteria["average_rupture_criterion"] = v["rupture_factor"] * v["average_rupture_stress"]
    if v["minimum_rupture_stress"] is not None:
        criteria["minimum_rupture_criterion"] = 0.8 * v["minimum_rupture_stress"]
    governing = min(criteria, key=criteria.get)
    allowable = criteria[governing]
    ctx.warn("governing_criterion", f"Governing criterion: {governing.replace('_', ' ')} ({allowable:.1f} MPa).")
    division_1 = min(tensile / 3.5, 2.0 * yield_ / 3.0)
    return {
        "allowable_stress": allowable,
        "ratio_to_tensile": allowable / tensile,
        "division_1_room_value": division_1,
        **criteria,
    }


def _stress(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Allowable stress on the ASME VIII-2 basis (tensile over 2.4)",
        version="1.0.0",
        summary=(
            "Allowable stress for ASME VIII-2 construction from the criteria of Section II-D Appendix 10: "
            "tensile strength over 2.4, yield over 1.5 at room and design temperature, and the creep and rupture "
            "criteria, with the governing one named."
        ),
        keywords=(
            "Division 2 allowable stress",
            "tensile over 2.4",
            "ASME VIII-2",
            "Table 5A",
            "yield over 1.5",
            "VIII-2 许用应力",
            "抗拉 2.4",
            "许用应力准则",
        ),
        inputs=(
            _stress("tensile_strength", "Specified minimum tensile strength at room temperature.", "S_T"),
            _stress("yield_strength", "Specified minimum yield strength at room temperature.", "S_y"),
            _stress("yield_at_temperature", "Yield strength at temperature, S_y·R_y (optional).", "S_y R_y", False),
            Param(
                "material_class",
                "General material, or austenitic stainless steel or nickel alloy.",
                kind="choice",
                choices=CLASSES,
            ),
            Param(
                "yield_basis",
                "Fraction of the yield strength at temperature: two thirds, or 0.9 (austenitic steels and nickel alloys).",
                kind="choice",
                choices=("two_thirds", "nine_tenths"),
                default="two_thirds",
                default_reason="the two-thirds basis suits every part, including flanges",
            ),
            _stress(
                "creep_rate_stress", "Average stress for a creep rate of 0.01 % per 1000 h (optional).", "S_c", False
            ),
            _stress(
                "average_rupture_stress", "Average stress to cause rupture in 100 000 h (optional).", "S_Ravg", False
            ),
            _stress(
                "minimum_rupture_stress", "Minimum stress to cause rupture in 100 000 h (optional).", "S_Rmin", False
            ),
            Param(
                "rupture_factor",
                "Factor on the average rupture stress.",
                unit="1",
                symbol="F_avg",
                default=0.67,
                default_reason="F_avg = 0.67 at 815 °C and below",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress, the lowest criterion.", "MPa", "S"),
            Output("ratio_to_tensile", "Allowable stress over the tensile strength.", "1", "S/S_T"),
            Output("division_1_room_value", "Division 1 room-temperature value, for comparison.", "MPa", "S_D1"),
            Output("tensile_criterion", "S_T/2.4.", "MPa", "S_1", intermediate=True),
            Output("yield_criterion", "S_y/1.5.", "MPa", "S_2", intermediate=True),
            Output("hot_yield_criterion", "Yield at temperature over 1.5, or 0.9 times it.", "MPa", "S_4"),
            Output("creep_rate_criterion", "Creep-rate stress.", "MPa", "S_5", intermediate=True),
            Output("average_rupture_criterion", "F_avg times average rupture stress.", "MPa", "S_6", intermediate=True),
            Output("minimum_rupture_criterion", "0.8 times minimum rupture stress.", "MPa", "S_7", intermediate=True),
        ),
        formulas=("S = min(S_T/2.4, S_y/1.5, S_y·R_y/1.5 or 0.9·S_y·R_y, S_c, F_avg·S_Ravg, 0.8·S_Rmin)",),
        assumptions=("The strength at temperature comes from the material's trend curve.",),
        limitations=(
            "Bolting and the Class 1 basis of recent editions (tensile over 3.0) follow other tables.",
            "Published table values are rounded and govern in design.",
        ),
        sources=(APPENDIX_10,),
        related=("mechanical/V-1102", "mechanical/V-1111", "mechanical/V-7101"),
        formula=_formula,
    )
)
