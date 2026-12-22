"""mechanical/V-1102 — allowable stress from the ASME II-D Appendix 1 criteria (Division 1 tables)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1102"

APPENDIX_1 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section II, Part D, Mandatory Appendix 1: basis for establishing "
    "stress values in Tables 1A and 1B",
    license_status="method_cited",
    note="For wrought or cast ferrous and non-ferrous materials other than bolting, the allowable stress is the "
    "lowest of: S_T/3.5; (1.1/3.5)·S_T·R_T; (2/3)·S_y; (2/3)·S_y·R_y, or 0.9·S_y·R_y for austenitic stainless "
    "steels and nickel alloys where slightly more deformation is acceptable (never above (2/3)·S_y); and, in the "
    "creep range, 100 % of the average stress for a creep rate of 0.01 % per 1000 h, F_avg times the average "
    "stress for rupture in 100 000 h (F_avg = 0.67 up to 815 °C) and 80 % of the minimum stress for rupture in "
    "100 000 h. S_T·R_T and S_y·R_y are the tensile and yield strength at temperature from the trend curves. "
    "First restated from memory; checked on 2026-12-22 against the list of Table 1-100 criteria quoted in "
    "ORNL report A review of current operating conditions allowable stresses in ASME Section III Subsection "
    "NH (OSTI 974283), which gives the same seven criteria and F_avg = 0.67 up to 1500 °F (815 °C). The "
    "appendix itself was not read. The published table values also carry "
    "rounding and weld factors for welded pipe and tube (0.85), which are not applied here.",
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
    criteria = {"tensile_criterion": tensile / 3.5, "yield_criterion": 2.0 * yield_ / 3.0}
    hot_tensile, hot_yield = v["tensile_at_temperature"], v["yield_at_temperature"]
    if hot_tensile is not None:
        criteria["hot_tensile_criterion"] = 1.1 * hot_tensile / 3.5
    if hot_yield is not None:
        if v["material_class"] == "austenitic_or_nickel" and v["yield_basis"] == "nine_tenths":
            criteria["hot_yield_criterion"] = 0.9 * hot_yield
            ctx.warn(
                "higher_deformation_values",
                "The 0.9·S_y·R_y basis gives stresses that can cause permanent strain of about 0.1 %; they are "
                "not for flanges and other parts where small distortion causes leakage.",
            )
        else:
            criteria["hot_yield_criterion"] = 2.0 * hot_yield / 3.0
    elif v["yield_basis"] == "nine_tenths":
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the 0.9·S_y·R_y basis needs the yield strength at temperature.",
            hint="Give yield_at_temperature or set yield_basis to two_thirds.",
        )
    if v["yield_basis"] == "nine_tenths" and v["material_class"] != "austenitic_or_nickel":
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the 0.9·S_y·R_y basis is only for austenitic stainless steels and nickel alloys.",
            hint="Set yield_basis to two_thirds.",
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
    if governing in ("creep_rate_criterion", "average_rupture_criterion", "minimum_rupture_criterion"):
        ctx.warn("creep_governs", "A time-dependent criterion governs: the temperature is in the creep range.")
    return {"allowable_stress": allowable, "ratio_to_tensile": allowable / tensile, **criteria}


def _stress(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Allowable stress from strength criteria (ASME II-D Appendix 1)",
        version="1.0.0",
        summary=(
            "Allowable stress for ASME VIII-1 construction from the criteria of Section II-D Appendix 1: tensile "
            "strength over 3.5, two thirds of yield (or 0.9 for austenitic steels at temperature) and the creep "
            "and rupture criteria, with the governing one named."
        ),
        keywords=(
            "allowable stress",
            "ASME II-D",
            "Appendix 1",
            "tensile over 3.5",
            "two thirds yield",
            "creep rupture criteria",
            "许用应力准则",
            "许用应力",
            "安全系数",
        ),
        inputs=(
            _stress("tensile_strength", "Specified minimum tensile strength at room temperature.", "S_T"),
            _stress("yield_strength", "Specified minimum yield strength at room temperature.", "S_y"),
            _stress(
                "tensile_at_temperature",
                "Tensile strength at temperature, S_T·R_T (optional; leave out at room temperature).",
                "S_T R_T",
                required=False,
            ),
            _stress(
                "yield_at_temperature",
                "Yield strength at temperature, S_y·R_y (optional; leave out at room temperature).",
                "S_y R_y",
                required=False,
            ),
            Param(
                "material_class",
                "General ferrous or non-ferrous material, or austenitic stainless steel or nickel alloy.",
                kind="choice",
                choices=CLASSES,
            ),
            Param(
                "yield_basis",
                "Fraction of the yield strength at temperature: two thirds, or 0.9 (austenitic steels and nickel alloys only).",
                kind="choice",
                choices=("two_thirds", "nine_tenths"),
                default="two_thirds",
                default_reason="the two-thirds basis suits every part, including flanges",
            ),
            _stress(
                "creep_rate_stress",
                "Average stress for a creep rate of 0.01 % per 1000 h (optional).",
                "S_c",
                required=False,
            ),
            _stress(
                "average_rupture_stress",
                "Average stress to cause rupture in 100 000 h (optional).",
                "S_Ravg",
                required=False,
            ),
            _stress(
                "minimum_rupture_stress",
                "Minimum stress to cause rupture in 100 000 h (optional).",
                "S_Rmin",
                required=False,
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
            Output("ratio_to_tensile", "Allowable stress over the room-temperature tensile strength.", "1", "S/S_T"),
            Output("tensile_criterion", "S_T/3.5.", "MPa", "S_1", intermediate=True),
            Output("yield_criterion", "Two thirds of S_y.", "MPa", "S_2", intermediate=True),
            Output("hot_tensile_criterion", "1.1/3.5 of the tensile strength at temperature.", "MPa", "S_3"),
            Output("hot_yield_criterion", "Two thirds (or 0.9) of the yield strength at temperature.", "MPa", "S_4"),
            Output("creep_rate_criterion", "Creep-rate stress.", "MPa", "S_5", intermediate=True),
            Output("average_rupture_criterion", "F_avg times average rupture stress.", "MPa", "S_6", intermediate=True),
            Output("minimum_rupture_criterion", "0.8 times minimum rupture stress.", "MPa", "S_7", intermediate=True),
        ),
        formulas=(
            "S = min(S_T/3.5, 1.1·S_T·R_T/3.5, 2·S_y/3, 2·S_y·R_y/3 or 0.9·S_y·R_y, S_c, F_avg·S_Ravg, 0.8·S_Rmin)",
        ),
        assumptions=(
            "The strengths at temperature come from the material's trend curves or from tests reduced the same way.",
        ),
        limitations=(
            "Bolting, cast iron and the Division 2 basis (tensile over 2.4) follow other tables and are not covered.",
            "Published table values are rounded and, for welded pipe and tube, include a 0.85 factor; use the "
            "tables for design and this calculation to see which criterion governs.",
        ),
        sources=(APPENDIX_1,),
        related=("mechanical/P-107", "mechanical/V-2002", "mechanical/V-7018"),
        formula=_formula,
    )
)
