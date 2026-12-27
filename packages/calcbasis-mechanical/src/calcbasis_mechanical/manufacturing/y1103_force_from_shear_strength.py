"""mechanical/Y-1103 — cutting force estimated from the shear strength of the material."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MSU, NPTEL_FORCES, edge_angle, one_of, scope_error

CALC_ID = "mechanical/Y-1103"


def _formula(v, ctx):
    if one_of(CALC_ID, v, ("shear_strength", "brinell_hardness")) == "shear_strength":
        tau = v["shear_strength"]
    else:
        tau = 0.186 * 9.80665 * v["brinell_hardness"]
    rake = math.radians(v["rake_angle"])
    share = 0.5 if v["relation"] == "merchant" else 1.0
    if one_of(CALC_ID, v, ("friction_coefficient", "compression")) == "friction_coefficient":
        beta = math.atan(v["friction_coefficient"])
        phi = math.pi / 4.0 + share * (rake - beta)
    else:
        if v["compression"] <= math.sin(rake):
            raise scope_error(CALC_ID, "the chip is too thin for this rake angle.", "Check compression.")
        phi = math.atan2(math.cos(rake), v["compression"] - math.sin(rake))
        beta = rake + (math.pi / 4.0 - phi) / share
    if (
        phi <= 0.0
        or not 0.0 <= beta < math.pi / 2.0
        or phi + beta - rake >= math.pi / 2.0
        or abs(beta - rake) >= math.pi / 2.0
    ):
        raise scope_error(
            CALC_ID,
            "the relation gives no possible shear plane for these angles.",
            "Use the other relation, or check rake angle and friction or compression.",
        )
    area = v["depth_of_cut"] * v["feed_per_turn"]
    force = tau * area * math.cos(beta - rake) / (math.sin(phi) * math.cos(phi + beta - rake))
    thrust = force * math.tan(beta - rake)
    kappa = math.radians(v["edge_angle"])
    if thrust < 0.0:
        ctx.warn("tool_pulled_in", "The thrust is negative: a large rake angle pulls the tool into the work.")
    return {
        "shear_strength": tau,
        "shear_angle": math.degrees(phi),
        "friction_angle": math.degrees(beta),
        "cutting_force": force,
        "thrust_force": thrust,
        "feed_force": thrust * math.sin(kappa),
        "passive_force": thrust * math.cos(kappa),
        "specific_force": force / area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cutting force estimated from the shear strength of the material",
        version="1.0.1",
        summary="Cutting, feed and passive force of a cut from the shear strength or Brinell hardness of the material, with the shear angle after Merchant or Lee and Shaffer from the friction coefficient or from the chip thickness.",
        keywords=(
            "cutting force estimate",
            "Merchant equation",
            "Lee and Shaffer",
            "shear angle relation",
            "cutting force from hardness",
            "切削力估算",
            "剪切强度",
            "李谢弗",
            "剪切角公式",
            "布氏硬度",
        ),
        inputs=(
            Param("depth_of_cut", "Depth of cut.", unit="mm", symbol="a_p", hard_min=0.0, hard_min_exclusive=True),
            Param("feed_per_turn", "Feed per turn.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            edge_angle(required=False, default=90.0, default_reason="edge square to the feed"),
            Param(
                "rake_angle",
                "Rake angle; negative for a negative rake.",
                unit="deg",
                symbol="γ",
                hard_max=45.0,
                hard_min=-45.0,
            ),
            Param(
                "shear_strength",
                "Shear strength of the material in the cut. Give this or brinell_hardness.",
                unit="MPa",
                symbol="τ_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "brinell_hardness",
                "Brinell hardness in kgf/mm²; the shear strength is then taken as 0.186 times it.",
                symbol="HB",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=700.0,
            ),
            Param(
                "friction_coefficient",
                "Friction coefficient between chip and tool. Give this or compression.",
                symbol="μ",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "compression",
                "Chip thickness over uncut thickness, if a chip was measured.",
                symbol="ζ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "relation",
                "Relation of shear, friction and rake angle.",
                kind="choice",
                choices=("merchant", "lee_shaffer"),
            ),
        ),
        outputs=(
            Output("shear_strength", "Shear strength used.", "MPa", "τ_s"),
            Output("shear_angle", "Shear angle.", "deg", "φ"),
            Output("friction_angle", "Friction angle.", "deg", "β"),
            Output("cutting_force", "Force in the direction of the cutting speed.", "N", "F_c"),
            Output("thrust_force", "Force square to it; negative if the tool is pulled into the work.", "N", "F_t"),
            Output("feed_force", "Part of the thrust along the feed.", "N", "F_f"),
            Output("passive_force", "Part of the thrust square to the feed.", "N", "F_p"),
            Output("specific_force", "Cutting force over the area of cut.", "MPa", "k_c"),
        ),
        formulas=(
            "φ = 45° + (γ − β)/2 (Merchant)",
            "φ = 45° + γ − β (Lee and Shaffer)",
            "tan φ = cos γ/(ζ − sin γ)",
            "F_c = τ_s·a_p·f·cos(β − γ)/(sin φ·cos(φ + β − γ))",
            "F_t = F_c·tan(β − γ)",
            "F_f = F_t·sin κ, F_p = F_t·cos κ",
            "τ_s = 0.186·9.80665·HB",
        ),
        assumptions=(
            "The chip flows square to the edge, and shear takes place in one thin plane.",
            "The shear strength does not change with speed and temperature.",
        ),
        limitations=(
            "This is an estimate: both relations miss measured shear angles by several degrees. Use tabled specific cutting forces when there are any.",
            "The source links the relation of Merchant to brittle or half ductile material and that of Lee and Shaffer to ductile material.",
            "The shear strength from the Brinell hardness is for ductile material. For brittle material such as grey cast iron give shear_strength.",
        ),
        sources=(
            NPTEL_FORCES,
            MSU,
        ),
        related=(
            "mechanical/Y-1102",
            "mechanical/Y-1201",
            "mechanical/Y-2001",
        ),
        formula=_formula,
    )
)
