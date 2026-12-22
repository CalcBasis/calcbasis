"""mechanical/M-2414 — taper ring pairs that lock a hub on a plain shaft."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._press_fit import friction
from ._strength import optional

CALC_ID = "mechanical/M-2414"
RINGS = Source(
    title="Row of taper ring pairs pressed together",
    license_status="own_derivation",
    note="Equilibrium of both rings of a pair with friction on all faces: an axial force F gives the radial force N = F/[μ + tan(β + ρ)], tan ρ = μ, "
    "and the pair hands on only the force F·[tan(β + ρ) − μ]/[tan(β + ρ) + μ] to the next one. Hub: thick-walled cylinder under p_h.",
)


def _formula(v, ctx):
    d, bore, width, mu = v["shaft_diameter"], v["hub_bore"], v["ring_width"], v["friction"]
    if bore <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hub bore is not larger than the shaft.",
            hint="The rings sit between shaft_diameter and hub_bore.",
        )
    count = whole(CALC_ID, v["ring_pairs"], "the number of ring pairs", 1)
    wedge = math.tan(math.radians(v["cone_angle"]) + math.atan(mu))
    if not 0.0 < wedge < 1e6:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: cone angle and friction together reach 90 degrees.",
            hint="Rings have cone angles of about 17 degrees.",
        )
    if wedge <= mu:
        raise CalcError("out_of_scope", f"{CALC_ID}: the rings hand on no force.", hint="Give a cone angle above zero.")
    pass_on = (wedge - mu) / (wedge + mu)
    clamp, idle = v["clamping_force"] * 1e3, v["clearance_force"] * 1e3
    if clamp <= idle:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the clamping force only closes the clearance of the rings.",
            hint="Raise clamping_force above clearance_force.",
        )
    net = clamp - idle
    parts = [pass_on**k for k in range(count)]
    total = sum(parts)
    first = net / (mu + wedge)
    grip = mu * first * total
    torque = grip * d / 2.0
    p_shaft = first / (math.pi * d * width)
    p_hub = first / (math.pi * bore * width)
    out = {
        "torque_capacity": torque / 1e3,
        "axial_capacity": grip / 1e3,
        "shaft_pressure": p_shaft,
        "hub_pressure": p_hub,
        "pass_on_ratio": pass_on,
        "ring_factor": total,
        "last_pressure": p_shaft * parts[-1],
        "releases": 1.0 if v["cone_angle"] > 2.0 * math.degrees(math.atan(mu)) else 0.0,
    }
    if v["torque"] is not None or v["axial_load"] is not None:
        need_grip = math.hypot((v["torque"] or 0.0) * 1e3 / (d / 2.0), (v["axial_load"] or 0.0) * 1e3)
        out["safety"] = grip / need_grip
        out["required_force"] = (idle + need_grip * (mu + wedge) / (mu * total)) / 1e3
        if out["safety"] < 1.0:
            ctx.warn("slips", "The rings slip under this load. Clamp harder or add ring pairs.")
    if v["hub_diameter"] is not None:
        big = v["hub_diameter"]
        if big <= bore:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the hub is not larger than its bore.",
                hint="Give the outside diameter of the hub as hub_diameter.",
            )
        ratio = (big**2 + bore**2) / (big**2 - bore**2)
        hoop = p_hub * ratio
        out["hub_hoop_stress"] = hoop
        out["hub_equivalent_stress"] = math.sqrt(hoop**2 + p_hub**2 + hoop * p_hub)
        if v["hub_yield"] is not None and out["hub_equivalent_stress"] > v["hub_yield"]:
            ctx.warn("hub_yields", "The hub yields at its bore beside the first ring. Take a thicker hub.")
    if count > 4:
        ctx.warn("many_rings", "Rings behind the fourth pair add little. Clamp from both sides or take larger rings.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Taper ring locking elements: torque and hub stress",
        version="1.0.0",
        summary="Torque and axial force that pairs of taper rings between a plain shaft and a hub transmit at a given clamping force, the share "
        "of each pair, the pressures and the stress in the hub.",
        keywords=(
            "locking element",
            "taper ring",
            "ring feather",
            "keyless hub connection",
            "cone clamping element",
            "friction connection shaft hub",
            "胀紧套",
            "锥环",
            "胀套",
            "无键连接",
            "涨紧环传扭",
            "弹性环连接",
        ),
        inputs=(
            positive("shaft_diameter", "Diameter of the shaft.", "mm", "d"),
            positive("hub_bore", "Bore of the hub, equal to the outside of the rings.", "mm", "D"),
            positive("ring_width", "Width over which a ring touches the shaft and the hub.", "mm", "l"),
            Param(
                "ring_pairs",
                "Number of ring pairs behind each other.",
                symbol="z",
                default=1.0,
                default_reason="one pair",
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param(
                "cone_angle",
                "Angle of the cone to the axis.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            friction("friction", "Friction coefficient on all faces.", "μ", required=True),
            positive("clamping_force", "Axial force of all clamping screws.", "kN", "F_V"),
            Param(
                "clearance_force",
                "Part of this force that is used up until the rings touch shaft and hub.",
                unit="kN",
                symbol="F_0",
                default=0.0,
                default_reason="slit rings",
                hard_min=0.0,
            ),
            optional("torque", "Torque to transmit.", "N*m", "T"),
            optional("axial_load", "Axial force to transmit.", "kN", "F_a"),
            optional("hub_diameter", "Outside diameter of the hub.", "mm", "D_a"),
            optional("hub_yield", "Yield strength of the hub.", "MPa", "R_e"),
        ),
        outputs=(
            Output("torque_capacity", "Torque at which the rings slip on the shaft.", "N*m", "T_R"),
            Output("axial_capacity", "Axial force at which they slip.", "kN", "F_R"),
            Output("safety", "Capacity over the load of torque and axial force together.", "1", "S"),
            Output("required_force", "Clamping force at which the load just holds.", "kN", "F_req"),
            Output("shaft_pressure", "Pressure of the first pair on the shaft.", "MPa", "p"),
            Output("hub_pressure", "Pressure of the first pair in the hub.", "MPa", "p_h"),
            Output("last_pressure", "Pressure of the last pair on the shaft.", "MPa", "p_z"),
            Output("pass_on_ratio", "Share of the axial force that a pair hands on.", "1", "q"),
            Output("ring_factor", "Torque of all pairs over that of the first pair.", "1", "f_z"),
            Output("hub_hoop_stress", "Hoop stress in the bore of the hub.", "MPa", "σ_t"),
            Output("hub_equivalent_stress", "Equivalent stress in the bore of the hub (von Mises).", "MPa", "σ_v"),
            Output(
                "releases", "1: the rings let go by themselves when the screws are loosened. 0: they lock.", "1", "r"
            ),
        ),
        formulas=(
            "w = tan(β + arctan μ), q = (w − μ)/(w + μ), f_z = Σ q^k, k = 0 … z − 1",
            "N = (F_V − F_0)/(μ + w), F_R = μ·N·f_z, T_R = F_R·d/2",
            "p = N/(π·d·l), p_h = N/(π·D·l), p_z = p·q^(z − 1)",
            "F_e = √[(2·T/d)² + F_a²], S = F_R/F_e, F_req = F_0 + F_e·(μ + w)/(μ·f_z)",
            "σ_t = p_h·(D_a² + D²)/(D_a² − D²), σ_v = √(σ_t² + σ_t·p_h + p_h²)",
            "r = 1 if β > 2·arctan μ",
        ),
        assumptions=(
            "The rings are clamped from one side and are thin enough to follow shaft and hub.",
            "The friction is the same on the cones, the shaft and the hub.",
        ),
        limitations=(
            "Complete locking assemblies with their own screws are rated by their makers.",
            "Holes for screws near the bore weaken the hub.",
        ),
        sources=(RINGS,),
        related=("mechanical/M-2401", "mechanical/M-2413", "mechanical/M-7003"),
        formula=_formula,
    )
)
