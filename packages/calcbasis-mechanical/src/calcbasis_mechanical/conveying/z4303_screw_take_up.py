"""mechanical/Z-4303 — screw take-up of a conveyor: torque, stress and buckling."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import THREAD, scope_error

CALC_ID = "mechanical/Z-4303"


def _formula(v, ctx):
    mean, core, pitch = v["pitch_diameter"], v["core_diameter"], v["pitch"]
    if core >= mean:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the core must be thinner than the pitch diameter.", hint="Check the thread."
        )
    force = 1000.0 * (v["belt_pull"] + v["slide_friction"]) / v["screws"]
    lead = math.atan(pitch / (math.pi * mean))
    rub = math.atan(v["thread_friction"] / math.cos(math.radians(v["flank_angle"])))
    if lead + rub >= math.radians(89.0):
        raise scope_error(CALC_ID, "the thread jams with this pitch and friction.", "Take a smaller pitch.")
    collar = v["collar_friction"] * v["collar_diameter"] / 2.0
    thread = force * mean / 2.0 * math.tan(lead + rub)
    tighten = thread + force * collar
    loosen = force * (mean / 2.0 * math.tan(rub - lead) + collar)
    area = math.pi * core**2 / 4.0
    stress = math.hypot(force / area, math.sqrt(3.0) * thread / (math.pi * core**3 / 16.0))
    out = {
        "screw_force": force / 1000.0,
        "tightening_torque": tighten / 1000.0,
        "loosening_torque": loosen / 1000.0,
        "screw_efficiency": force * pitch / (2.0 * math.pi * tighten),
        "equivalent_stress": stress,
        "yield_safety": v["yield_strength"] / stress,
    }
    if loosen <= 0.0:
        ctx.warn("not_self_locking", "The screw does not hold by itself: lock it.")
    if stress > v["yield_strength"]:
        ctx.warn("core_yields", "The core of the screw yields while the belt is tensioned.")
    if v["lever"] is not None:
        out["hand_force"] = tighten / v["lever"]
    if v["free_length"] is not None:
        slender = 4.0 * v["free_length"] / core
        limit = math.pi * math.sqrt(1000.0 * v["modulus"] / v["yield_strength"]) * math.sqrt(2.0)
        if slender >= limit:
            buckle = math.pi**2 * 1000.0 * v["modulus"] * area / slender**2
        else:
            buckle = area * v["yield_strength"] * (1.0 - slender**2 / (2.0 * limit**2))
        out |= {"slenderness": slender, "buckling_force": buckle / 1000.0, "buckling_safety": buckle / force}
        if buckle < force:
            ctx.warn("buckles", "The screw buckles: pull with it, shorten it or make it thicker.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Screw take-up of a conveyor: torque, stress and buckling",
        version="1.0.0",
        summary="Force on each screw of a screw take-up from the belt tension, the torque and hand force to turn it under load, whether it holds by itself, the stress in its core, and its safety against buckling.",
        keywords=(
            "screw take-up",
            "take-up screw",
            "tensioning screw",
            "tightening torque",
            "trapezoidal thread",
            "螺旋拉紧",
            "丝杠",
            "拉紧螺杆",
            "拧紧力矩",
            "压杆稳定",
        ),
        inputs=(
            Param(
                "belt_pull",
                "Sum of the belt tensions at the take-up pulley.",
                unit="kN",
                symbol="F_T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slide_friction",
                "Force to move the pulley with its bearings along the guides.",
                unit="kN",
                symbol="F_g",
                required=False,
                default=0.0,
                default_reason="friction left out",
                hard_min=0.0,
            ),
            Param(
                "screws",
                "Number of screws that share the force.",
                symbol="z",
                required=False,
                default=2.0,
                default_reason="one per bearing",
                hard_min=1.0,
                whole=True,
                hard_max=4.0,
            ),
            Param(
                "pitch_diameter",
                "Pitch diameter of the thread, for trapezoidal threads from mechanical/M-3509.",
                unit="mm",
                symbol="d_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "core_diameter",
                "Core diameter of the thread.",
                unit="mm",
                symbol="d_3",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pitch", "Pitch of a single start thread.", unit="mm", symbol="P", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "flank_angle",
                "Angle of the loaded flank: 15 degrees for trapezoidal, 30 for metric threads.",
                unit="deg",
                symbol="β",
                required=False,
                default=15.0,
                default_reason="trapezoidal thread",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "thread_friction",
                "Friction factor in the thread.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "collar_diameter",
                "Mean diameter of the bearing face of the nut or collar.",
                unit="mm",
                symbol="d_c",
                required=False,
                default=0.0,
                default_reason="no collar friction",
                hard_min=0.0,
            ),
            Param(
                "collar_friction",
                "Friction factor there.",
                symbol="μ_c",
                required=False,
                default=0.15,
                default_reason="lightly greased steel, to be checked",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "lever",
                "Length of the spanner or lever.",
                unit="mm",
                symbol="l_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "free_length",
                "Buckling length of a screw that is pushed; left out for a screw that is pulled.",
                unit="mm",
                symbol="l_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength of the screw.",
                unit="MPa",
                symbol="R_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("screw_force", "Force in one screw.", "kN", "F_1"),
            Output("tightening_torque", "Torque to tension the belt.", "N*m", "T_a"),
            Output(
                "loosening_torque", "Torque to loosen it; negative if the screw turns back by itself.", "N*m", "T_l"
            ),
            Output("hand_force", "Force at the lever.", "N", "F_H"),
            Output("screw_efficiency", "Work on the belt over work at the lever.", "1", "η"),
            Output("equivalent_stress", "Equivalent stress in the core from force and torque.", "MPa", "σ_v"),
            Output("yield_safety", "Yield strength over this stress.", "1", "S_F"),
            Output("buckling_force", "Force at which the screw buckles.", "kN", "F_k"),
            Output("buckling_safety", "Buckling force over force.", "1", "S_k"),
            Output("slenderness", "Slenderness of the core.", "1", "λ"),
        ),
        formulas=(
            "F_1 = (F_T + F_g)/z",
            "T_a = T_g + F_1·μ_c·d_c/2, T_g = F_1·d_2·tan(φ + ρ)/2",
            "tan φ = P/(π·d_2), tan ρ = μ/cos β",
            "σ_v = √(σ² + 3·τ²), σ = 4·F_1/(π·d_3²), τ = 16·T_g/(π·d_3³)",
            "F_k = π³·E·d_3⁴/(64·l_k²) or A·R_e·(1 − λ²/(2·λ_g²))",
        ),
        assumptions=("Both screws take the same share, and the pulley stays square to the belt.",),
        limitations=(
            "Friction in old, dry or rusty threads can be twice as high as in greased ones.",
            "A screw take-up does not follow the stretch of the belt: use it for short conveyors only.",
            "A plain safety against buckling is given; the needed value is for the designer to choose.",
        ),
        sources=(THREAD,),
        related=(
            "mechanical/Z-4301",
            "mechanical/Z-4304",
            "mechanical/Z-5105",
            "mechanical/M-3509",
        ),
        formula=_formula,
    )
)
