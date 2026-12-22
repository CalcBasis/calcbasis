"""mechanical/M-5307 — flat spiral spring and clock spring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import positive
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-5307"
STRIP = Source(
    title="Strip under pure bending",
    license_status="own_derivation",
    note="With both ends held against turning every section of the strip carries the same moment, so the arbor turns by M·L/(E·I). A strip in a "
    "drum keeps its area L·t: it lies against the drum when it is unwound and around the arbor when it is wound up, and the difference "
    "of the coils is the number of useful turns.",
)


def _formula(v, ctx):
    b, t, length, e = v["strip_width"], v["strip_thickness"], v["strip_length"], v["elastic_modulus"]
    stiff = e * b * t**3 / 12.0 / length / 1e3  # N·m/rad
    if v["torque"] is not None and v["turns"] is not None:
        raise CalcError(
            "conflicting_inputs", f"{CALC_ID}: torque and turns are both given.", hint="Give only one of them."
        )
    out = {"torque_per_turn": stiff * 2.0 * math.pi, "stiffness": stiff}
    turns = None
    if v["torque"] is not None or v["turns"] is not None:
        torque = v["torque"] if v["torque"] is not None else stiff * 2.0 * math.pi * v["turns"]
        turns = torque / stiff / (2.0 * math.pi)
        stress = 6e3 * torque / (b * t**2)
        out.update(torque_result=torque, turns_result=turns, bending_stress=stress, energy=torque**2 / (2.0 * stiff))
        if v["allowable_stress"] is not None:
            out["utilization"] = stress / v["allowable_stress"]
            if stress > v["allowable_stress"] * (1.0 + 1e-9):
                ctx.warn("overloaded", "The bending stress is above the allowable stress.")
    if v["allowable_stress"] is not None:
        out["allowable_torque"] = v["allowable_stress"] * b * t**2 / 6e3
        out["allowable_turns"] = out["allowable_torque"] / out["torque_per_turn"]
    arbor, drum = v["arbor_diameter"], v["drum_diameter"]
    if arbor is not None:
        out["arbor_stress"] = e * t / (arbor + t)
        wound = math.sqrt(arbor**2 + 4.0 * length * t / math.pi)
        out["wound_diameter"] = wound
        if drum is not None:
            rest = drum**2 - 4.0 * length * t / math.pi
            if arbor >= drum or rest < arbor**2:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the strip does not fit between arbor and drum.",
                    hint=f"The length has to stay below {max(drum**2 - arbor**2, 0.0) * math.pi / (4.0 * t):.5g} mm.",
                )
            useful = ((wound - arbor) - (drum - math.sqrt(rest))) / (2.0 * t)
            out["useful_turns"] = useful
            out["fill"] = 400.0 * length * t / (math.pi * (drum**2 - arbor**2))
            out["best_length"] = math.pi * (drum**2 - arbor**2) / (8.0 * t)
            if turns is not None and turns > useful * (1.0 + 1e-9):
                ctx.warn("coils_touch", "The drum has no room for so many turns.")
    elif drum is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: arbor_diameter is needed with drum_diameter.",
            hint="Give both to get the useful turns.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spiral spring and clock spring",
        version="1.0.0",
        summary="Torque, turns and bending stress of a flat spiral spring from strip, and the useful turns and the best length of a clock "
        "spring in a drum.",
        keywords=(
            "spiral spring",
            "clock spring",
            "power spring turns",
            "hairspring",
            "flat strip spring torque",
            "mainspring drum",
            "平面涡卷弹簧",
            "发条弹簧",
            "游丝",
            "发条盒",
            "涡卷弹簧扭矩",
        ),
        inputs=(
            positive("strip_width", "Width of the strip.", "mm", "b"),
            positive("strip_thickness", "Thickness of the strip.", "mm", "t"),
            positive("strip_length", "Length of the strip that can bend.", "mm", "L"),
            optional("torque", "Torque on the arbor. Give this or turns, or none for the drum alone.", "N*m", "M"),
            optional("turns", "Turns of the arbor from the free state.", None, "N"),
            MODULUS,
            optional("allowable_stress", "Allowable bending stress of the strip.", "MPa", "σ_zul"),
            optional("arbor_diameter", "Diameter of the arbor.", "mm", "d_K"),
            optional("drum_diameter", "Inside diameter of the drum.", "mm", "D_H"),
        ),
        outputs=(
            Output("torque_result", "Torque on the arbor.", "N*m", "M_0"),
            Output("turns_result", "Turns of the arbor from the free state.", "1", "N_0"),
            Output("bending_stress", "Bending stress of the strip.", "MPa", "σ_b"),
            Output("utilization", "Bending stress over allowable stress.", "1", "u"),
            Output("allowable_torque", "Torque at the allowable stress.", "N*m", "M_zul"),
            Output("allowable_turns", "Turns at the allowable stress.", "1", "N_zul"),
            Output("torque_per_turn", "Torque for each turn.", "N*m", "M_1"),
            Output("stiffness", "Torsional stiffness.", "N*m/rad", "c"),
            Output("energy", "Energy in the spring.", "J", "W"),
            Output("arbor_stress", "Bending stress of a flat strip laid around the arbor.", "MPa", "σ_K"),
            Output("wound_diameter", "Outside diameter of the coils wound up tightly.", "mm", "D_1"),
            Output("useful_turns", "Turns between the coils on the drum wall and on the arbor.", "1", "N_H"),
            Output("fill", "Share of the room between arbor and drum that the strip fills.", "percent", "f"),
            Output("best_length", "Length that gives the most turns in this drum.", "mm", "L_opt"),
        ),
        formulas=(
            "I = b·t³/12, c = E·I/L, M_1 = 2·π·c",
            "M_0 = 2·π·c·N, σ_b = 6·M_0/(b·t²), W = M_0²/(2·c)",
            "M_zul = σ_zul·b·t²/6, N_zul = M_zul/M_1, σ_K = E·t/(d_K + t)",
            "D_1 = √(d_K² + 4·L·t/π), D_2 = √(D_H² − 4·L·t/π)",
            "N_H = [(D_1 − d_K) − (D_H − D_2)]/(2·t)",
            "f = 4·L·t/(π·(D_H² − d_K²)), L_opt = π·(D_H² − d_K²)/(8·t)",
        ),
        assumptions=(
            "Both ends are held so that they cannot turn against arbor and drum.",
            "For torque and stress the coils do not touch each other.",
            "In the drum the coils lie tightly on each other.",
        ),
        limitations=(
            "With a hinged outer end the coils move to one side and the stress is higher.",
            "In a clock spring coils rub on each other; the torque that comes out is lower than the one put in.",
            "The torque of a clock spring in a drum does not follow the straight line near both ends.",
        ),
        sources=(STRIP,),
        related=("mechanical/M-5301", "mechanical/M-5306", "mechanical/M-5009"),
        formula=_formula,
    )
)
