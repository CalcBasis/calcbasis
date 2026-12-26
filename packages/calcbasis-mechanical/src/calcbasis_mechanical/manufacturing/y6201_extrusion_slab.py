"""mechanical/Y-6201 — extrusion pressure with die and container friction."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BASRA_EXTRUSION, SLAB, cot, growth, scope_error

CALC_ID = "mechanical/Y-6201"


def _formula(v, ctx):
    diameter, stress = v["billet_diameter"], v["flow_stress"]
    area = math.pi / 4.0 * diameter**2
    ratio = area / v["extruded_area"]
    if ratio <= 1.0:
        raise scope_error(CALC_ID, "the bar is not thinner than the billet.", "Check diameter and section.")
    strain = math.log(ratio)
    b = v["friction"] * cot(math.radians(v["die_angle"])) if v["die_angle"] < 90.0 else 0.0
    if b * strain > 50.0:
        raise scope_error(CALC_ID, "friction and die angle give a pressure without limit.", "Use a steeper die.")
    die = stress * (1.0 + b) * strain * growth(b * strain)
    pressure, left, mu = die, v["billet_length"], v["container_friction"]
    shear = stress / math.sqrt(3.0)
    if mu > 0.0 and left > 0.0:
        # sliding until the friction reaches the shear strength of the metal, then sticking
        sliding = max(math.log(shear / (mu * die)) * diameter / (4.0 * mu), 0.0) if mu * die < shear else 0.0
        sliding = min(sliding, left)
        pressure = die * math.exp(4.0 * mu * sliding / diameter) + 4.0 * shear * (left - sliding) / diameter
    if v["die_angle"] > 60.0:
        ctx.warn(
            "dead_zone", "With a die this flat the metal shears along a dead zone of its own: compare with Y-6202."
        )
    out = {
        "extrusion_ratio": ratio,
        "strain": strain,
        "ideal_pressure": stress * strain,
        "die_pressure": die,
        "ram_pressure": pressure,
        "force": pressure * area / 1000.0,
        "efficiency": stress * strain / pressure,
    }
    if v["ram_speed"] is not None:
        out["exit_speed"] = v["ram_speed"] * ratio * 0.06
        out["power"] = pressure * area * v["ram_speed"] / 1.0e6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Extrusion pressure with die and container friction",
        version="1.0.0",
        summary="Ram pressure and force to extrude a round billet by the slab method: ideal work, friction on a conical die and friction of the billet in the container.",
        keywords=(
            "extrusion pressure",
            "extrusion ratio",
            "container friction",
            "slab method",
            "挤压力",
            "挤压比",
            "挤压压力",
            "挤压筒摩擦",
        ),
        inputs=(
            Param(
                "billet_diameter",
                "Diameter of the billet in the container.",
                unit="mm",
                symbol="D_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "extruded_area",
                "Section of the extruded bar.",
                unit="mm**2",
                symbol="A_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_stress",
                "Mean flow stress of the metal.",
                unit="MPa",
                symbol="σ_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("die_angle", "Half angle of the conical die.", unit="deg", symbol="α", hard_max=90.0, hard_min=1.0),
            Param(
                "friction",
                "Friction on the die.",
                symbol="μ",
                required=False,
                default=0.0,
                default_reason="ideal die",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "container_friction",
                "Friction between billet and container; 0 for indirect extrusion.",
                symbol="μ_c",
                required=False,
                default=0.0,
                default_reason="no friction",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "billet_length",
                "Length of the billet still in the container.",
                unit="mm",
                symbol="L",
                required=False,
                default=0.0,
                default_reason="end of the stroke",
                hard_min=0.0,
            ),
            Param(
                "ram_speed",
                "Speed of the ram.",
                unit="mm/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("extrusion_ratio", "Extrusion ratio.", "1", "R_e"),
            Output("strain", "True strain.", "1", "ε"),
            Output("ideal_pressure", "Pressure without any friction.", "MPa", "p_i"),
            Output("die_pressure", "Pressure at the die.", "MPa", "p_d"),
            Output("ram_pressure", "Pressure at the ram.", "MPa", "p"),
            Output("force", "Force of the ram.", "kN", "F"),
            Output("efficiency", "Ideal pressure over ram pressure.", "1", "η"),
            Output("exit_speed", "Speed of the extruded bar.", "m/min", "v_1"),
            Output("power", "Power of the ram.", "kW", "P"),
        ),
        formulas=(
            "R_e = A_0/A_1, ε = ln R_e, p_i = σ_f·ε",
            "p_d = σ_f·(1 + B)/B·(R_e^B − 1), B = μ/tan α",
            "p = p_d + Δp, with d p/d x = 4·τ/D_0, τ = min(μ_c·p; σ_f/√3)",
            "F = p·A_0, v_1 = R_e·v",
        ),
        assumptions=(
            "The billet fills the container and presses on its wall with the full axial pressure.",
            "The flow stress is the same everywhere; for a metal that hardens use the mean value K·εⁿ/(1 + n).",
        ),
        limitations=(
            "The work of turning the flow at the die, which grows with the die angle, is not included, so the result is a lower estimate.",
            "For profiles that are not round use the shape factor in mechanical/Y-6202.",
        ),
        sources=(
            SLAB,
            BASRA_EXTRUSION,
        ),
        related=(
            "mechanical/Y-6202",
            "mechanical/Y-6206",
        ),
        formula=_formula,
    )
)
