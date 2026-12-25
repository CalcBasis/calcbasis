"""mechanical/H-9201 — heat a heat pipe carries before its wick runs dry."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error
from ._heatpipe import (
    LATENT,
    SURFACE_TENSION,
    VAPOR_DENSITY,
    VAPOR_DIAMETER,
    VAPOR_VISCOSITY,
    WICK_THICKNESS,
    handbook,
    vapor_loss,
    vapor_reynolds,
)

CALC_ID = "mechanical/H-9201"


CAPILLARY = handbook(
    "Sections 3.1.1 to 3.1.6, equations 3-1 to 3-22",
    "Read for the pressure balance, the losses of liquid and vapour, the head of gravity along and across the pipe and "
    "the capillary limit.",
)


def _formula(v, ctx):
    core, wick = v["vapor_diameter"] / 1000.0, (v["vapor_diameter"] + 2.0 * v["wick_thickness"]) / 1000.0
    length = (v["evaporator_length"] + v["adiabatic_length"] + v["condenser_length"]) / 1000.0
    flow, latent = (length + v["adiabatic_length"] / 1000.0) / 2.0, v["latent_heat"] * 1000.0
    angle, weight = math.radians(v["tilt"]), v["liquid_density"] * v["gravity"]
    head = 2.0 * v["surface_tension"] / 1000.0 * math.cos(math.radians(v["contact_angle"])) / (v["pore_radius"] * 1e-6)
    body = weight * (wick * math.cos(angle) + length * math.sin(angle))
    if body >= head:
        raise scope_error(
            CALC_ID,
            f"gravity takes {body:.4g} Pa and the wick gives {head:.4g} Pa: it runs dry without any heat.",
            "Lower the evaporator, or choose a finer wick.",
        )
    area = math.pi / 4.0 * (wick**2 - core**2)
    viscosity = v["liquid_viscosity"] / 1000.0
    liquid = viscosity * flow / (v["permeability"] * 1e-12 * area * v["liquid_density"] * latent)
    vapor = vapor_loss(1.0, flow, core / 2.0, v["vapor_density"], v["vapor_viscosity"] * 1e-6, latent)
    limit = (head - body) / (liquid + vapor)
    re = vapor_reynolds(limit, core, v["vapor_viscosity"] * 1e-6, latent)
    out = {
        "heat_limit": limit,
        "capillary_head": head,
        "body_head": body,
        "liquid_loss": liquid * limit,
        "vapor_loss": vapor * limit,
        "effective_length": flow * 1000.0,
        "heat_length": limit * flow,
        "merit": v["surface_tension"] / 1000.0 * v["liquid_density"] * latent / viscosity,
        "vapor_reynolds": re,
    }
    if weight > 0.0 and weight * math.hypot(wick, length) > head:
        reach = math.asin(head / (weight * math.hypot(wick, length)))
        out["steepest_tilt"] = math.degrees(reach - math.atan2(wick, length))
    if re > 2300.0:
        ctx.warn("turbulent_vapor", "The vapour would flow turbulent at the limit: its loss is larger than given here.")
    if body < 0.0:
        ctx.warn("gravity_helps", "Gravity brings the liquid back: a puddle or the entrainment limit may lead instead.")
    if v["heat"] is not None:
        out["load_ratio"] = v["heat"] / limit
        if v["heat"] > limit:
            ctx.warn("runs_dry", "The heat to carry is above the capillary limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat pipe: heat it carries before the wick runs dry (capillary limit)",
        version="1.0.0",
        summary=(
            "Largest heat that a heat pipe with an even wick carries before the capillary head no longer brings "
            "the liquid back, level, tilted or without gravity, with the pressure losses of liquid and vapour."
        ),
        keywords=(
            "heat pipe capillary limit",
            "heat pipe maximum heat transport",
            "wick dry out",
            "heat pipe against gravity",
            "capillary pumping limit",
            "heat pipe tilt",
            "热管毛细极限",
            "热管最大传热量",
            "吸液芯干涸",
            "热管倾角",
            "热管逆重力",
            "热管传热能力",
        ),
        inputs=(
            VAPOR_DIAMETER,
            WICK_THICKNESS,
            positive("evaporator_length", "Length of the evaporator.", "mm", "L_e"),
            Param(
                "adiabatic_length",
                "Length of the part between evaporator and condenser.",
                unit="mm",
                symbol="L_a",
                hard_min=0.0,
                default=0.0,
                default_reason="evaporator and condenser meet",
            ),
            positive("condenser_length", "Length of the condenser.", "mm", "L_c"),
            positive("permeability", "Permeability of the wick, from mechanical/H-9203 or a test.", "um**2", "K"),
            positive("pore_radius", "Effective pore radius of the wick.", "um", "r_e"),
            Param(
                "contact_angle",
                "Wetting angle, for wicks of grooves or separate holes.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=89.0,
                default=0.0,
                default_reason="liquid that wets the wick, and wicks of joined pores",
            ),
            Param(
                "tilt",
                "Angle by which the evaporator lies above the condenser; negative if it lies below.",
                unit="deg",
                symbol="β",
                hard_min=-90.0,
                hard_max=90.0,
                default=0.0,
                default_reason="level pipe",
            ),
            Param(
                "gravity",
                "Acceleration of gravity; 0 in space.",
                unit="m/s**2",
                symbol="g",
                hard_min=0.0,
                hard_max=1000.0,
                default=9.80665,
                default_reason="standard gravity",
            ),
            SURFACE_TENSION,
            LATENT,
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive("liquid_viscosity", "Dynamic viscosity of the liquid.", "mPa*s", "μ_l"),
            VAPOR_DENSITY,
            VAPOR_VISCOSITY,
            positive("heat", "Heat to carry, to compare.", "W", "Q", required=False),
        ),
        outputs=(
            Output("heat_limit", "Largest heat the wick can feed.", "W", "Q_c"),
            Output("capillary_head", "Largest capillary head.", "Pa", "p_c"),
            Output("body_head", "Head that gravity takes; negative if it helps.", "Pa", "p_b"),
            Output("liquid_loss", "Pressure loss of the liquid at the limit.", "Pa", "p_l"),
            Output("vapor_loss", "Pressure loss of the vapour at the limit.", "Pa", "p_v"),
            Output("effective_length", "Effective length of flow.", "mm", "L_f"),
            Output("heat_length", "Heat times effective length at the limit.", "W*m", "W_c"),
            Output("merit", "Merit number of the working fluid.", "W/m**2", "M_l"),
            Output("vapor_reynolds", "Reynolds number of the vapour at the limit.", "1", "Re_v"),
            Output("steepest_tilt", "Tilt at which the wick carries nothing any more.", "deg", "β_0"),
            Output("load_ratio", "Heat to carry over the limit.", "1", "x"),
        ),
        formulas=(
            "L_f = (L + L_a)/2, L = L_e + L_a + L_c",
            "p_c = 2·σ·cos φ/r_e",
            "p_b = ρ_l·g·(D_w·cos β + L·sin β), D_w = D_v + 2·t_w",
            "p_l = μ_l·L_f·Q/(K·A_w·ρ_l·λ), A_w = π·(D_w² − D_v²)/4",
            "p_v = 128·μ_v·L_f·Q/(π·ρ_v·λ·D_v⁴)",
            "p_c = p_b + p_l + p_v at Q = Q_c, W_c = Q_c·L_f",
            "M_l = σ·ρ_l·λ/μ_l, Re_v = 4·Q_c/(π·D_v·μ_v·λ)",
        ),
        assumptions=(
            (
                "One evaporator and one condenser at the ends, each with an even heat flux; the wick is the same all "
                "along and full of liquid."
            ),
            "Vapour flows laminar and slowly, so its momentum does not count.",
            "The liquid also has to climb the diameter of the wick, except in a pipe that stands upright.",
        ),
        limitations=(
            (
                "A thermosyphon, whose liquid runs back by gravity without a wick, is a different case; below the "
                "level the result only holds while the wick is full and no puddle forms."
            ),
            "Sonic, entrainment and boiling limits can be lower: see mechanical/H-9202.",
            (
                "Wicks differ from one batch to the next: a test of permeability and pore radius is better than an "
                "equation."
            ),
        ),
        sources=(CAPILLARY,),
        related=(
            "mechanical/H-9202",
            "mechanical/H-9203",
            "mechanical/H-9204",
        ),
        formula=_formula,
    )
)
