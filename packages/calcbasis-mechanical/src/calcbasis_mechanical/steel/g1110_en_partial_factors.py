"""mechanical/G-1110 — recommended partial factors γM of the steel Eurocodes."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1110"

# resistance: (factor, symbol, part and clause that recommends it)
FACTORS = {
    "cross_section": (1.00, "γM0", "EN 1993-1-1 6.1(1) Note 2B"),
    "member_buckling": (1.00, "γM1", "EN 1993-1-1 6.1(1) Note 2B"),
    "tension_fracture": (1.25, "γM2", "EN 1993-1-1 6.1(1) Note 2B"),
    "bolts_welds_pins_bearing": (1.25, "γM2", "EN 1993-1-8 2.2, Table 2.1"),
    "slip_ultimate": (1.25, "γM3", "EN 1993-1-8 2.2, Table 2.1"),
    "slip_serviceability": (1.10, "γM3,ser", "EN 1993-1-8 2.2, Table 2.1"),
    "injection_bolt_bearing": (1.00, "γM4", "EN 1993-1-8 2.2, Table 2.1"),
    "hollow_section_joint": (1.00, "γM5", "EN 1993-1-8 2.2, Table 2.1"),
    "pin_serviceability": (1.00, "γM6,ser", "EN 1993-1-8 2.2, Table 2.1"),
    "bolt_preload": (1.10, "γM7", "EN 1993-1-8 2.2, Table 2.1"),
    "cold_formed_cross_section": (1.00, "γM0", "EN 1993-1-3 2(3)"),
    "cold_formed_member_buckling": (1.00, "γM1", "EN 1993-1-3 2(3)"),
    "cold_formed_net_section": (1.25, "γM2", "EN 1993-1-3 2(3)"),
    "cold_formed_fasteners_welds": (1.25, "γM2", "EN 1993-1-3 8.3(5), 8.4(5), 8.5.1(4)"),
    "cold_formed_serviceability": (1.00, "γM,ser", "EN 1993-1-3 2(5)"),
    "stainless_cross_section": (1.10, "γM0", "EN 1993-1-4 5.1(2), Table 5.1"),
    "stainless_member_buckling": (1.10, "γM1", "EN 1993-1-4 5.1(2), Table 5.1"),
    "stainless_fracture_and_connections": (1.25, "γM2", "EN 1993-1-4 5.1(2), Table 5.1"),
    "fatigue_damage_tolerant_low_consequence": (1.00, "γMf", "EN 1993-1-9 3(7), Table 3.1"),
    "fatigue_damage_tolerant_high_consequence": (1.15, "γMf", "EN 1993-1-9 3(7), Table 3.1"),
    "fatigue_safe_life_low_consequence": (1.15, "γMf", "EN 1993-1-9 3(7), Table 3.1"),
    "fatigue_safe_life_high_consequence": (1.35, "γMf", "EN 1993-1-9 3(7), Table 3.1"),
    "fire": (1.00, "γM,fi", "EN 1993-1-2 2.3(1)"),
    "tension_component": (1.00, "γR", "EN 1993-1-11 6.2(2), Table 6.2"),
    "tension_component_bending_reduced": (0.90, "γR", "EN 1993-1-11 6.2(2), Table 6.2"),
    "shear_connection": (1.25, "γV", "EN 1994-1-1 2.4.1.2(5)P"),
    "composite_slab_longitudinal_shear": (1.25, "γVs", "EN 1994-1-1 2.4.1.2(6)P"),
    "stud_fatigue": (1.00, "γMf,s", "EN 1994-1-1 2.4.1.2(7)P"),
}
_CHOICE_HELP = "; ".join(f"{k} ({sym}, {ref})" for k, (_, sym, ref) in FACTORS.items())

EUROCODES = Source(
    title="EN 1993-1-1, -1-2, -1-3, -1-4, -1-8, -1-9, -1-11 and EN 1994-1-1: recommended partial factors",
    publisher="CEN",
    license_status="method_cited",
    section="Clauses named beside each resistance",
    note="The recommended values in the Notes of each part, for buildings. γR of EN 1993-1-11 is 0.90 where the "
    "anchorage has measures that reduce bending stresses and 1.00 otherwise; it is applied as 1.5·γR to the "
    "breaking strength and as γR to the proof strength. National Annexes may set other values.",
)


def _formula(v, ctx):
    gamma, _, _ = FACTORS[v["resistance"]]
    ctx.warn(
        "national_annex",
        "This is the value the Eurocode recommends. Use the value of the National Annex of the country where "
        "the structure is built, if it differs.",
    )
    out = {"partial_factor": gamma, "reciprocal": 1.0 / gamma}
    if v.get("characteristic_resistance") is not None:
        out["design_resistance"] = v["characteristic_resistance"] / gamma
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Eurocode partial factors γM (EN 1993, EN 1994)",
        version="1.0.0",
        summary=(
            "Looks up the partial factor the steel Eurocodes recommend for a resistance: γM0, γM1 and γM2 of "
            "EN 1993-1-1; the joint factors γM2 to γM7 of EN 1993-1-8; the cold-formed, stainless, fatigue and "
            "fire factors of EN 1993-1-3, -1-4, -1-9 and -1-2; γR of EN 1993-1-11; and γV, γVs and γMf,s of "
            "EN 1994-1-1. Divides a characteristic resistance by it when one is given."
        ),
        keywords=(
            "partial factor",
            "gamma M0",
            "gamma M1",
            "gamma M2",
            "Eurocode 3",
            "recommended value",
            "National Annex",
            "分项系数",
            "抗力分项系数",
            "欧标 γM0 γM1 γM2",
        ),
        inputs=(
            Param(
                "resistance",
                "Resistance, with its symbol and clause: " + _CHOICE_HELP + ".",
                kind="choice",
                choices=tuple(FACTORS),
            ),
            Param(
                "characteristic_resistance",
                "Characteristic resistance R_k, in kN (or a moment entered as the same number). Optional.",
                unit="kN",
                symbol="R_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("partial_factor", "Recommended partial factor.", "1", "γM"),
            Output("design_resistance", "R_k/γM (when R_k is given).", "kN", "R_d"),
            Output("reciprocal", "1/γM.", "1", "1/γM", intermediate=True),
        ),  # fmt: skip
        formulas=("R_d = R_k/γM",),
        assumptions=("The values are the recommended ones for buildings; the resistance is chosen by the user.",),
        limitations=(
            "National Annex values are not included. Bridges (EN 1993-2), towers, silos and other application "
            "parts, and the concrete and reinforcement factors γc and γs, are not covered.",
        ),
        sources=(EUROCODES,),
        related=("mechanical/G-1111", "mechanical/G-1006"),
        formula=_formula,
    )
)
