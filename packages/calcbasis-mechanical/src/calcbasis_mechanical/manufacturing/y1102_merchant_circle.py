"""mechanical/Y-1102 — friction and shear forces from measured cutting forces (Merchant's circle)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_CIRCLE, NPTEL_FORCES, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-1102"


def _formula(v, ctx):
    fc, thrust = v["cutting_force"], v["thrust_force"]
    parts = ("feed_force", "passive_force")
    if thrust is None:
        need(CALC_ID, v, parts, "the thrust force")
        thrust = math.hypot(v["feed_force"], v["passive_force"])
    else:
        reject_unused(CALC_ID, v, parts, "a cut with thrust_force given")
    rake, zeta = math.radians(v["rake_angle"]), v["compression"]
    s, c = math.sin(rake), math.cos(rake)
    if zeta <= s:
        raise scope_error(CALC_ID, "the chip is too thin for this rake angle.", "Check compression.")
    friction, normal = fc * s + thrust * c, fc * c - thrust * s
    phi = math.atan2(c, zeta - s)
    shear = fc * math.cos(phi) - thrust * math.sin(phi)
    if normal <= 0.0 or friction < 0.0 or shear <= 0.0:
        raise scope_error(
            CALC_ID,
            "these forces and this chip do not fit one shear plane.",
            "Check the signs of the forces, the rake angle and the chip thickness.",
        )
    across = fc * math.sin(phi) + thrust * math.cos(phi)
    out = {
        "thrust_force": thrust,
        "resultant": math.hypot(fc, thrust),
        "friction_force": friction,
        "rake_normal_force": normal,
        "friction_coefficient": friction / normal,
        "friction_angle": math.degrees(math.atan2(friction, normal)),
        "shear_angle": math.degrees(phi),
        "shear_force": shear,
        "shear_normal_force": across,
        "friction_share": friction / (zeta * fc),
    }
    size = [v["uncut_thickness"], v["cut_width"]]
    if None not in size:
        area = size[0] * size[1]
        out["shear_stress"] = shear * math.sin(phi) / area
        out["normal_stress"] = across * math.sin(phi) / area
        out["specific_force"] = fc / area
    elif size != [None, None]:
        need(CALC_ID, v, ("uncut_thickness", "cut_width"), "the stress")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Friction and shear forces from measured cutting forces (Merchant's circle)",
        version="1.0.0",
        summary="Resolves the measured cutting and thrust force of a cut into friction and normal force on the rake face and shear and normal force on the shear plane, with friction coefficient, shear strength and the shares of the energy.",
        keywords=(
            "Merchant's circle",
            "friction coefficient in cutting",
            "shear force",
            "dynamometer",
            "thrust force",
            "麦钱特圆",
            "切削摩擦系数",
            "剪切力",
            "测力仪",
            "切削力分解",
        ),
        inputs=(
            Param(
                "cutting_force",
                "Force in the direction of the cutting speed.",
                unit="N",
                symbol="F_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thrust_force",
                "Force square to the cutting speed and to the edge. Give this or both feed_force and passive_force.",
                unit="N",
                symbol="F_t",
                required=False,
            ),
            Param("feed_force", "Force along the feed.", unit="N", symbol="F_f", required=False),
            Param(
                "passive_force", "Force square to the feed, away from the work.", unit="N", symbol="F_p", required=False
            ),
            Param(
                "rake_angle",
                "Rake angle; negative for a negative rake.",
                unit="deg",
                symbol="γ",
                hard_max=45.0,
                hard_min=-45.0,
            ),
            Param(
                "compression", "Chip thickness over uncut thickness.", symbol="ζ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "uncut_thickness",
                "Uncut chip thickness, for the stresses.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cut_width",
                "Width of cut along the edge, for the stresses.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("thrust_force", "Force square to the cutting speed.", "N", "F_t"),
            Output("resultant", "Resultant force.", "N", "R"),
            Output("friction_force", "Friction force along the rake face.", "N", "F"),
            Output("rake_normal_force", "Force square to the rake face.", "N", "N"),
            Output("friction_coefficient", "Apparent friction coefficient.", "1", "μ"),
            Output("friction_angle", "Friction angle.", "deg", "β"),
            Output("shear_angle", "Shear angle.", "deg", "φ"),
            Output("shear_force", "Force along the shear plane.", "N", "F_s"),
            Output("shear_normal_force", "Force square to the shear plane.", "N", "F_n"),
            Output("shear_stress", "Shear stress in the shear plane.", "MPa", "τ_s"),
            Output("normal_stress", "Normal stress on the shear plane.", "MPa", "σ_s"),
            Output("friction_share", "Share of the cutting power that goes into friction.", "1", "s_f"),
            Output(
                "specific_force",
                "Cutting force over the area of cut, which is also the energy per volume.",
                "MPa",
                "k_c",
            ),
        ),
        formulas=(
            "F_t = √(F_f² + F_p²)",
            "F = F_c·sin γ + F_t·cos γ, N = F_c·cos γ − F_t·sin γ",
            "μ = tan β = F/N",
            "tan φ = cos γ/(ζ − sin γ)",
            "F_s = F_c·cos φ − F_t·sin φ, F_n = F_c·sin φ + F_t·cos φ",
            "τ_s = F_s·sin φ/(b·h), σ_s = F_n·sin φ/(b·h)",
            "s_f = F/(ζ·F_c), k_c = F_c/(b·h)",
        ),
        assumptions=(
            "The chip flows square to the edge, and shear takes place in one thin plane.",
            "The force on the rounded edge and on the flank is counted as part of the chip forces.",
        ),
        limitations=(
            "With an inclined edge the chip flows sideways and the plane picture no longer holds.",
            "With a very thin chip the force on the edge is a large part and the friction coefficient comes out too high.",
        ),
        sources=(
            NPTEL_CIRCLE,
            NPTEL_FORCES,
        ),
        related=(
            "mechanical/Y-1101",
            "mechanical/Y-1103",
            "mechanical/Y-1302",
        ),
        formula=_formula,
    )
)
