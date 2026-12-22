"""mechanical/M-4505 — strength of straight bevel gears by the equivalent spur gear."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._bevel_worm import BEVEL, CONES, bevel
from ._contact import HERTZ, MATERIAL, effective_modulus
from ._drive import positive
from ._gear import PRESSURE
from ._strength import optional
from .m4202_tooth_bending import LEWIS
from .m4204_gear_sizing import form_factor

CALC_ID = "mechanical/M-4505"
BACK_CONE = Source(
    title="Bevel gear pair as an equivalent spur gear pair (Tredgold)",
    license_status="own_derivation",
    note="Seen along the teeth at the middle of the face width, the teeth mesh like those of two spur gears whose radii are the lengths "
    "of the back cones, d_m/(2·cos δ).",
)


def _formula(v, ctx):
    g = bevel(CALC_ID, v, ctx)
    alpha, m = math.radians(v["pressure_angle"]), v["module"] * g.mean
    mean = g.d1 * g.mean
    force = 2e3 * v["torque"] / mean
    virtual = g.z1 / math.cos(g.delta_1), g.z2 / math.cos(g.delta_2)
    if min(virtual) < 8.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: an equivalent gear with {min(virtual):.3g} teeth is outside the range of the form factor.",
            hint="Take more teeth.",
        )
    radii = [m * z * math.sin(alpha) / 2.0 for z in virtual]
    radius = radii[0] * radii[1] / (radii[0] + radii[1])
    line = force * v["load_factor"] / (g.width * math.cos(alpha))
    pressure = math.sqrt(line * effective_modulus(v) / (2.0 * math.pi * radius))
    stresses = [force * v["load_factor"] * form_factor(CALC_ID, alpha, z) / (g.width * m) for z in virtual]
    out = {
        "contact_pressure": pressure,
        "bending_stress_1": stresses[0],
        "bending_stress_2": stresses[1],
        "tangential_force": force,
        "mean_module": m,
        "mean_diameter": mean,
        "virtual_teeth_1": virtual[0],
        "virtual_teeth_2": virtual[1],
        "virtual_ratio": virtual[1] / virtual[0],
        "cone_distance": g.cone,
    }
    torques = []
    if v["allowable_pressure"] is not None:
        torques.append(v["torque"] * (v["allowable_pressure"] / pressure) ** 2)
        out["contact_torque"] = torques[-1]
    if v["allowable_stress"] is not None:
        torques.append(v["torque"] * v["allowable_stress"] / max(stresses))
        out["bending_torque"] = torques[-1]
    if torques:
        out["utilization"] = 100.0 * v["torque"] / min(torques)
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The torque is above the allowable one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bevel gear strength by the equivalent spur gear",
        version="1.0.0",
        summary="Contact pressure and tooth bending stress of straight bevel gears, calculated on the spur gear pair that replaces them.",
        keywords=(
            "bevel gear strength",
            "bevel gear contact stress",
            "bevel gear bending stress",
            "Tredgold approximation",
            "equivalent spur gear bevel",
            "virtual teeth bevel",
            "锥齿轮强度",
            "锥齿轮接触强度",
            "锥齿轮弯曲强度",
            "当量齿轮",
            "当量齿数",
        ),
        inputs=(
            *BEVEL,
            PRESSURE,
            positive("torque", "Torque of the pinion.", "N*m", "T_1"),
            positive(
                "load_factor",
                "Factor for shocks, speed and uneven load along the tooth.",
                None,
                "K",
                required=False,
                default=1.0,
                default_reason="static, evenly spread load",
            ),
            *MATERIAL,
            optional("allowable_pressure", "Allowable contact pressure of the softer gear.", "MPa", "p_lim"),
            optional("allowable_stress", "Allowable nominal bending stress of the teeth.", "MPa", "σ_zul"),
        ),
        outputs=(
            Output("contact_pressure", "Contact pressure at the pitch point, middle of the face width.", "MPa", "σ_H"),
            Output("bending_stress_1", "Nominal bending stress of the pinion teeth.", "MPa", "σ_b1"),
            Output("bending_stress_2", "Nominal bending stress of the gear teeth.", "MPa", "σ_b2"),
            Output("contact_torque", "Torque of the pinion at the allowable pressure.", "N*m", "T_H"),
            Output("bending_torque", "Torque of the pinion at the allowable bending stress.", "N*m", "T_F"),
            Output("utilization", "Torque over the smaller allowable torque.", "percent", "U"),
            Output("tangential_force", "Tangential force at the mean diameter.", "N", "F_t"),
            Output("mean_module", "Module in the middle of the face width.", "mm", "m_m"),
            Output("mean_diameter", "Mean pitch diameter of the pinion.", "mm", "d_m1"),
            Output("virtual_teeth_1", "Teeth of the equivalent pinion.", "1", "z_v1"),
            Output("virtual_teeth_2", "Teeth of the equivalent gear.", "1", "z_v2"),
            Output("virtual_ratio", "Ratio of the equivalent pair.", "1", "u_v"),
            Output("cone_distance", "Outer cone distance.", "mm", "R_e"),
        ),
        formulas=(
            "tan δ_1 = sin Σ/(z_2/z_1 + cos Σ), δ_2 = Σ − δ_1, R_e = m_e·z_1/(2·sin δ_1)",
            "m_m = m_e·(1 − b/(2·R_e)), d_m1 = m_m·z_1, F_t = 2·T_1/d_m1",
            "z_vi = z_i/cos δ_i, u_v = z_v2/z_v1, ρ_i = m_m·z_vi·sin α/2, ρ = ρ_1·ρ_2/(ρ_1 + ρ_2)",
            "E' = 2/[(1 − ν_1²)/E_1 + (1 − ν_2²)/E_2], σ_H = √(F_t·K·E'/(2·π·b·ρ·cos α))",
            "σ_bi = F_t·K·Y_F(z_vi)/(b·m_m), Y_F: Lewis form factor, load at the tip",
            "T_H = T_1·(p_lim/σ_H)², T_F = T_1·σ_zul/max(σ_b1, σ_b2)",
        ),
        assumptions=(
            "Straight teeth without profile shift, with the proportions of the standard basic rack (1, 1.25 and 0.38 modules, the last one less at large pressure angles).",
            "The load is spread evenly over the face width and acts with the size of the teeth in its middle. One pair of teeth carries it.",
            "Body 1 is the pinion and body 2 the gear.",
        ),
        limitations=(
            "Bevel gears are often mounted overhung; the load then moves to one end of the teeth. Cover this with the load factor.",
            "Spiral bevel and hypoid gears are not covered.",
            "This is a first check. Gears that matter are rated by ISO 10300 or AGMA 2003.",
        ),
        sources=(BACK_CONE, CONES, HERTZ, LEWIS),
        related=("mechanical/M-4501", "mechanical/M-4504", "mechanical/M-4202", "mechanical/M-4203"),
        formula=_formula,
    )
)
