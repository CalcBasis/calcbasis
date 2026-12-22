"""mechanical/M-8210 — gland force and friction of a stuffing box."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-8210"
STUFFING = Source(
    title="Stress along the packing of a stuffing box",
    license_status="own_derivation",
    note="An axial stress σ in the packing presses with K·σ against shaft and box. Friction on both walls takes it away along the way: "
    "dσ/dx = −4·K·(μ·d + μ_B·D)/(D² − d²)·σ, so the stress falls as an exponential from the gland to the fluid. The packing seals if it still "
    "presses harder than the fluid at the far end.",
)


def _formula(v, ctx):
    shaft, box, length = v["shaft_diameter"], v["box_diameter"], v["packing_length"]
    if box <= shaft:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there is no room for the packing.",
            hint="box_diameter has to be larger than shaft_diameter.",
        )
    k, mu = v["radial_factor"], v["friction_shaft"]
    wall = mu if v["friction_box"] is None else v["friction_box"]
    area = math.pi / 4.0 * (box**2 - shaft**2)
    decay = 4.0 * k * (mu * shaft + wall * box) / (box**2 - shaft**2)
    fall = math.exp(-decay * length)
    needed = v["safety_factor"] * v["pressure"] / (k * fall)
    given = exactly_one(CALC_ID, v, "gland_force", "gland_stress") if v["gland_force"] or v["gland_stress"] else None
    if given is None:
        stress = needed
    else:
        stress = v["gland_force"] * 1e3 / area if given == "gland_force" else v["gland_stress"]
    mean = stress * (-math.expm1(-decay * length)) / (decay * length)
    friction = mu * k * mean * math.pi * shaft * length
    out = {
        "gland_force_result": stress * area / 1e3,
        "gland_stress_result": stress,
        "needed_gland_stress": needed,
        "needed_gland_force": needed * area / 1e3,
        "end_pressure": k * stress * fall,
        "stress_ratio": fall,
        "friction_force": friction / 1e3,
        "friction_torque": friction * shaft / 2e3,
    }
    if v["pressure"] > 0.0:
        out["sealing_ratio"] = k * stress * fall / v["pressure"]
    if v["speed"] is not None:
        out["sliding_speed"] = math.pi * shaft * v["speed"] / 6e4
        out["friction_power"] = friction * out["sliding_speed"] / 1e3
    if v["bolt_count"] is not None:
        out["bolt_force"] = out["gland_force_result"] / whole(CALC_ID, v["bolt_count"], "the number of bolts", 1)
    if stress < needed * (1.0 - 1e-9):
        ctx.warn(
            "leaks", "At the fluid end the packing presses less than wanted. Tighten the gland or use fewer rings."
        )
    if fall < 0.2:
        ctx.warn(
            "long_packing",
            "Less than a fifth of the gland stress reaches the last ring. More rings mostly add friction.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stuffing box: gland force and packing friction",
        version="1.0.0",
        summary="Gland force that a soft packing needs to seal, how the pressure falls along the rings, and the friction force, torque "
        "and power at the shaft or stem.",
        keywords=(
            "stuffing box",
            "gland packing",
            "packing friction",
            "gland force",
            "valve stem packing torque",
            "soft packing seal",
            "填料密封",
            "压盖力",
            "盘根",
            "填料函",
            "填料摩擦力",
            "阀杆填料",
        ),
        inputs=(
            positive("shaft_diameter", "Diameter of the shaft, stem or rod.", "mm", "d"),
            positive("box_diameter", "Bore of the stuffing box.", "mm", "D"),
            positive("packing_length", "Length of all packing rings, compressed.", "mm", "L"),
            Param("pressure", "Pressure of the fluid.", unit="MPa", symbol="p", hard_min=0.0),
            positive("friction_shaft", "Friction coefficient between packing and shaft.", None, "μ", hard_max=1.0),
            positive(
                "friction_box",
                "Friction coefficient between packing and box. Left out: as at the shaft.",
                None,
                "μ_B",
                required=False,
                hard_max=1.0,
            ),
            positive(
                "radial_factor",
                "Radial over axial stress of the packing, from the packing maker.",
                None,
                "K",
                hard_max=1.0,
            ),
            optional("gland_force", "Force of the gland. Left out: the force that is just needed.", "kN", "F_g"),
            optional("gland_stress", "Stress under the gland, instead of gland_force.", "MPa", "σ_g"),
            Param(
                "safety_factor",
                "Wanted pressure of the last ring on the shaft over the pressure of the fluid.",
                symbol="S",
                default=1.0,
                default_reason="the packing just seals",
                hard_min=1.0,
            ),
            optional("speed", "Speed of a turning shaft.", "rpm", "n"),
            optional("bolt_count", "Number of gland bolts.", None, "z"),
        ),
        outputs=(
            Output("gland_force_result", "Force of the gland.", "kN", "F_0"),
            Output("gland_stress_result", "Stress under the gland.", "MPa", "σ_0"),
            Output("needed_gland_force", "Gland force for the wanted safety.", "kN", "F_req"),
            Output("needed_gland_stress", "Gland stress for the wanted safety.", "MPa", "σ_req"),
            Output("sealing_ratio", "Pressure of the last ring over pressure of the fluid.", "1", "s"),
            Output("friction_force", "Friction at the shaft, along or around it.", "kN", "F_R"),
            Output("friction_torque", "Friction torque of a turning shaft.", "N*m", "M_R"),
            Output("friction_power", "Heat at the turning shaft.", "kW", "P_R"),
            Output("sliding_speed", "Speed of the shaft surface.", "m/s", "v"),
            Output("bolt_force", "Force of each gland bolt.", "kN", "F_b"),
            Output("end_pressure", "Pressure of the last ring on the shaft.", "MPa", "p_L"),
            Output("stress_ratio", "Stress at the fluid end over stress under the gland.", "1", "ε"),
        ),
        formulas=(
            "κ = 4·K·(μ·d + μ_B·D)/(D² − d²), ε = e^(−κ·L)",
            "A = π·(D² − d²)/4, σ_req = S·p/(K·ε), F_req = σ_req·A",
            "p_L = K·σ_0·ε, s = p_L/p",
            "F_R = μ·K·σ_0·π·d·(1 − ε)/κ, M_R = F_R·d/2",
            "v = π·d·n, P_R = F_R·v, F_b = F_0/z",
        ),
        assumptions=(
            "The packing fills the box and the ratio of radial to axial stress is the same everywhere.",
            "Friction on both walls works against the pressing of the gland.",
        ),
        limitations=(
            "On a turning shaft the packing has to leak a little to stay cool; a tight gland burns it.",
            "Packing relaxes with time and heat. Tighten it again after the first hours.",
            "Emission limits of valves need tests; this only shows the forces.",
        ),
        sources=(STUFFING,),
        related=("mechanical/M-8208", "mechanical/M-3404", "mechanical/M-6404"),
        formula=_formula,
    )
)
