"""mechanical/M-4203 — Hertz contact pressure of gear teeth at the pitch point."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._contact import ALLOWABLE_PRESSURE, HERTZ, MATERIAL, effective_modulus
from ._drive import positive
from ._gear import HELIX, INVOLUTE, MODULE, PRESSURE, gear
from ._strength import optional

CALC_ID = "mechanical/M-4203"


def _formula(v, ctx):
    data = {**v, "none": 0.0}
    first, second = gear(CALC_ID, data, "teeth_1", "none"), gear(CALC_ID, data, "teeth_2", "none")
    internal = v["gear_type"] == "internal"
    if internal and second.z <= first.z:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ring gear needs more teeth than the pinion.",
            hint="teeth_2 belongs to the ring gear.",
        )
    sign = -1.0 if internal else 1.0
    reference = (second.d + sign * first.d) / 2.0
    centre = v["centre_distance"] or reference
    base = (second.d_b + sign * first.d_b) / 2.0
    if centre <= base:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: at a centre distance of {centre:g} mm the base circles leave no line of action.",
            hint=f"The centre distance has to be more than {base:.6g} mm; without profile shift it is {reference:.6g} mm.",
        )
    angle = math.acos(base / centre)
    radii = first.d_b * math.tan(angle) / 2.0, second.d_b * math.tan(angle) / 2.0
    radius = radii[0] * radii[1] / (radii[1] + sign * radii[0]) / math.cos(first.beta_b)
    line = 2e3 * v["torque"] * v["load_factor"] / (first.d_b * v["face_width"])
    modulus = effective_modulus(v)
    pressure = math.sqrt(line * modulus / (2.0 * math.pi * radius))
    out = {
        "contact_pressure": pressure,
        "line_load": line,
        "relative_radius": radius,
        "contact_half_width": math.sqrt(8.0 * line * radius / (math.pi * modulus)),
        "gear_ratio": second.z / first.z,
        "working_pressure_angle": math.degrees(angle),
        "pitch_diameter": first.d_b / math.cos(angle),
        "tangential_force": 2e3 * v["torque"] / (first.d_b / math.cos(angle)),
        "centre_distance_result": centre,
    }
    limit = v["allowable_pressure"]
    if limit is not None:
        out["utilization"] = pressure / limit
        out["allowable_torque"] = v["torque"] / out["utilization"] ** 2
        out["required_width"] = v["face_width"] * out["utilization"] ** 2
        if pressure > limit * (1.0 + 1e-9):
            ctx.warn("overloaded", "The contact pressure is above the allowable pressure. The flanks will pit.")
    if first.z * math.sin(first.alpha_t) ** 2 < 2.0 / math.cos(first.beta) * 0.75:
        ctx.warn(
            "few_teeth",
            "With so few teeth on the pinion the pressure near its foot is clearly higher than at the pitch point.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gear tooth contact pressure at the pitch point",
        version="1.0.0",
        summary="Hertz pressure between the flanks of spur and helical gears, external or internal, with the torque and the face width "
        "for an allowable pressure.",
        keywords=(
            "gear contact stress",
            "tooth flank pressure",
            "Hertz pressure gear",
            "pitting check",
            "gear surface strength",
            "pitch point pressure",
            "齿面接触应力",
            "齿轮接触强度",
            "点蚀",
            "节点接触应力",
            "赫兹应力 齿轮",
        ),
        inputs=(
            MODULE,
            positive("teeth_1", "Number of teeth of the pinion.", None, "z_1"),
            positive("teeth_2", "Number of teeth of the gear or the ring gear.", None, "z_2"),
            Param(
                "gear_type",
                "external: two gears with outside teeth; internal: pinion in a ring gear.",
                kind="choice",
                choices=("external", "internal"),
                default="external",
                default_reason="usual gear pair",
            ),
            HELIX,
            PRESSURE,
            optional("centre_distance", "Centre distance, if it differs because of profile shift.", "mm", "a_w"),
            positive("face_width", "Width of the teeth in mesh.", "mm", "b"),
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
            ALLOWABLE_PRESSURE,
        ),
        outputs=(
            Output("contact_pressure", "Largest Hertz pressure at the pitch point.", "MPa", "σ_H"),
            Output("utilization", "Pressure over allowable pressure.", "1", "u_H"),
            Output("allowable_torque", "Torque of the pinion at the allowable pressure.", "N*m", "T_zul"),
            Output("required_width", "Face width for the allowable pressure.", "mm", "b_req"),
            Output("tangential_force", "Tangential force on the pitch circle.", "N", "F_t"),
            Output("line_load", "Load per length of contact, with the load factor.", "N/mm", "w"),
            Output("relative_radius", "Relative radius of curvature in the normal section.", "mm", "ρ_n"),
            Output("contact_half_width", "Half width of the contact strip.", "mm", "b_H"),
            Output("gear_ratio", "Teeth of the gear over teeth of the pinion.", "1", "u"),
            Output("working_pressure_angle", "Transverse working pressure angle.", "deg", "α_wt"),
            Output("pitch_diameter", "Pitch diameter of the pinion.", "mm", "d_w1"),
            Output("centre_distance_result", "Centre distance.", "mm", "a"),
        ),
        formulas=(
            "a = m_n·(z_2 ± z_1)/(2·cos β) or a_w, cos α_wt = (d_b2 ± d_b1)/(2·a)",
            "ρ_1 = d_b1·tan α_wt/2, ρ_2 = d_b2·tan α_wt/2, ρ_n = ρ_1·ρ_2/((ρ_2 ± ρ_1)·cos β_b)",
            "w = 2·T_1·K/(d_b1·b), F_t = 2·T_1/d_w1, d_w1 = d_b1/cos α_wt",
            "1/E_r = (1 − ν_1²)/E_1 + (1 − ν_2²)/E_2",
            "σ_H = √(w·E_r/(π·ρ_n)), b_H = 2·√(w·ρ_n/(π·E_r))",
            "T_zul = T_1·(p_lim/σ_H)², b_req = b·(σ_H/p_lim)²",
        ),
        assumptions=(
            "The upper sign is for external, the lower one for internal gears.",
            "One pair of teeth carries the load, evenly over the face width. The overlap of helical gears is left out, on the safe side.",
            "Body 1 is the pinion and body 2 the gear.",
        ),
        limitations=(
            "The pressure is taken at the pitch point; on a small pinion it is higher below it.",
            "Lubrication, roughness and hardness enter only through the allowable pressure.",
            "This is a first check. Gears that matter are rated by ISO 6336 or AGMA 2001.",
        ),
        sources=(HERTZ, INVOLUTE),
        related=("mechanical/M-4202", "mechanical/M-4201", "mechanical/M-1402", "mechanical/M-1404"),
        formula=_formula,
    )
)
