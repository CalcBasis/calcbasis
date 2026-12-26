"""mechanical/Y-7209 — ejection force of a sleeve on a core and ejector pins."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRIP, need, round_area

CALC_ID = "mechanical/Y-7209"


def _formula(v, ctx):
    core, wall = v["core_diameter"], v["wall"]
    if wall > 0.1 * core:
        ctx.warn("thick_wall", "The wall is thicker than a tenth of the core; the thin-wall formula gives too much.")
    stress = v["modulus"] * v["shrinkage"] / 100.0 / (1.0 - v["poisson"])
    slope = math.tan(math.radians(v["draft_angle"]))
    spread = 1.0 + v["friction"] * slope
    grip = 2.0 * math.pi * stress * wall * v["contact_length"] * (v["friction"] - slope) / spread
    if grip <= 0.0:
        grip = 0.0
        ctx.warn("releases_itself", "The draft is larger than the angle of friction: the part comes off by itself.")
    force = grip + v["vacuum"] / 1000.0 * round_area(core)
    pressure = 0.0
    if v["pins"] is not None or v["pin_diameter"] is not None:
        need(CALC_ID, v, ("pins", "pin_diameter"), "the check of the pins")
        pressure = force / (v["pins"] * round_area(v["pin_diameter"]))
    return {
        "force": force,
        "grip_force": grip,
        "contact_pressure": 2.0 * stress * wall / (core * spread),
        "hoop_stress": stress,
        "pin_stress": pressure,
        "free_draft": math.degrees(math.atan(v["friction"])),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ejection force of a sleeve on a core and ejector pins",
        version="1.0.0",
        summary="Force to strip a thin-walled round part from its core after shrinking, with draft and friction, the stress in the ejector pins and the pressure they put on the part.",
        keywords=(
            "ejection force",
            "ejector pin",
            "draft angle",
            "demoulding",
            "stripping force",
            "脱模力",
            "顶出力",
            "顶杆",
            "脱模斜度",
        ),
        inputs=(
            Param(
                "core_diameter",
                "Mean diameter of the core.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "contact_length",
                "Length of the part on the core.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wall", "Wall thickness of the part.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "modulus",
                "Elastic modulus of the material at ejection.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shrinkage",
                "Shrinkage that the core has prevented at ejection.",
                unit="percent",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param("poisson", "Poisson's ratio.", symbol="ν", hard_min=0.0, hard_max=0.5),
            Param("friction", "Coefficient of friction between part and core.", symbol="μ", hard_min=0.0, hard_max=3.0),
            Param(
                "draft_angle", "Draft of the core on each side.", unit="deg", symbol="φ", hard_min=0.0, hard_max=30.0
            ),
            Param(
                "vacuum",
                "Pressure difference under a closed bottom.",
                unit="kPa",
                symbol="p_v",
                required=False,
                default=0.0,
                default_reason="air can enter",
                hard_min=0.0,
                hard_max=101.4,
            ),
            Param("pins", "Number of ejector pins.", symbol="n", required=False, hard_min=1.0, whole=True),
            Param(
                "pin_diameter",
                "Diameter of the pins.",
                unit="mm",
                symbol="d_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("force", "Ejection force.", "N", "F"),
            Output("grip_force", "Force without vacuum.", "N", "F_g"),
            Output("contact_pressure", "Pressure of the part on the core.", "MPa", "p_c"),
            Output("hoop_stress", "Tension in the wall of the part.", "MPa", "σ_t"),
            Output("pin_stress", "Pressure of one pin on the part; zero without pins.", "MPa", "σ_p"),
            Output("free_draft", "Draft at which the part no longer sticks.", "deg", "φ_0"),
        ),
        formulas=(
            "σ_t = E·s/(1 − ν)",
            "F_g = 2·π·σ_t·t·L·(μ − tan φ)/(1 + μ·tan φ)",
            "p_c = 2·σ_t·t/(d·(1 + μ·tan φ)), φ_0 = arctan μ",
            "F = F_g + p_v·π·d²/4",
        ),
        assumptions=(
            "The core prevents the shrinkage both around and along the part, and the material is elastic.",
            "The core is stiff and the wall is thin.",
        ),
        limitations=(
            "Plastics relax while they cool, so real forces are often lower; the modulus at ejection temperature must allow for that.",
            "Ribs, undercuts and rough or polished cores change the friction strongly.",
            "Buckling of long pins is in mechanical/Y-5012.",
        ),
        sources=(GRIP,),
        related=(
            "mechanical/Y-7208",
            "mechanical/Y-5012",
            "mechanical/M-2402",
        ),
        formula=_formula,
    )
)
