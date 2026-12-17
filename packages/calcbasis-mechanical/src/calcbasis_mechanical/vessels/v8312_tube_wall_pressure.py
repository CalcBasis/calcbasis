"""mechanical/V-8312 — heat exchanger tube wall for internal and external pressure (ASME VIII-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8312"

INTERNAL = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UG-27 and Appendix 1-1: cylinders "
    "under internal pressure, outside-radius form (applied to tubes through UG-31)",
    license_status="method_cited",
    note="t = P·R_o/(S·E + 0.4·P), valid to P = 0.385·S·E. The same formula as V-2002, which was checked "
    "against the University of Washington ME356 summary of the code rules. The code text was not read.",
)
EXTERNAL = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UG-28(c): cylindrical shells and "
    "tubes under external pressure",
    license_status="method_cited",
    note="D_o/t ≥ 10: P_a = 4·B/(3·D_o/t). D_o/t < 10: P_a1 = (2.167/(D_o/t) − 0.0833)·B and "
    "P_a2 = (2·S'/(D_o/t))·(1 − 1/(D_o/t)), with S' the lesser of twice the allowable stress and 0.9 times "
    "the yield strength at temperature; the smaller of the two governs. The code text was not read. The "
    "formulas were read in a step-by-step transcription of UG-28(c) posted on the CR4 engineering forum "
    "(thread 24530), and the first one also in a published sample calculation by Pressure Vessel "
    "Engineering and in API 510 course slides whose worked numbers (B = 13 000 psi, D_o/t = 32, "
    "P_a = 541.7 psi) are reproduced in the verification cases. Factor B comes from the external pressure "
    "chart of the tube material at its factor A and temperature; the charts are not included, so B is an "
    "input.",
)


def external_allowable(ratio: float, factor_b: float, stress_2s: float | None) -> tuple[float, float | None]:
    """(P_a, P_a2 or None) in the units of B; ratio is D_o/t."""
    if ratio >= 10.0:
        return 4.0 * factor_b / (3.0 * ratio), None
    pa1 = (2.167 / ratio - 0.0833) * factor_b
    pa2 = 2.0 * stress_2s / ratio * (1.0 - 1.0 / ratio)
    return min(pa1, pa2), pa2


def _formula(v, ctx):
    do, c = v["tube_outside_diameter"], v["corrosion_allowance"]
    t = v["wall_thickness"] * (1.0 - v["undertolerance"]) - c
    if t <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tolerance and corrosion allowance use up the whole wall.",
            hint="Check the wall thickness, the under-tolerance (a fraction) and the corrosion allowance.",
        )
    if t >= do / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall is as thick as the tube radius.",
            hint="Check the outside diameter and the wall thickness.",
        )
    ratio = do / t
    out = {"available_thickness": t, "diameter_thickness_ratio": ratio}
    p, pe = v["internal_pressure"], v["external_pressure"]
    if p is None and pe is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give internal_pressure, external_pressure or both.",
            hint="Tubes usually see the tube-side pressure inside and the shell-side pressure outside.",
        )
    s = v["allowable_stress"]
    if p is not None:
        se = s * v["joint_efficiency"]
        if p > 0.385 * se:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the internal pressure is above 0.385·S·E, outside "
                "the range of the formula. No result is returned.",
                hint="Use mechanical/V-2004 (thick cylinders), and check the units of P and S.",
            )
        required = p * do / 2.0 / (se + 0.4 * p)
        out["required_thickness_internal"] = required
        out["allowable_internal_pressure"] = se * t / (do / 2.0 - 0.4 * t)
        out["internal_ratio"] = t / required
        if t < required * (1.0 - 1.0e-9):
            ctx.warn(
                "wall_below_internal_requirement",
                f"The wall left after tolerance and corrosion, {t:.3f} mm, is below the {required:.3f} mm "
                "needed for the internal pressure.",
            )
    if pe is not None:
        factor_b = v["factor_b"]
        if factor_b is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: external pressure needs factor_b from the external pressure chart of the tube material.",
                hint="Read B at the tube's factor A and design temperature from the material chart of ASME "
                "Section II, Part D.",
            )
        stress_2s = None
        if ratio < 10.0:
            if v["yield_strength"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: with D_o/t below 10 the yield strength at temperature is needed.",
                    hint="Most exchanger tubes have D_o/t below 10 once tolerance and corrosion are taken off.",
                )
            stress_2s = min(2.0 * s, 0.9 * v["yield_strength"])
        pa, pa2 = external_allowable(ratio, factor_b, stress_2s)
        out["allowable_external_pressure"] = pa
        out["external_ratio"] = pa / pe
        if pa2 is not None:
            out["stress_limited_pressure"] = pa2
        if pa < pe * (1.0 - 1.0e-9):
            ctx.warn(
                "external_pressure_exceeds_allowable",
                f"The allowable external pressure, {pa:.3f} MPa, is below the design external pressure.",
            )
    return out


def _opt(name: str, text: str, symbol: str, unit: str = "MPa") -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Heat exchanger tube wall for internal and external pressure (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Checks a heat exchanger tube against tube-side pressure inside (UG-27, outside-radius formula) and "
            "shell-side pressure outside (UG-28(c), including the thick-tube branch for Do/t below 10), after "
            "mill tolerance and corrosion allowance."
        ),
        keywords=(
            "tube wall thickness",
            "tube external pressure",
            "UG-28 tubes",
            "UG-31",
            "exchanger tube pressure rating",
            "换热管壁厚",
            "换热管外压",
            "换热管内压",
            "管子壁厚校核",
        ),
        inputs=(
            Param(
                "tube_outside_diameter",
                "Tube outside diameter.",
                unit="mm",
                symbol="D_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness", "Nominal tube wall.", unit="mm", symbol="t_n", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "undertolerance",
                "Wall under-tolerance as a fraction: 0 for minimum-wall tubes, about 0.1 for average-wall tubes "
                "(see the tube specification). No default.",
                unit="1",
                symbol="u",
                hard_min=0.0,
                hard_max=0.3,
            ),
            Param(
                "corrosion_allowance",
                "Total corrosion allowance on the tube wall. Give 0 if there is none.",
                unit="mm",
                symbol="c",
                hard_min=0.0,
            ),
            Param(
                "allowable_stress",
                "Allowable stress of the tube material at the design temperature.",
                unit="MPa",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint_efficiency",
                "Joint efficiency for internal pressure: 1 for seamless tubes; for welded tubes as the stress "
                "table directs (often 1 because the tabulated stress already carries 0.85). No default.",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            _opt("internal_pressure", "Design pressure inside the tube (optional).", "P"),
            _opt("external_pressure", "Design pressure outside the tube (optional).", "P_e"),
            _opt("factor_b", "Factor B from the external pressure chart of the tube material (external only).", "B"),
            _opt("yield_strength", "Yield strength at the design temperature (needed when D_o/t < 10).", "S_y"),
        ),
        outputs=(
            Output("available_thickness", "Wall after tolerance and corrosion.", "mm", "t"),
            Output("required_thickness_internal", "Wall required for the internal pressure.", "mm", "t_r"),
            Output("allowable_internal_pressure", "Internal pressure the available wall allows.", "MPa", "P_max"),
            Output("allowable_external_pressure", "Allowable external pressure.", "MPa", "P_a"),
            Output("internal_ratio", "Available wall over the wall required inside.", "1", "t/t_r"),
            Output("external_ratio", "Allowable over design external pressure.", "1", "P_a/P_e"),
            Output("diameter_thickness_ratio", "D_o/t.", "1", "D_o/t", intermediate=True),
            Output(
                "stress_limited_pressure", "Stress-limited value P_a2 (D_o/t < 10).", "MPa", "P_a2", intermediate=True
            ),
        ),
        formulas=(
            "t = t_n·(1 − u) − c",
            "t_r = P·(D_o/2)/(S·E + 0.4·P), P_max = S·E·t/(D_o/2 − 0.4·t)",
            "D_o/t ≥ 10: P_a = 4·B/(3·(D_o/t))",
            "D_o/t < 10: P_a = min[(2.167/(D_o/t) − 0.0833)·B, (2·S'/(D_o/t))·(1 − 1/(D_o/t))], S' = min(2·S, 0.9·S_y)",
        ),
        assumptions=("Plain straight tube; factor B was read for the tube's own factor A at the design temperature.",),
        limitations=(
            "The external pressure charts and factor A are not included.",
            "U-bends need extra wall before bending (V-8313); tube-to-tubesheet joints and tube buckling under "
            "axial load are separate checks.",
        ),
        sources=(INTERNAL, EXTERNAL),
        related=("mechanical/V-8313", "mechanical/V-8314", "mechanical/V-2002", "mechanical/V-3003"),
        formula=_formula,
    )
)
