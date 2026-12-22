"""mechanical/M-8108 — ratchet and pawl: tooth force, engagement, line load and root stress."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-8108"

RATCHET = Source(
    title="Forces between ratchet wheel and pawl",
    license_status="own_derivation",
    note="Moment balance of the wheel, force on a tooth flank with Coulomb friction, and the tooth taken as a short cantilever "
    "loaded at its tip.",
)


def _formula(v, ctx):
    diameter, teeth, mu = v["tip_diameter"], int(v["teeth"]), v["friction_coefficient"]
    gamma = math.radians(v["flank_angle"])
    pawls = int(v["pawls_sharing"])
    force = 2000.0 * v["torque"] / diameter / pawls
    pitch = 360.0 / teeth
    pull = force * (math.tan(gamma) - mu) / (1.0 + mu * math.tan(gamma))
    result = {
        "tooth_force": force,
        "normal_force": force / math.cos(gamma),
        "pitch": math.pi * diameter / teeth,
        "pitch_angle": pitch,
        "largest_free_angle": pitch / int(v["staggered_pawls"]),
        "friction_angle": math.degrees(math.atan(mu)),
        "pull_in_force": 0.0 if abs(pull) < 1e-12 * force else pull,
    }
    if pull < 0.0:
        ctx.warn(
            "pawl_pushed_out",
            f"The flank angle of {v['flank_angle']:g}° is below the friction angle of {result['friction_angle']:.3g}°. The load does "
            "not pull the pawl in; a pawl that is not fully seated can slip off.",
        )
    if v["width"] is not None:
        line = force / v["width"]
        result["line_load"] = line
        if v["allowable_line_load"] is not None:
            result["required_width"] = force / v["allowable_line_load"]
            if line > v["allowable_line_load"]:
                ctx.warn("line_load_too_high", f"The line load of {line:.4g} N/mm exceeds the allowable value.")
    elif v["allowable_line_load"] is not None:
        result["required_width"] = force / v["allowable_line_load"]
    if v["root_thickness"] is not None:
        if v["width"] is None or v["tooth_height"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the stress at the root of the tooth needs width and tooth_height.",
                hint="Give width and tooth_height, or leave out root_thickness.",
            )
        result["root_bending_stress"] = 6.0 * force * v["tooth_height"] / (v["width"] * v["root_thickness"] ** 2)
        result["root_shear_stress"] = force / (v["width"] * v["root_thickness"])
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ratchet and pawl",
        version="1.0.0",
        summary=(
            "Tooth force, force that pulls the pawl in, free angle before the ratchet holds, line load and stress at the tooth root."
        ),
        keywords=(
            "ratchet",
            "pawl",
            "backstop",
            "ratchet wheel",
            "棘轮",
            "棘爪",
            "棘轮机构",
            "防逆转",
        ),
        inputs=(
            positive("torque", "Torque that the ratchet holds, with the shock factor.", "N*m", "T"),
            positive("tip_diameter", "Outer diameter of the ratchet wheel.", "mm", "D"),
            Param("teeth", "Number of teeth.", symbol="z", whole=True, hard_min=3, hard_max=1000),
            Param(
                "flank_angle",
                "Angle of the loaded flank from the radius to the tip, positive where the flank is undercut.",
                unit="deg",
                symbol="γ",
                hard_min=-45.0,
                hard_max=45.0,
            ),
            Param(
                "friction_coefficient",
                "Friction coefficient between pawl and tooth.",
                symbol="μ",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "pawls_sharing",
                "Number of pawls that carry the load at the same time.",
                symbol="k",
                default=1,
                default_reason="one pawl carries the load",
                whole=True,
                hard_min=1,
                hard_max=20,
            ),
            Param(
                "staggered_pawls",
                "Number of pawls that are shifted by a part of the pitch, so that one of them drops in earlier.",
                symbol="m",
                default=1,
                default_reason="no staggered pawls",
                whole=True,
                hard_min=1,
                hard_max=20,
            ),
            positive("width", "Width of the tooth.", "mm", "b", required=False),
            positive("tooth_height", "Height of the tooth, from the root to the force.", "mm", "h", required=False),
            positive("root_thickness", "Thickness of the tooth at its root.", "mm", "s", required=False),
            positive(
                "allowable_line_load", "Allowable force per width of the tooth edge.", "N/mm", "q_zul", required=False
            ),
        ),
        outputs=(
            Output("tooth_force", "Force on one tooth, along the circle.", "N", "F_t"),
            Output("normal_force", "Force square to the flank, without friction.", "N", "N"),
            Output("pull_in_force", "Radial force that pulls the pawl in; negative pushes it out.", "N", "F_r"),
            Output("friction_angle", "Friction angle; the flank angle has to be larger.", "deg", "ρ"),
            Output("pitch", "Pitch at the tip.", "mm", "p"),
            Output("pitch_angle", "Pitch angle.", "deg", "φ"),
            Output("largest_free_angle", "Largest angle that the wheel can turn back before it is held.", "deg", "φ_0"),
            Output("line_load", "Force per width of the tooth.", "N/mm", "q"),
            Output("required_width", "Width for the allowable line load.", "mm", "b_req"),
            Output("root_bending_stress", "Bending stress at the root of the tooth.", "MPa", "σ_b"),
            Output("root_shear_stress", "Mean shear stress there.", "MPa", "τ"),
        ),
        formulas=(
            "F_t = 2·T/(k·D), N = F_t/cos γ",
            "F_r = F_t·(tan γ − μ)/(1 + μ·tan γ) = F_t·tan(γ − ρ), ρ = arctan μ",
            "p = π·D/z, φ = 360°/z, φ_0 = φ/m",
            "q = F_t/b, b_req = F_t/q_zul",
            "σ_b = 6·F_t·h/(b·s²), τ = F_t/(b·s)",
        ),
        assumptions=("The pawl pushes at the tip of the tooth, along the tangent of the tip circle.",),
        limitations=(
            "The load often falls onto the pawl with a jolt after the free angle. The torque has to include this shock.",
            "The stress does not include the notch at the root. The pawl and its pin have to be checked too.",
        ),
        sources=(RATCHET,),
        related=("mechanical/M-8107", "mechanical/M-7307"),
        formula=_formula,
    )
)
