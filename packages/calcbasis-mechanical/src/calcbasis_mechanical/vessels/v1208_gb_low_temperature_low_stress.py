"""mechanical/V-1208 — low-temperature low-stress condition, GB/T 150.3-2024 annex E clause E.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1208"

GB_E4 = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, annex E (vessels below −20 °C), clauses E.1 and E.4",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. Annex E applies to "
    "carbon and low-alloy steel vessels with a design temperature below −20 °C. A pressure part is in the "
    "low-temperature low-stress condition when (a) its thickness is set by primary general membrane tensile "
    "stress (cylinder, sphere, cone) and the largest such stress at that temperature is not above 50 MPa and "
    "not above 0.25 of the allowable stress of the material at room temperature, axial stress from bending "
    "and other loads included; or (b) its thickness is not set by membrane stress (flat cover, tubesheet, "
    "flange) and the largest calculation pressure at the design temperature is not above 0.25 of the maximum "
    "allowable working pressure at that temperature (E.4.1). The material is then chosen at an adjusted "
    "temperature: design temperature plus 50 °C with post-weld heat treatment, plus 40 °C without (E.4.2). "
    "Below −20 °C adjusted, the annex still applies with the impact test at or below the adjusted "
    "temperature; from −20 °C to below 0 °C the impact requirements of GB/T 150.2 table 3 apply and the rest "
    "of the annex need not; at 0 °C or above the annex need not be followed (E.4.3). The condition is not "
    "available for materials with a specified tensile strength above 540 MPa, design temperatures below "
    "−100 °C, fasteners and Q235 plates (E.4.4). GB/T 150.2-2024 (materials, impact energies, lower "
    "temperature limits) was not read, so this calculation stops at the adjusted temperature. The 2011 "
    "edition was not read.",
)

KINDS = ("membrane_governed", "not_membrane_governed")


def _need(v, name: str, why: str) -> float:
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: {why} needs {name}.", hint=f"Give {name}.")
    return v[name]


def _formula(v, ctx):
    design = v["design_temperature"]
    out = {}
    reasons = []
    if v["component_kind"] == "membrane_governed":
        stress = _need(v, "membrane_stress", "a part sized by membrane stress")
        allowable = _need(v, "ambient_allowable_stress", "a part sized by membrane stress")
        ratio = stress / allowable
        if stress > 50.0 * (1.0 + 1.0e-9):
            reasons.append(f"the membrane stress {stress:.1f} MPa is above 50 MPa")
    else:
        pressure = _need(v, "calculation_pressure", "a part not sized by membrane stress")
        ratio = pressure / _need(v, "maximum_allowable_pressure", "a part not sized by membrane stress")
    out["stress_ratio"] = ratio
    if ratio > 0.25 * (1.0 + 1.0e-9):
        reasons.append(f"the ratio {ratio:.3f} is above 0.25")
    if v["tensile_strength"] > 540.0 * (1.0 + 1.0e-9):
        reasons.append("the specified tensile strength is above 540 MPa")
    if design < -100.0 - 1.0e-9:
        reasons.append("the design temperature is below −100 °C")
    if design >= -20.0:
        ctx.warn("annex_not_applicable", "The design temperature is not below −20 °C: annex E does not apply.")
    qualifies = not reasons
    out["low_stress_condition"] = 1.0 if qualifies else 0.0
    if not qualifies:
        ctx.warn("low_stress_condition_not_met", "Not a low-stress condition: " + "; ".join(reasons) + ".")
        out["selection_temperature"] = design
        return out
    adjusted = design + (50.0 if v["heat_treatment"] == "post_weld_heat_treated" else 40.0)
    out["selection_temperature"] = adjusted
    if adjusted < -20.0:
        ctx.warn(
            "annex_still_applies",
            f"The adjusted temperature {adjusted:g} °C is still below −20 °C: annex E applies, with the impact "
            "test at or below that temperature.",
        )
    elif adjusted < 0.0:
        ctx.warn(
            "impact_test_by_material_part",
            f"The adjusted temperature {adjusted:g} °C is between −20 °C and 0 °C: impact requirements follow "
            "GB/T 150.2 table 3; the other rules of annex E need not be followed.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Low-temperature low-stress condition and adjusted temperature (GB/T 150.3 annex E)",
        version="1.0.0",
        summary=(
            "Checks whether a carbon or low-alloy steel pressure part below −20 °C is in the low-temperature "
            "low-stress condition of GB/T 150.3-2024 annex E and gives the adjusted temperature for choosing "
            "the material."
        ),
        keywords=(
            "low temperature vessel",
            "low stress condition",
            "GB/T 150.3 annex E",
            "minus 20 degC",
            "impact test temperature",
            "brittle fracture",
            "低温低应力工况",
            "低温容器",
            "低温压力容器判定",
            "冲击试验温度",
            "调整后的温度",
        ),
        inputs=(
            Param(
                "design_temperature",
                "Design temperature T_d of the part.",
                unit="degC",
                symbol="T_d",
                hard_min=-196.0,
                hard_max=50.0,
            ),
            Param(
                "component_kind",
                "Whether the thickness is set by primary general membrane stress (cylinder, sphere, cone) or not "
                "(flat cover, tubesheet, flange).",
                kind="choice",
                choices=KINDS,
            ),
            Param(
                "heat_treatment",
                "Whether the part is post-weld heat treated.",
                kind="choice",
                choices=("post_weld_heat_treated", "as_welded"),
            ),
            Param(
                "tensile_strength",
                "Specified minimum tensile strength R_m of the material.",
                unit="MPa",
                symbol="R_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "membrane_stress",
                "Largest primary general membrane tensile stress at the low temperature, axial stress from "
                "bending included (membrane_governed).",
                unit="MPa",
                symbol="σ",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "ambient_allowable_stress",
                "Allowable stress of the material at room temperature (membrane_governed).",
                unit="MPa",
                symbol="[σ]",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "calculation_pressure",
                "Largest calculation pressure at the design temperature (not_membrane_governed).",
                unit="MPa",
                symbol="p_c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "maximum_allowable_pressure",
                "Maximum allowable working pressure of the part at the design temperature.",
                unit="MPa",
                symbol="[p_w]",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("selection_temperature", "Temperature at which the material is chosen.", "degC", "T_dm"),
            Output("low_stress_condition", "1 if the low-stress condition is met, 0 if not.", "1", "LS"),
            Output("stress_ratio", "σ/[σ] or p_c/[p_w]; not above 0.25.", "1", "η"),
        ),
        formulas=(
            "membrane-governed parts: σ ≤ 50 MPa and σ/[σ] ≤ 0.25; other parts: p_c/[p_w] ≤ 0.25",
            "T_dm = T_d + 50 °C with post-weld heat treatment, T_d + 40 °C without",
        ),
        assumptions=(
            "Carbon or low-alloy steel pressure part that is not a fastener and not a Q235 plate.",
            "Nozzle reinforcement, stiffening rings and saddle pads take the stress ratio of the shell they are on.",
        ),
        limitations=(
            "The material requirements at the adjusted temperature (GB/T 150.2) are not included.",
            "Austenitic stainless steels follow other clauses of the annex.",
        ),
        sources=(GB_E4,),
        related=("mechanical/V-1004", "mechanical/V-2007"),
        formula=_formula,
    )
)
