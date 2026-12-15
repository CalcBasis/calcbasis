"""mechanical/P-227 — ASME B31.3 hydrostatic (and pneumatic) leak test pressure."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-227"
RATIO_CAP = 6.5

B313_TEST = Source(
    title="ASME B31.3, Process Piping, para. 345.4.2 (hydrostatic leak test pressure) and 345.5.4 "
    "(pneumatic leak test pressure)",
    license_status="method_cited",
    note="Hydrostatic: P_T = 1.5·P·S_T/S, with S_T/S not taken above 6.5, and the test pressure reduced where "
    "it would produce a stress above the yield strength at test temperature. Pneumatic: 1.1 times the design "
    "pressure in the edition this was restated from; later editions also apply the stress ratio to the "
    "pneumatic test. Restated from general knowledge of the code, not read against the current edition.",
)


def _formula(v, ctx):
    p, s, st = v["design_pressure"], v["allowable_stress_design"], v["allowable_stress_test"]
    ratio = st / s
    if ratio < 1.0:
        ctx.warn(
            "ratio_below_one",
            f"S_T/S = {ratio:.3f} is below 1, which is unusual: the allowable stress normally does not rise "
            "with temperature. The ratio was taken as 1.",
        )
        ratio = 1.0
    if ratio > RATIO_CAP:
        ctx.warn("ratio_capped", f"S_T/S = {ratio:.2f} exceeds {RATIO_CAP}; it was limited to {RATIO_CAP}.")
        ratio = RATIO_CAP
    hydro = 1.5 * p * ratio
    out = {
        "hydrostatic_test_pressure": hydro,
        "pneumatic_test_pressure": 1.1 * p,
        "stress_ratio": ratio,
        "unreduced_test_pressure": hydro,
    }
    od, t, sy = v["outside_diameter"], v["wall_thickness"], v["yield_strength_test"]
    given = [x is not None for x in (od, t, sy)]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: outside_diameter, wall_thickness and yield_strength_test must be given together for "
            "the yield check.",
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
        hoop = hydro * od / (2.0 * t)
        out["hoop_stress_at_test"] = hoop
        if hoop > sy:
            reduced = 2.0 * sy * t / od
            out["hydrostatic_test_pressure"] = reduced
            ctx.warn(
                "reduced_to_yield",
                f"At {hydro:.2f} MPa the hoop stress ({hoop:.0f} MPa) would exceed the yield strength at test "
                f"temperature ({sy:.0f} MPa). The test pressure is reduced to {reduced:.2f} MPa, at which the hoop "
                "stress equals the yield strength.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 hydrostatic test pressure",
        version="1.0.0",
        summary=(
            "Hydrostatic leak test pressure of process piping by ASME B31.3 para. 345.4.2: 1.5 times the design "
            "pressure, multiplied by the ratio of the allowable stress at test temperature to that at design "
            "temperature (not above 6.5). With the pipe dimensions and the yield strength at test temperature, "
            "the hoop stress during the test is checked and the pressure reduced if it would exceed yield. The "
            "pneumatic test pressure of 1.1 times design is returned as well."
        ),
        keywords=(
            "hydrotest pressure",
            "hydrostatic test",
            "leak test pressure",
            "B31.3 345.4.2",
            "pneumatic test pressure",
            "test pressure temperature correction",
            "水压试验压力",
            "试压压力",
            "气压试验",
            "压力试验",
        ),
        inputs=(
            Param(
                "design_pressure",
                "Internal design gauge pressure.",
                unit="MPa",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress_design",
                "Allowable stress S at the design temperature.",
                unit="MPa",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress_test",
                "Allowable stress S_T at the test temperature. No default: give the same value as S when "
                "the design temperature is near ambient.",
                unit="MPa",
                symbol="S_T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outside_diameter",
                "Outside diameter, for the optional yield check.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Wall thickness for the yield check (nominal less mill tolerance is the usual choice).",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength_test",
                "Specified minimum yield strength at the test temperature, for the yield check.",
                unit="MPa",
                symbol="S_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "hydrostatic_test_pressure",
                "Hydrostatic test gauge pressure (reduced to yield if needed).",
                "MPa",
                "P_T",
            ),
            Output("pneumatic_test_pressure", "Pneumatic test gauge pressure, 1.1·P.", "MPa", "P_Tp"),
            Output("stress_ratio", "S_T/S used (between 1 and 6.5).", "1", "R_r"),
            Output(
                "hoop_stress_at_test",
                "Hoop stress P_T·D/(2·t) at the unreduced test pressure.",
                "MPa",
                intermediate=True,
            ),
            Output("unreduced_test_pressure", "1.5·P·S_T/S before any reduction.", "MPa", intermediate=True),
        ),
        formulas=(
            "R_r = S_T/S, limited to 1 ≤ R_r ≤ 6.5",
            "P_T = 1.5·P·R_r",
            "if P_T·D/(2·t) > S_y: P_T = 2·S_y·t/D",
            "P_Tp = 1.1·P",
        ),
        assumptions=(
            "Internal-pressure piping tested as a system; the stress ratio is for the pipe material.",
            "Hoop stress by the thin-wall formula with the outside diameter.",
        ),
        limitations=(
            "Does not add the static head of the test liquid, which raises the pressure at low points.",
            "Where the system contains more than one material or component rating, the lowest ratio and the "
            "component test limits govern; flanges, valves, vessels and expansion joints are not checked.",
            "Pneumatic testing carries stored-energy hazards the code treats separately; later editions also "
            "apply the stress ratio to the pneumatic test pressure.",
            "Restated from general knowledge of the code; confirm against the governing edition.",
        ),
        sources=(B313_TEST,),
        related=("mechanical/P-201", "mechanical/P-202", "mechanical/P-208"),
        formula=_formula,
    )
)
