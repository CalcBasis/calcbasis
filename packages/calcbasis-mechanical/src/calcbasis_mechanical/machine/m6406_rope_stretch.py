"""mechanical/M-6406 — stretch of a wire rope under load, own weight and heat."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import GRAVITY, positive, whole
from ._rope import ROPE_DIAMETER

CALC_ID = "mechanical/M-6406"
HOOKE = Source(
    title="Elastic stretch of a hanging rope",
    license_status="own_derivation",
    note="Hooke's law on the metal area of the rope with the modulus of the rope as a whole, which is lower than that of the wires "
    "because the strands settle. The own weight grows evenly along a hanging rope, so it stretches the rope like half of the "
    "weight at the end. With several falls the hook moves by the stretch of one fall.",
)


def _formula(v, ctx):
    falls = whole(CALC_ID, v["falls"], "the number of falls", 1)
    area = v["fill_factor"] * math.pi * v["rope_diameter"] ** 2 / 4.0
    length, force = v["rope_length"] * 1e3, v["load_force"] * 1e3 / falls
    weight = v["mass_per_length"] * GRAVITY * v["rope_length"] if v["hanging"] == "yes" else 0.0
    if force == 0.0 and weight == 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: there is no load.", hint="Give load_force or mass_per_length.")
    stiffness = v["rope_modulus"] * area / length
    load_part, weight_part = force / stiffness, weight / 2.0 / stiffness
    settle = v["permanent_stretch"] / 100.0 * length
    warm = v["expansion"] * v["temperature_rise"] * length
    stress = (force + weight) / area
    out = {
        "hook_drop": load_part + weight_part + settle + warm,
        "load_stretch": load_part,
        "weight_stretch": weight_part,
        "permanent_part": settle,
        "thermal_part": warm,
        "metal_area": area,
        "largest_stress": stress,
        "fall_force": force / 1e3,
        "largest_force": (force + weight) / 1e3,
        "hook_stiffness": falls * stiffness,
    }
    return out


def _zero(name: str, text: str, unit: str, symbol: str, reason: str, **more) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, default=0.0, default_reason=reason, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Stretch of a wire rope",
        version="1.0.0",
        summary="How far a load on a wire rope sinks by elastic stretch, own weight, settling of the rope and heat, with the stiffness at "
        "the hook.",
        keywords=(
            "wire rope stretch",
            "rope elongation",
            "elastic elongation of cable",
            "rope stiffness",
            "hoist rope sag under load",
            "钢丝绳伸长",
            "钢丝绳弹性伸长",
            "钢丝绳刚度",
            "吊索伸长",
        ),
        inputs=(
            ROPE_DIAMETER,
            positive("rope_length", "Length of one fall under load.", "m", "L"),
            _zero("load_force", "Load on all falls together.", "kN", "F", "only the own weight", hard_min=0.0),
            Param(
                "falls",
                "Number of falls that share the load.",
                symbol="i",
                default=1.0,
                default_reason="one fall",
                hard_min=1.0,
            ),
            Param(
                "fill_factor",
                "Metal area of the rope over the area of a circle of its diameter, from the rope maker.",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                range_reason="the wires cannot fill more than the circle",
            ),
            positive(
                "rope_modulus",
                "Modulus of the rope on its metal area, from the rope maker; clearly below that of steel.",
                "MPa",
                "E_r",
            ),
            _zero(
                "mass_per_length", "Mass of the rope per length.", "kg/m", "q", "own weight not counted", hard_min=0.0
            ),
            Param(
                "hanging",
                "yes: the rope hangs and carries its own weight. no: it lies or runs level.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="hoist rope",
            ),
            _zero(
                "permanent_stretch",
                "Settling of a new rope, as a share of its length.",
                "percent",
                "e_s",
                "rope has settled",
                hard_min=0.0,
                hard_max=5.0,
            ),
            _zero("temperature_rise", "Warming of the rope.", "delta_degC", "Δt", "no change"),
            Param(
                "expansion",
                "Expansion coefficient of the rope.",
                unit="1/K",
                symbol="α",
                default=1.2e-5,
                default_reason="steel",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("hook_drop", "How far the load sinks in all.", "mm", "ΔL"),
            Output("load_stretch", "Stretch from the load.", "mm", "ΔL_1"),
            Output("weight_stretch", "Stretch from the own weight.", "mm", "ΔL_2"),
            Output("permanent_part", "Settling of the new rope.", "mm", "ΔL_3"),
            Output("thermal_part", "Growth from heat.", "mm", "ΔL_4"),
            Output("hook_stiffness", "Force at the hook per millimetre.", "N/mm", "c"),
            Output("metal_area", "Metal area of the rope.", "mm**2", "A"),
            Output("fall_force", "Force in one fall at the load.", "kN", "S"),
            Output("largest_force", "Force at the top of the rope.", "kN", "S_max"),
            Output("largest_stress", "Tensile stress at the top of the rope.", "MPa", "σ"),
        ),
        formulas=(
            "A = f·π·d²/4, S = F/i",
            "ΔL_1 = S·L/(E_r·A)",
            "ΔL_2 = q·g·L²/(2·E_r·A), g = 9.80665 m/s²",
            "ΔL_3 = e_s·L, ΔL_4 = α·Δt·L",
            "ΔL = ΔL_1 + ΔL_2 + ΔL_3 + ΔL_4",
            "c = i·E_r·A/L, S_max = S + q·g·L, σ = S_max/A",
        ),
        assumptions=(
            "All falls have the same length and share the load evenly.",
            "The rope modulus is constant in the range of the load.",
        ),
        limitations=(
            "Rope on the drum and between guide sheaves also stretches; add its length if it matters.",
            "The rope can untwist and stretch more if its end is free to turn.",
        ),
        sources=(HOOKE,),
        related=("mechanical/M-6403", "mechanical/M-1319", "mechanical/M-6407"),
        formula=_formula,
    )
)
