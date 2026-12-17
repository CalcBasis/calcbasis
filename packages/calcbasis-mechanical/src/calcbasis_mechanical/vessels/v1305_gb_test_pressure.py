"""mechanical/V-1305 — pressure test of a vessel to GB/T 150.1: test pressure and stress check."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1305"

MEDIA = ("liquid", "gas", "gas_liquid")
FACTORS = {"liquid": (1.25, 0.9), "gas": (1.1, 0.8), "gas_liquid": (1.1, 0.8)}

GB150 = Source(
    title="GB/T 150.1-2024 Pressure vessels, Part 1: General requirements, clause 5.6 (pressure test; clause 4.6 "
    "of GB 150.1-2011)",
    license_status="method_cited",
    note="Clause 4.6.2.2: for a vessel under internal pressure the minimum test pressure is "
    "p_T = 1.25·p·[σ]/[σ]t for a hydraulic test (equation 5) and p_T = 1.1·p·[σ]/[σ]t for a pneumatic or a "
    "combined gas-liquid test (equation 6). The notes to the clause: where the nameplate gives a maximum "
    "allowable working pressure it replaces the design pressure p; where the main pressure parts are of "
    "different materials the smallest ratio [σ]/[σ]t is used; [σ]t is not taken lower than the allowable "
    "stress governed by tensile and yield strength. Clause 4.6.3: the stress in the parts is checked at the "
    "test pressure, and the general membrane stress is limited to 0.9·φ·R_eL in a hydraulic test and to "
    "0.8·φ·R_eL in a pneumatic or combined test. These rules were read on 2026-12-17 in the public copy of "
    "the 2011 edition linked here. The clause gives no formula for the stress; the cylinder formula "
    "σ_T = p_T·(D_i + δ_e)/(2·δ_e) used here is the mean-diameter formula of the same standard, restated "
    "from general knowledge. On 2026-12-17 the same rules were checked against clause 5.6 of "
    "GB/T 150.1-2024: the test pressures are formulas (15) and (16) there with the same factors and notes, and "
    "clause 5.6.3 asks for the stress check, with the same 0.9 and 0.8 limits, where a test pressure above the "
    "minimum is used. Clause numbers in this note are those of the 2011 edition.",
    url="https://law.resource.org/pub/cn/ibr/gb.150.1.c.2011.pdf",
)

_STRESS_INPUTS = ("inside_diameter", "effective_thickness", "yield_strength", "joint_coefficient")


def _formula(v, ctx):
    ratio = v["allowable_stress_test"] / v["allowable_stress_design"]
    if ratio < 1.0 - 1e-12:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the allowable stress at the test temperature is lower than at the design temperature.",
            hint="The test is made near ambient temperature, where the allowable stress is the higher of the "
            "two; check that the two values are not exchanged.",
        )
    factor, limit_factor = FACTORS[v["test_medium"]]
    p_test = factor * v["design_pressure"] * ratio
    out = {"test_pressure": p_test, "stress_ratio": ratio, "pressure_factor": factor}
    given = [name for name in _STRESS_INPUTS if v[name] is not None]
    if not given:
        ctx.warn(
            "stress_not_checked",
            "The stress at the test pressure was not checked: give inside_diameter, effective_thickness, "
            "yield_strength and joint_coefficient of the cylindrical shell to have it checked.",
        )
        return out
    if len(given) != len(_STRESS_INPUTS):
        missing = ", ".join(name for name in _STRESS_INPUTS if v[name] is None)
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the stress check needs all four of its inputs; missing: {missing}.",
            hint="Give inside_diameter, effective_thickness, yield_strength and joint_coefficient together, "
            "or none of them to get the test pressure only.",
        )
    p_check = p_test + (v["liquid_head_pressure"] or 0.0)
    stress = p_check * (v["inside_diameter"] + v["effective_thickness"]) / (2.0 * v["effective_thickness"])
    limit = limit_factor * v["joint_coefficient"] * v["yield_strength"]
    out.update(test_stress=stress, stress_limit=limit, stress_utilisation=stress / limit)
    if stress > limit:
        ctx.warn(
            "test_stress_exceeds_limit",
            f"The membrane stress at the test pressure, {stress:.4g} MPa, exceeds the limit of "
            f"{limit_factor:g}·φ·R_eL = {limit:.4g} MPa. The vessel must not be tested at this pressure with "
            "this thickness.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure test of a vessel (GB/T 150.1): test pressure and stress check",
        version="1.0.1",
        summary=(
            "Minimum pressure test pressure of a vessel under internal pressure by GB/T 150.1 clause 5.6: "
            "1.25·p·[σ]/[σ]t for a hydraulic test, 1.1·p·[σ]/[σ]t for a pneumatic or combined gas-liquid test, "
            "and the check of the membrane stress in the cylindrical shell at the test pressure against "
            "0.9·φ·R_eL or 0.8·φ·R_eL."
        ),
        keywords=(
            "GB 150 hydrostatic test pressure",
            "GB/T 150.1 pressure test",
            "hydraulic test pressure",
            "pneumatic test pressure",
            "test stress check",
            "0.9 yield",
            "耐压试验压力",
            "液压试验压力",
            "水压试验压力",
            "气压试验压力",
            "气液组合试验",
            "试验应力校核",
            "国标",
        ),
        inputs=(
            Param(
                "design_pressure",
                "Design pressure of the vessel; the maximum allowable working pressure where the nameplate gives one.",
                unit="MPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "test_medium",
                "Test medium: liquid (hydraulic test), gas (pneumatic test) or gas_liquid (combined test).",
                kind="choice",
                choices=MEDIA,
            ),
            Param(
                "allowable_stress_test",
                "Allowable stress [σ] at the test temperature of the material that gives the lowest ratio.",
                unit="MPa",
                symbol="[σ]",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress_design",
                "Allowable stress [σ]t at the design temperature of the same material.",
                unit="MPa",
                symbol="[σ]^t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inside_diameter",
                "Inside diameter of the cylindrical shell (for the stress check; optional).",
                unit="mm",
                symbol="D_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_thickness",
                "Effective thickness of the shell: nominal thickness less corrosion allowance and the negative "
                "plate tolerance (for the stress check; optional).",
                unit="mm",
                symbol="δ_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength R_eL (or 0.2 % proof strength) of the shell material at the test temperature "
                "(for the stress check; optional).",
                unit="MPa",
                symbol="R_eL",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint_coefficient",
                "Welded joint coefficient φ of the shell (for the stress check; optional).",
                unit="1",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "liquid_head_pressure",
                "Pressure of the liquid column above the point checked during the test, added to the test "
                "pressure in the stress check (optional; see mechanical/V-1002).",
                unit="MPa",
                symbol="p_h",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("test_pressure", "Minimum test pressure at the top of the vessel.", "MPa", "p_T"),
            Output("stress_ratio", "Ratio of the allowable stresses at test and design temperature.", "1", "[σ]/[σ]^t"),
            Output("test_stress", "Membrane stress in the cylindrical shell at the test pressure.", "MPa", "σ_T"),
            Output(
                "stress_limit", "Limit of the test stress: 0.9·φ·R_eL (liquid) or 0.8·φ·R_eL (gas).", "MPa", "σ_lim"
            ),
            Output("stress_utilisation", "Test stress divided by its limit.", "1", "σ_T/σ_lim"),
            Output("pressure_factor", "Factor on the design pressure: 1.25 or 1.1.", "1", "η", intermediate=True),
        ),
        formulas=(
            "p_T = η·p·[σ]/[σ]^t, η = 1.25 (liquid) or 1.1 (gas, gas and liquid)",
            "σ_T = (p_T + p_h)·(D_i + δ_e)/(2·δ_e)",
            "σ_T ≤ 0.9·φ·R_eL (liquid) or 0.8·φ·R_eL (gas, gas and liquid)",
        ),
        assumptions=(
            "The vessel is under internal pressure. For a vessel under external pressure the standard gives "
            "1.25·p and 1.1·p without the stress ratio: enter equal allowable stresses.",
            "The stress ratio given is the smallest of the main pressure parts (shell, heads, nozzles, flanges "
            "and their bolting).",
            "The stress check is for a cylindrical shell; other parts are checked with their own formulas.",
        ),
        limitations=(
            "The minimum pressure applies at the top of the vessel; for a vertical vessel tested lying down "
            "the liquid head of the upright position is added by the standard and is not added here.",
            "Test temperature, holding time, leak test and the conditions under which a pneumatic test is "
            "allowed are not covered.",
            "Clause numbers quoted are those of the 2011 edition; the 2024 edition has the same rules in clause 5.6.",
        ),
        sources=(GB150,),
        related=("mechanical/V-1301", "mechanical/V-1302", "mechanical/V-1002", "mechanical/V-1003"),
        formula=_formula,
    )
)
