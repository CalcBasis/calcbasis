"""mechanical/Y-5506 — tube bending moment and torque of the bender."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TUBE_MOMENT, need, ring_inertia, scope_error

CALC_ID = "mechanical/Y-5506"


def _formula(v, ctx):
    outer, radius = v["outside_diameter"], v["bend_radius"]
    inner = 0.0 if v["wall"] is None else outer - 2.0 * v["wall"]
    if inner < 0.0:
        raise scope_error(CALC_ID, "the wall is thicker than half the tube.", "Check diameter and wall.")
    if radius <= 0.5 * outer:
        raise scope_error(
            CALC_ID, "the inside of the bend has no radius left.", "Use a radius above half the diameter."
        )
    modulus = (outer**3 - inner**3) / 6.0
    stress = v["yield_strength"]
    if v["strength_coefficient"] is not None:
        n = v["hardening_exponent"] or 0.0
        # integral of |y|^(1+n) over a disc of radius r: 2·r^(3+n)·B, with B from the gamma function
        shape = math.sqrt(math.pi) * math.gamma(1.0 + 0.5 * n) / math.gamma(2.5 + 0.5 * n)
        hard = v["strength_coefficient"] * radius**-n * shape
        hard *= (0.5 * outer) ** (3.0 + n) - (0.5 * inner) ** (3.0 + n)
        stress = max(stress, hard / modulus)
    elif v["hardening_exponent"] is not None:
        need(CALC_ID, v, ("strength_coefficient",), "a hardening exponent")
    moment = stress * modulus / 1.0e6
    torque = moment + v["friction"] * v["pressure_die_force"] * (radius + 0.5 * outer) / 1000.0
    strain = 0.5 * outer / radius
    if strain < 0.01:
        ctx.warn("partly_elastic", "The bend is so gentle that part of the section stays elastic: the moment is lower.")
    out = {
        "plastic_modulus": modulus / 1000.0,
        "yield_moment": v["yield_strength"] * ring_inertia(outer, inner) / (0.5 * outer) / 1.0e6,
        "moment": moment,
        "torque": torque,
        "fibre_strain": 100.0 * strain,
        "bend_flow_stress": stress,
    }
    if v["bend_speed"] is not None:
        out["power"] = torque * v["bend_speed"] * math.pi / 30.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tube bending moment and torque of the bender",
        version="1.0.0",
        summary="Moment to bend a round tube or bar plastically and torque and power of a rotary bender with the friction of a fixed pressure die.",
        keywords=(
            "tube bending moment",
            "tube bender torque",
            "rotary draw bending",
            "plastic moment",
            "弯管力矩",
            "弯管机扭矩",
            "弯管机功率",
            "塑性弯矩",
        ),
        inputs=(
            Param(
                "outside_diameter",
                "Outside diameter of the tube.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall",
                "Wall; leave out for a solid bar.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bend_radius",
                "Radius of the centre line.",
                unit="mm",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength of the tube.",
                unit="MPa",
                symbol="Y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_coefficient",
                "Strength coefficient of the flow curve K·εⁿ; with n = 0 simply the flow stress.",
                unit="MPa",
                symbol="K",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hardening_exponent",
                "Hardening exponent of the flow curve K·εⁿ.",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "pressure_die_force",
                "Force of the pressure die on the tube.",
                unit="kN",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="no pressure die",
                hard_min=0.0,
            ),
            Param(
                "friction",
                "Friction between the tube and a pressure die that stands still.",
                symbol="μ",
                required=False,
                default=0.0,
                default_reason="the pressure die moves along",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "bend_speed",
                "Speed of the bend form.",
                unit="rpm",
                symbol="ω",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("plastic_modulus", "Plastic section modulus.", "cm**3", "Z"),
            Output("yield_moment", "Moment at which the outer fibre yields.", "kN*m", "M_y"),
            Output("moment", "Bending moment at the radius given.", "kN*m", "M"),
            Output("torque", "Torque on the bend form.", "kN*m", "T"),
            Output("fibre_strain", "Strain of the outer fibre.", "percent", "ε"),
            Output("bend_flow_stress", "Mean stress in the plastic section.", "MPa", "σ_m"),
            Output("power", "Power at the bend form.", "kW", "P_b"),
        ),
        formulas=(
            "Z = (D³ − (D − 2·t)³)/6",
            "M = Z·σ_m",
            "σ_m·Z = ∫K·(y/R)ⁿ·y dA, not below Y·Z",
            "T = M + μ·P·(R + D/2)",
        ),
        assumptions=(
            "The section stays round and the neutral line stays in the middle.",
            "The same flow curve holds in tension and compression.",
        ),
        limitations=(
            "Ovality lowers the moment, a mandrel adds drag that is not included.",
            "Tubes with a thin wall may buckle on the inside before the full moment is reached.",
        ),
        sources=(TUBE_MOMENT,),
        related=(
            "mechanical/Y-5505",
            "mechanical/Y-5508",
            "mechanical/Y-5404",
            "mechanical/Y-5502",
        ),
        formula=_formula,
    )
)
