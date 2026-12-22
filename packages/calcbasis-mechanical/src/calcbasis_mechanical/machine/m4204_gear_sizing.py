"""mechanical/M-4204 — first size of a spur gear pair from contact and bending."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._contact import HERTZ, MATERIAL, effective_modulus
from ._drive import positive, whole
from ._gear import INVOLUTE, PRESSURE
from ._strength import optional
from .m4202_tooth_bending import LEWIS, _Outline, weakest

CALC_ID = "mechanical/M-4204"


def form_factor(calc_id: str, alpha: float, teeth: float) -> float:
    """Lewis stress times b·m/F_t of an unshifted tooth cut by the standard rack, with the whole load at its tip."""
    # 0.38 modules, or a fully rounded tip of the rack where that is less
    rounding = (math.pi / 4.0 - 1.25 * math.tan(alpha)) / (1.0 / math.cos(alpha) - math.tan(alpha))
    if rounding <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: with a pressure angle of {math.degrees(alpha):.3g}° a tool with the dedendum 1.25·m comes to a point.",
            hint="Take a pressure angle of 32° or less.",
        )
    rack = {
        "pressure_angle": math.degrees(alpha),
        "profile_shift": 0.0,
        "dedendum_coefficient": 1.25,
        "root_radius_coefficient": min(0.38, rounding * (1.0 - 1e-12)),
    }
    tooth = _Outline(rack, teeth, calc_id)
    tip = tooth.r + 1.0
    if tip <= tooth.base or tooth.flank(tip)[0] <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: with this pressure angle a tooth of full height comes to a point.",
            hint="Take a smaller pressure angle or more teeth.",
        )
    chord, lever, angle = weakest(tooth, math.sqrt((tip / tooth.base) ** 2 - 1.0))
    return 6.0 * lever / chord**2 * math.cos(angle) / math.cos(alpha)


def _formula(v, ctx):
    z1 = whole(CALC_ID, v["teeth_1"], "the number of teeth of the pinion", 8)
    z2 = whole(CALC_ID, v["teeth_2"], "the number of teeth of the gear", 8)
    alpha, ratio, wide = math.radians(v["pressure_angle"]), z2 / z1, v["width_ratio"]
    load = 2e3 * v["torque"] * v["load_factor"]
    # with the module 1: line load/(relative radius) and nominal stress; both fall with the module cubed
    flank = load * effective_modulus(v) * (ratio + 1.0) / (ratio * math.pi * math.sin(alpha) * math.cos(alpha))
    square = flank / (wide * z1**3)
    least = min(z1, z2)
    root = load * form_factor(CALC_ID, alpha, least) / (wide * z1**2)
    contact = (square / v["allowable_pressure"] ** 2) ** (1.0 / 3.0)
    bending = (root / v["allowable_stress"]) ** (1.0 / 3.0)
    needed = max(contact, bending)
    module = v["module"] or needed
    out = {
        "required_module": needed,
        "module_contact": contact,
        "module_bending": bending,
        "module_result": module,
        "pinion_diameter": module * z1,
        "gear_diameter": module * z2,
        "centre_distance": module * (z1 + z2) / 2.0,
        "face_width": wide * module * z1,
        "contact_pressure": math.sqrt(square / module**3),
        "bending_stress": root / module**3,
        "tangential_force": 2e3 * v["torque"] / (module * z1),
        "width_to_module": wide * z1,
        "gear_ratio": ratio,
    }
    if module < needed * (1.0 - 1e-9):
        ctx.warn("module_small", "The chosen module is below the required one.")
    if least * math.sin(alpha) ** 2 < 2.0 * (1.0 - 1e-9):
        ctx.warn(
            "undercut", "The smaller gear is undercut without profile shift. Take more teeth or shift the profile."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Preliminary sizing of a spur gear pair",
        version="1.0.0",
        summary="Module, centre distance and face width of a spur gear pair for a torque, from contact pressure and tooth bending.",
        keywords=(
            "gear preliminary design",
            "estimate gear module",
            "gear sizing from torque",
            "centre distance estimate",
            "gear pair first size",
            "module selection gear",
            "齿轮初步设计",
            "估算模数",
            "估算中心距",
            "按接触强度设计",
            "按弯曲强度设计",
        ),
        inputs=(
            positive("torque", "Torque of the pinion.", "N*m", "T_1"),
            positive("teeth_1", "Number of teeth of the pinion.", None, "z_1"),
            positive("teeth_2", "Number of teeth of the gear.", None, "z_2"),
            positive("width_ratio", "Face width over reference diameter of the pinion.", None, "φ_d", hard_max=3.0),
            positive(
                "load_factor",
                "Factor for shocks, speed and uneven load along the tooth.",
                None,
                "K",
                required=False,
                default=1.0,
                default_reason="static, evenly spread load",
            ),
            positive("allowable_pressure", "Allowable contact pressure of the softer gear.", "MPa", "p_lim"),
            positive("allowable_stress", "Allowable nominal bending stress of the teeth.", "MPa", "σ_zul"),
            PRESSURE,
            *MATERIAL,
            optional("module", "Module that you choose, to see its stresses.", "mm", "m"),
        ),
        outputs=(
            Output("required_module", "Smallest module.", "mm", "m_req"),
            Output("module_contact", "Module for the contact pressure.", "mm", "m_H"),
            Output("module_bending", "Module for the bending of the teeth.", "mm", "m_F"),
            Output("module_result", "Module of the sizes below.", "mm", "m_1"),
            Output("centre_distance", "Centre distance.", "mm", "a"),
            Output("pinion_diameter", "Reference diameter of the pinion.", "mm", "d_1"),
            Output("gear_diameter", "Reference diameter of the gear.", "mm", "d_2"),
            Output("face_width", "Face width.", "mm", "b"),
            Output("contact_pressure", "Contact pressure at the pitch point.", "MPa", "σ_H"),
            Output("bending_stress", "Nominal bending stress of the weaker tooth.", "MPa", "σ_b"),
            Output("tangential_force", "Tangential force.", "N", "F_t"),
            Output("width_to_module", "Face width over module.", "1", "φ_m"),
            Output("gear_ratio", "Gear ratio.", "1", "u"),
        ),
        formulas=(
            "u = z_2/z_1, E' = 2/[(1 − ν_1²)/E_1 + (1 − ν_2²)/E_2]",
            "m_H³ = 2·T_1·K·E'·(u + 1)/(π·u·sin α·cos α·φ_d·z_1³·p_lim²)",
            "m_F³ = 2·T_1·K·Y_F/(φ_d·z_1²·σ_zul), Y_F: Lewis form factor, load at the tip",
            "m_req = max(m_H, m_F), b = φ_d·m·z_1, a = m·(z_1 + z_2)/2",
            "σ_H = p_lim·(m_H/m)^(3/2), σ_b = σ_zul·(m_F/m)³, F_t = 2·T_1/(m·z_1)",
        ),
        assumptions=(
            "External spur gears without profile shift, standard basic rack (addendum 1, dedendum 1.25, tip rounding of the tool 0.38 modules or, at large pressure angles, the largest that fits).",
            "One pair of teeth carries the load. Both gears have the same allowable bending stress.",
            "Body 1 is the pinion and body 2 the gear.",
        ),
        limitations=(
            "For a first size only. Round the module up to a standard one and check with mechanical/M-4202 and mechanical/M-4203.",
            "Notch stress, life, speed and lubrication enter only through the load factor and the allowable values.",
            "Gears that matter are rated by ISO 6336 or AGMA 2001.",
        ),
        sources=(HERTZ, LEWIS, INVOLUTE),
        related=("mechanical/M-4202", "mechanical/M-4203", "mechanical/M-4005"),
        formula=_formula,
    )
)
