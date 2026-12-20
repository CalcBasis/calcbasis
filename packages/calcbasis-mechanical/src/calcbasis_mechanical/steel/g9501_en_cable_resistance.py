"""mechanical/G-9501 — tension resistance and stress limits of cables, ropes and bars to EN 1993-1-11."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9501"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_11 = Source(
    title="EN 1993-1-11:2006 Eurocode 3 — Design of structures with tension components",
    publisher="CEN",
    license_status="method_cited",
    section="2.3.1, Table 2.2; 6.2, Tables 6.2 and 6.3; 7.2, Tables 7.1 and 7.2",
    note="F_Rd = min(F_uk/(1.5·γR), F_k/γR) (6.2); γR 0.90 with measures that reduce bending at the anchorage, "
    "1.00 without (Table 6.2, recommended). F_uk = A_m·f_uk for bars and group C (6.3); F_uk = F_min·k_e for "
    "group B ropes (6.4), F_min = K·d²·R_r/1000 kN (6.5); k_e 1.0 metal or resin socket, 0.9 ferrule-secured "
    "eye or swaged socket, 0.8 U-bolt grip (Table 6.3). A_m = π·d²·f/4 (2.2) with the fill factors and unit "
    "weights of Table 2.2, g_k = w·A_m (2.1). σ_uk = F_uk/A_m (7.1); f_const 0.60 or 0.55·σ_uk (Table 7.1), "
    "f_SLS 0.50 or 0.45·σ_uk (Table 7.2), recommended values.",
)

TERMINATION_LOSS = {
    "metal_socket": 1.0,
    "resin_socket": 1.0,
    "ferrule_eye": 0.9,
    "swaged_socket": 0.9,
    "u_bolt_grip": 0.8,
}
# Table 2.2: fill factor f and unit weight w (×10⁻⁷ N/mm³)
ROPES = {
    "spiral_1_layer": (0.77, 830e-7),
    "spiral_2_layers": (0.76, 830e-7),
    "spiral_3_to_6_layers": (0.75, 830e-7),
    "spiral_over_6_layers": (0.73, 830e-7),
    "locked_1_z_layer": (0.81, 830e-7),
    "locked_2_z_layers": (0.84, 830e-7),
    "locked_over_2_z_layers": (0.88, 830e-7),
    "strand_rope": (0.56, 930e-7),
}
STRESS_LIMITS = {
    "construction_first": 0.60,
    "construction_after": 0.55,
    "service_with_bending": 0.50,
    "service_without_bending": 0.45,
}


def breaking_force(k: float, d: float, rope_grade: float, k_e: float) -> float:
    """F_uk in kN of a group B rope: K·d²·R_r/1000·k_e, (6.4) and (6.5)."""
    return k * d**2 * rope_grade / 1000.0 * k_e


def tension_resistance(f_uk: float, gamma_r: float, f_k: float | None = None) -> float:
    """F_Rd of (6.2); without F_k only the breaking-strength term is used."""
    resistance = f_uk / (1.5 * gamma_r)
    if f_k is not None:
        resistance = min(resistance, f_k / gamma_r)
    return resistance


def _formula(v, ctx):
    gamma_r = 0.90 if v["bending_measures"] == "yes" else 1.00
    area = v.get("metallic_area")
    construction = v.get("rope_construction")
    unit_weight = None
    fmin = None
    if v["component"] == "group_b_rope":
        for name in ("diameter", "breaking_force_factor", "rope_grade"):
            if v.get(name) is None:
                raise CalcError(
                    "missing_input",
                    f"A group B rope needs {name}.",
                    hint="Give the nominal diameter, the minimum breaking force factor K and the rope grade R_r "
                    "from EN 12385-2 or the maker's data.",
                )
        d = v["diameter"]
        fmin = v["breaking_force_factor"] * d**2 * v["rope_grade"] / 1000.0
        f_uk = fmin * TERMINATION_LOSS[v["termination"]]
        if construction is not None:
            fill, unit_weight = ROPES[construction]
            if area is None:
                area = math.pi * d**2 * fill / 4.0
    else:
        if area is None or v.get("tensile_strength") is None:
            raise CalcError(
                "missing_input",
                "A bar or group C component needs metallic_area and tensile_strength.",
                hint="Give the metallic cross-section A_m and the characteristic tensile strength f_uk of the "
                "bar, wire or strand.",
            )
        f_uk = area * v["tensile_strength"] / 1000.0
    f_k = v.get("proof_strength")
    if f_k is not None and f_k > f_uk:
        raise CalcError(
            "invalid_value",
            f"The proof strength {f_k:.0f} kN is above the breaking strength {f_uk:.0f} kN.",
            hint="Check F_k: it is the 0.1 % or 0.2 % proof force, below the breaking force.",
        )
    if f_k is None:
        ctx.warn(
            "proof_not_checked",
            "No proof strength given, so only F_uk/(1.5·γR) is used. EN 1993-1-11 allows this only where "
            "F_k/F_uk ≥ 1/1.50, e.g. fully locked coil ropes.",
        )
    resistance = tension_resistance(f_uk, gamma_r, f_k)
    utilisation = None
    if v.get("design_force") is not None:
        utilisation = v["design_force"] / resistance
        if utilisation > 1.0:
            ctx.warn("resistance_exceeded", f"F_Ed/F_Rd = {utilisation:.2f} > 1.")
    sigma_uk = stress_limit = service_stress = service_ratio = None
    if area is not None:
        sigma_uk = f_uk * 1000.0 / area
        stress_limit = STRESS_LIMITS[v["stress_stage"]] * sigma_uk
        if v.get("service_force") is not None:
            service_stress = v["service_force"] * 1000.0 / area
            service_ratio = service_stress / stress_limit
            if service_ratio > 1.0:
                ctx.warn(
                    "stress_limit_exceeded",
                    f"The characteristic stress {service_stress:.0f} MPa is above the limit {stress_limit:.0f} MPa.",
                )
    elif v.get("service_force") is not None:
        ctx.warn(
            "stress_not_checked",
            "The stress limit needs the metallic area: give metallic_area or rope_construction.",
        )
    return {
        "tension_resistance": resistance,
        "utilisation": utilisation,
        "breaking_strength": f_uk,
        "minimum_breaking_force": fmin,
        "partial_factor": gamma_r,
        "metallic_area": area,
        "self_weight": unit_weight * area if unit_weight is not None and area is not None else None,
        "breaking_stress": sigma_uk,
        "stress_limit": stress_limit,
        "service_stress": service_stress,
        "stress_ratio": service_ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cable and tension bar resistance (EN 1993-1-11)",
        version="1.0.0",
        summary=(
            "Design tension resistance of a wire rope, strand or prestressing bar to EN 1993-1-11 6.2: the "
            "breaking strength divided by 1.5·γR, or the proof strength divided by γR, whichever is lower. "
            "Group B ropes start from the minimum breaking force K·d²·R_r reduced for the end termination; bars "
            "and group C components from A_m·f_uk. Also gives the metallic area and self weight from the fill "
            "factors of Table 2.2, and checks a characteristic force against the stress limits of 7.2."
        ),
        keywords=(
            "cable tension resistance",
            "wire rope breaking strength",
            "EN 1993-1-11",
            "tension component",
            "spiral strand",
            "fully locked coil rope",
            "rope fill factor",
            "钢索承载力",
            "钢丝绳破断力",
            "拉索设计抗力",
            "钢拉杆",
            "密封钢丝绳",
        ),
        inputs=(
            Param(
                "component",
                "group_b_rope: spiral strand, fully locked or strand rope (EN 12385). bar_or_group_c: "
                "prestressing bar, parallel wires or strands.",
                kind="choice",
                choices=("group_b_rope", "bar_or_group_c"),
            ),
            Param(
                "bending_measures",
                "yes if the anchorage has measures that reduce bending from cable rotation (γR 0.90).",
                kind="choice",
                choices=("yes", "no"),
            ),
            Param("diameter", "Nominal rope diameter (group B).", unit="mm", symbol="d", required=False, **_POS),
            Param(
                "breaking_force_factor",
                "Minimum breaking force factor K of the rope (group B), from EN 12385-2.",
                unit="1",
                symbol="K",
                required=False,
                **_POS,
            ),
            Param("rope_grade", "Rope grade (group B).", unit="MPa", symbol="R_r", required=False, **_POS),
            Param(
                "termination",
                "End termination of a group B rope (Table 6.3).",
                kind="choice",
                choices=tuple(TERMINATION_LOSS),
                required=False,
                default="metal_socket",
                default_reason="Socketed ends lose no strength (k_e = 1.0); choose the actual termination.",
            ),
            Param(
                "rope_construction",
                "Rope construction for the fill factor and unit weight of Table 2.2 (group B).",
                kind="choice",
                choices=tuple(ROPES),
                required=False,
            ),
            Param(
                "metallic_area",
                "Metallic cross-section A_m. Needed for bars and group C; for ropes it overrides the fill-factor value.",
                unit="mm**2",
                symbol="A_m",
                required=False,
                **_POS,
            ),
            Param(
                "tensile_strength",
                "Characteristic tensile strength of the bar, wire or strand (bars and group C).",
                unit="MPa",
                symbol="f_uk",
                required=False,
                **_POS,
            ),
            Param(
                "proof_strength",
                "Characteristic proof strength F_k of the component (Table 6.1).",
                unit="kN",
                symbol="F_k",
                required=False,
                **_POS,
            ),
            Param("design_force", "Design axial force.", unit="kN", symbol="F_Ed", required=False, hard_min=0.0),
            Param(
                "service_force",
                "Characteristic axial force for the stress limit.",
                unit="kN",
                symbol="F_k,ser",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "stress_stage",
                "Stress limit: construction_first (0.60), construction_after (0.55), service_with_bending "
                "(0.50), service_without_bending (0.45) times σ_uk.",
                kind="choice",
                choices=tuple(STRESS_LIMITS),
                required=False,
                default="service_without_bending",
                default_reason="The lowest recommended limit, 0.45·σ_uk, for the service phase.",
            ),
        ),
        outputs=(
            Output("tension_resistance", "Design tension resistance.", "kN", "F_Rd"),
            Output("utilisation", "Design force over resistance.", "1", "F_Ed/F_Rd"),
            Output("breaking_strength", "Characteristic breaking strength.", "kN", "F_uk"),
            Output("minimum_breaking_force", "Minimum breaking force of the rope.", "kN", "F_min", intermediate=True),
            Output("partial_factor", "Partial factor γR.", "1", "γR", intermediate=True),
            Output("metallic_area", "Metallic cross-section.", "mm**2", "A_m"),
            Output("self_weight", "Nominal self weight per metre.", "kN/m", "g_k"),
            Output("breaking_stress", "Breaking stress F_uk/A_m.", "MPa", "σ_uk", intermediate=True),
            Output("stress_limit", "Stress limit for the chosen stage.", "MPa", "f_lim"),
            Output("service_stress", "Characteristic stress.", "MPa", "σ"),
            Output("stress_ratio", "Characteristic stress over the limit.", "1", "σ/f_lim"),
        ),
        formulas=(
            "F_Rd = min(F_uk/(1.5·γR), F_k/γR)",
            "F_uk = A_m·f_uk",
            "F_uk = K·d²·R_r/1000·k_e",
            "A_m = π·d²·f/4",
            "g_k = w·A_m",
            "σ_uk = F_uk/A_m",
        ),
        assumptions=(
            "γR, the stress limits and the loss factors are the recommended values; a National Annex may change them.",
            "F_k is the characteristic proof strength from the product standard or the maker; it is not derived here.",
        ),
        limitations=(
            "Saddles, clamps, fatigue and the strength of sockets and pins are not checked.",
            "Tension rods of ordinary structural steel are designed to EN 1993-1-1, not by this calculation.",
        ),
        sources=(EN_1993_1_11,),
        related=("mechanical/G-9502", "mechanical/G-9503", "mechanical/G-9504", "mechanical/G-9505"),
        formula=_formula,
    )
)
