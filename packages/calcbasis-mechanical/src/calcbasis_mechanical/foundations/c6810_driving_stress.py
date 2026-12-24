"""mechanical/C-6810 — Driving stresses in a concrete pile (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb import jgj94, positive, zero

CALC_ID = "mechanical/C-6810"
SCOPE = "Follows JGJ 94-2008, with GB 55003-2021 where it replaces it. Regional codes may set other values."
HAMMER = {"drop": (1.0, 0.6), "diesel": (1.4, 0.8)}
TENSION = {"pipe": (0.33, 0.5, 0.25), "solid": (0.25, 0.33, 0.25)}


def _formula(v, ctx):
    alpha, efficiency = HAMMER[v["hammer"]]
    ah, ac, a = v["hammer_area"], v["cushion_area"], v["pile_area"]
    eh, ec, e = (1000.0 * v[k] for k in ("hammer_modulus", "cushion_modulus", "pile_modulus"))  # kPa
    gh, gc, g = v["hammer_unit_weight"], v["cushion_unit_weight"], v["pile_unit_weight"]
    first = 1.0 + ac / ah * math.sqrt(ec * gc / (eh * gh))
    second = 1.0 + a / ac * math.sqrt(e * g / (ec * gc))
    stress = alpha * math.sqrt(2.0 * efficiency * e * g * v["drop_height"]) / (first * second) / 1000.0
    low, high, around = TENSION[v["pile_kind"]]
    result = {
        "compression_stress": stress,
        "axial_tension": high * stress,
        "axial_tension_low": low * stress,
        "side_tension": around * stress,
        "driving_force": 1000.0 * stress * a,
        "hammer_divisor": first,
        "pile_divisor": second,
    }
    fc, ft, pre = v["compression_strength"], v["tension_strength"], v["prestress"]
    use = []
    if fc is not None:
        result["compression_utilization"] = 100.0 * stress / fc
        use.append(result["compression_utilization"])
        if stress > fc * (1.0 + 1e-9):
            ctx.warn(
                "crushing",
                f"The compression of {stress:.4g} MPa is above the strength of {fc:.4g} MPa. Lower the drop or use a softer cushion.",
            )
    if ft is not None:
        pulled = max(high * stress - pre, around * stress)
        result["tension_utilization"] = 100.0 * pulled / ft
        use.append(result["tension_utilization"])
        if pulled > ft * (1.0 + 1e-9):
            ctx.warn("cracking", f"The tension of {pulled:.4g} MPa is above the strength of {ft:.4g} MPa.")
    if use:
        result["utilization"] = max(use)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Driving stresses in a concrete pile (JGJ 94)",
        version="1.0.0",
        summary="Largest compression in a precast pile under the blow of a drop or diesel hammer, with the tension along the pile and around it, against the strength of the concrete, to JGJ 94-2008, 5.8.12.",
        keywords=(
            "把桩打裂",
            "锤击沉桩",
            "pile crack when hammered in",
            "pile driving stress",
            "driving stress",
            "hammer blow",
            "diesel hammer",
            "drop hammer",
            "precast pile",
            "prestressed pile",
            "tension during driving",
            "pile cushion",
            "锤击压应力",
            "锤击拉应力",
            "预制桩",
            "预应力管桩",
            "柴油锤",
            "自由落锤",
            "桩垫",
            "沉桩",
            "JGJ 94",
        ),
        inputs=(
            Param("hammer", "Kind of hammer.", kind="choice", choices=("drop", "diesel")),
            positive("drop_height", "Height of the fall of the hammer.", "m", "H"),
            positive("hammer_area", "Cross-section of the hammer.", "m**2", "A_H"),
            positive(
                "hammer_modulus",
                "Elastic modulus of the hammer.",
                "MPa",
                "E_H",
                default=206000.0,
                default_reason="steel (GB 50017)",
            ),
            positive(
                "hammer_unit_weight",
                "Unit weight of the hammer.",
                "kN/m**3",
                "γ_H",
                default=78.5,
                default_reason="steel",
            ),
            positive("cushion_area", "Cross-section of the cushion on the pile.", "m**2", "A_c"),
            positive("cushion_modulus", "Elastic modulus of the cushion.", "MPa", "E_c"),
            positive("cushion_unit_weight", "Unit weight of the cushion.", "kN/m**3", "γ_c"),
            positive("pile_area", "Cross-section of the concrete of the pile.", "m**2", "A"),
            positive("pile_modulus", "Elastic modulus of the pile.", "MPa", "E"),
            positive(
                "pile_unit_weight",
                "Unit weight of the pile.",
                "kN/m**3",
                "γ_p",
                default=25.0,
                default_reason="reinforced concrete",
            ),
            Param(
                "pile_kind",
                "pipe: prestressed pipe pile. solid: reinforced or prestressed solid pile.",
                kind="choice",
                choices=("pipe", "solid"),
            ),
            positive(
                "compression_strength", "Design compressive strength of the concrete, for a check.", "MPa", "f_c", False
            ),
            positive("tension_strength", "Design tensile strength of the concrete, for a check.", "MPa", "f_t", False),
            zero(
                "prestress",
                "Compression in the concrete from the prestress, after losses. It is taken off the tension along the pile.",
                "MPa",
                "σ_pc",
                "no help from prestress is on the safe side",
            ),
        ),
        outputs=(
            Output("utilization", "Larger of the two checks.", "percent", "η"),
            Output("compression_stress", "Largest compression in the pile.", "MPa", "σ_p"),
            Output("axial_tension", "Largest tension along the pile, upper value.", "MPa", "σ_t"),
            Output("axial_tension_low", "The same, lower value.", "MPa", "σ_tl"),
            Output("side_tension", "Tension around the pile or across it.", "MPa", "σ_h"),
            Output("compression_utilization", "Compression over the strength.", "percent", "η_c"),
            Output("tension_utilization", "Tension over the strength.", "percent", "η_t"),
            Output("driving_force", "Force in the pile head.", "kN", "F_p"),
            Output("hammer_divisor", "Divisor for the step from hammer to cushion.", "1", "k_1"),
            Output("pile_divisor", "Divisor for the step from cushion to pile.", "1", "k_2"),
        ),
        formulas=(
            "k_1 = 1 + (A_c/A_H)·√(E_c·γ_c/(E_H·γ_H))",
            "k_2 = 1 + (A/A_c)·√(E·γ_p/(E_c·γ_c))",
            "σ_p = α·√(2·e·E·γ_p·H)/(k_1·k_2)",
            "α = 1.0, e = 0.6 for a drop hammer; α = 1.4, e = 0.8 for a diesel hammer",
            "pipe: σ_tl = 0.33·σ_p, σ_t = 0.5·σ_p, σ_h = 0.25·σ_p",
            "solid: σ_tl = 0.25·σ_p, σ_t = 0.33·σ_p, σ_h = 0.25·σ_p",
            "η_c = σ_p/f_c, η_t = max(σ_t − σ_pc, σ_h)/f_t",
            "F_p = σ_p·A",
        ),
        assumptions=(
            "The blow runs through hammer, cushion and pile as a stress wave in slender bars.",
            "The pile is long, so the wave from the tip does not add to the first compression.",
        ),
        limitations=(
            SCOPE,
            "The standard asks for this check of precast and prestressed piles that must stay free of cracks.",
            "The tension along the pile arises when it goes through soft soil or changes its section, at 0.5 to 0.7 of the length from the tip.",
            "The standard compares the tension with the tensile strength alone. Taking the prestress off is our own addition, for σ_pc above zero.",
            "Use the stiffness of the cushion after some blows; it grows while the pile is driven.",
        ),
        sources=(jgj94("5.8.12 and Table 5.8.12", "Stresses from driving."),),
        related=(
            "mechanical/C-6801",
            "mechanical/C-6806",
            "mechanical/C-6202",
        ),
        formula=_formula,
    )
)
