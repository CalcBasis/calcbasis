"""mechanical/P-229 — pressure test level by piping code and hoop stress check at test."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-229"
CODES = ("en_13480_5", "asme_b31_1", "asme_b31_4", "gb_t_20801_5", "own_factor")

EN_TEST = Source(
    title="EN 13480-5, Metallic industrial piping, Part 5: Inspection and testing, hydrostatic test pressure",
    license_status="method_cited",
    note="P_test = max(1.25·PS·f_test/f; 1.43·PS). The standard was not read; the rule was checked against a "
    "public comparison report by G. Antaki for the U.S. Department of Energy (PRE-L-02, 2024), which states "
    "it in this form.",
    url="https://www.energy.gov/sites/default/files/2024-08/"
    "Report%20-%20EN%2013480%2C%20ASME%20B31%20Comparison%20-%2021%20A.pdf",
)
OTHER_CODES = Source(
    title="ASME B31.1 para. 137.4 (hydrostatic test), ASME B31.4 para. 437.4.1, GB/T 20801.5 (pressure test)",
    license_status="method_cited",
    note="B31.1: at least 1.5 times the design pressure, with the stress at test kept to 90 % of yield. B31.4: "
    "at least 1.25 times the internal design pressure for systems operated above 20 % of SMYS. GB/T 20801.5: "
    "1.5·P·[σ]_T/[σ]_t, as in ASME B31.3. None of these was read: all three are restated from memory and not "
    "checked against any source, so confirm the factor against the edition in force. ASME B31.8 is not "
    "included because its test factors depend on location class and differ between editions; use own_factor "
    "with the factor from the edition that applies. ASME B31.3 is in mechanical/P-227.",
)


def _formula(v, ctx):
    code, p = v["code"], v["design_pressure"]
    s_test, s_design, own = v["allowable_stress_test"], v["allowable_stress_design"], v["test_factor"]
    if (s_test is None) != (s_design is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: allowable_stress_test and allowable_stress_design must be given together.",
            hint="Give both to apply the temperature ratio, or neither.",
        )
    ratio = None if s_test is None else s_test / s_design
    if ratio is not None and ratio < 1.0:
        ctx.warn(
            "ratio_below_one",
            f"The stress ratio {ratio:.3f} is below 1, which is unusual; it was taken as 1.",
        )
        ratio = 1.0
    if code == "own_factor":
        if own is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: code own_factor needs test_factor.",
                hint="Give the ratio of test pressure to design pressure from the code or specification.",
            )
        test = own * p * (ratio or 1.0)
    else:
        if own is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: test_factor applies only with code own_factor.",
                hint="Leave test_factor out, or choose own_factor.",
            )
        if code in ("en_13480_5", "gb_t_20801_5") and ratio is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {code} needs allowable_stress_test and allowable_stress_design for the temperature ratio.",
                hint="For a system that operates at ambient temperature give the same value for both.",
            )
        if code == "en_13480_5":
            test = max(1.25 * p * ratio, 1.43 * p)
        elif code == "gb_t_20801_5":
            test = 1.5 * p * ratio
        elif code == "asme_b31_1":
            test = 1.5 * p
        else:
            test = 1.25 * p
    out = {"test_pressure": test, "test_to_design_ratio": test / p}
    od, t, sy = v["outside_diameter"], v["wall_thickness"], v["yield_strength_test"]
    given = [x is not None for x in (od, t, sy)]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: outside_diameter, wall_thickness and yield_strength_test must be given together for "
            "the stress check.",
            hint="Give all three, or none to skip the check.",
        )
    if all(given):
        if 2.0 * t >= od:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: twice the wall ({2 * t:g} mm) is not smaller than "
                f"the outside diameter ({od:g} mm). No result is returned.",
                hint="Check the wall thickness and its unit.",
            )
        hoop = test * od / (2.0 * t)
        use = hoop / sy
        out["hoop_stress_at_test"] = hoop
        out["yield_utilisation"] = use
        if use > 1.0:
            ctx.warn(
                "above_yield",
                f"The hoop stress at test ({hoop:.0f} MPa) exceeds the yield strength ({sy:.0f} MPa). The test "
                "pressure must be reduced or the wall increased.",
            )
        elif use > 0.9:
            ctx.warn(
                "above_90_percent_yield",
                f"The hoop stress at test is {use:.0%} of the yield strength. Several codes limit the stress "
                "during a pressure test to 90 % or 95 % of yield; check the limit of the code that applies.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure test level by piping code with hoop stress check",
        version="1.0.0",
        summary=(
            "Hydrostatic test pressure for EN 13480-5, ASME B31.1, ASME B31.4, GB/T 20801.5 or a test factor "
            "of your own, with the hoop stress the test produces in the pipe wall compared with the yield "
            "strength."
        ),
        keywords=(
            "hydrostatic test pressure",
            "EN 13480-5 test pressure",
            "B31.1 hydrotest",
            "pipeline test pressure 1.25",
            "hoop stress during hydrotest",
            "试验压力",
            "水压试验 环向应力",
            "各规范试压系数",
        ),
        inputs=(
            Param(
                "code",
                "en_13480_5: max(1.25·P·ratio, 1.43·P). asme_b31_1: 1.5·P. asme_b31_4: 1.25·P. gb_t_20801_5: "
                "1.5·P·ratio. own_factor: test_factor·P·ratio. No default.",
                kind="choice",
                choices=CODES,
            ),
            Param(
                "design_pressure",
                "Design pressure (EN: maximum allowable pressure PS), gauge.",
                unit="MPa",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress_test",
                "Allowable (design) stress of the material at the test temperature.",
                unit="MPa",
                symbol="S_T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress_design",
                "Allowable (design) stress of the material at the design temperature.",
                unit="MPa",
                symbol="S",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "test_factor",
                "own_factor only: ratio of test pressure to design pressure required by the code or "
                "specification (for example the ASME B31.8 factor for the location class).",
                symbol="F_t",
                required=False,
                hard_min=1.0,
                soft_max=2.0,
                range_reason="test factors above 2 are unusual for piping.",
            ),
            Param(
                "outside_diameter",
                "Outside diameter, for the stress check. Optional.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Wall thickness for the stress check; use the minimum wall (nominal less mill tolerance).",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength_test",
                "Specified minimum yield strength at the test temperature, for the stress check.",
                unit="MPa",
                symbol="S_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("test_pressure", "Minimum hydrostatic test pressure.", "MPa", "P_T"),
            Output("test_to_design_ratio", "Test pressure over design pressure.", "1", "P_T/P"),
            Output("hoop_stress_at_test", "Hoop stress P_T·D/(2·t) at the test pressure.", "MPa", "σ_h"),
            Output("yield_utilisation", "Hoop stress at test over yield strength.", "1", "σ_h/S_y"),
        ),
        formulas=(
            "P_T = max(1.25·P·S_T/S; 1.43·P)   (EN 13480-5)",
            "P_T = 1.5·P   (ASME B31.1);   P_T = 1.25·P   (ASME B31.4)",
            "P_T = 1.5·P·S_T/S   (GB/T 20801.5)",
            "P_T = F_t·P·S_T/S   (own factor)",
            "σ_h = P_T·D/(2·t)",
        ),
        assumptions=(
            "Hydrostatic test with water at ambient temperature.",
            "Hoop stress by the Barlow formula on the outside diameter.",
        ),
        limitations=(
            "Only the EN 13480-5 rule was checked against a source; the ASME B31.1, B31.4 and GB factors are "
            "from memory. Confirm against the edition in force.",
            "Does not reduce the test pressure automatically; it reports the stress and warns.",
            "Static head, test duration, pneumatic tests and component rating limits are not covered. ASME "
            "B31.3 is in mechanical/P-227; stored energy of a pneumatic test in mechanical/P-228.",
        ),
        sources=(EN_TEST, OTHER_CODES),
        related=("mechanical/P-227", "mechanical/P-228", "mechanical/P-208", "mechanical/P-231"),
        formula=_formula,
    )
)
