"""mechanical/U-3204 — diameter, length and pressure drop of reactor tubes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ..piping.p303_friction_factor import friction_factor
from ._common import nonnegative, one_of, own, positive, scope_error

CALC_ID = "mechanical/U-3204"


def _formula(v, ctx):
    q = v["flow"] / 3600.0 / v["tubes"]
    if one_of(CALC_ID, v, ("diameter", "velocity")) == "diameter":
        d = v["diameter"] / 1000.0
    else:
        d = math.sqrt(4.0 * q / (math.pi * v["velocity"]))
    area = math.pi * d * d / 4.0
    u, length = q / area, v["volume"] / v["tubes"] / area
    if v["roughness"] / 1000.0 > 0.05 * d:
        raise scope_error(CALC_ID, "the roughness is more than a twentieth of the diameter.", "Take a wider tube.")
    re = 1000.0 * v["density"] * u * d / v["viscosity"]
    f = friction_factor(re, v["roughness"] / 1000.0 / d, "colebrook", ctx)
    if re < 4000.0:
        ctx.warn(
            "not_plug_flow", "The flow is not fully turbulent: the residence times spread and the conversion falls."
        )
    if length < 50.0 * d:
        ctx.warn("short_tube", "The tube is shorter than 50 diameters. Ends and mixing along the tube may count.")
    return {
        "length": length,
        "diameter_result": 1000.0 * d,
        "velocity_result": u,
        "residence_time": 3600.0 * v["volume"] / v["flow"],
        "reynolds": re,
        "friction_factor": f,
        "pressure_drop": (f * length / d + v["fittings"]) * v["density"] * u * u / 2000.0,
        "length_ratio": length / d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tubes of a tubular reactor: diameter, length, Reynolds number and pressure drop",
        version="1.0.0",
        summary=(
            "Length of the tubes for a reactor volume from the diameter or the velocity and the number of "
            "parallel tubes, with the Reynolds number, the pressure drop and a check that the flow is turbulent "
            "enough for plug flow."
        ),
        keywords=(
            "tubular reactor dimensions",
            "reactor tube length",
            "reactor tube diameter velocity",
            "parallel reactor tubes",
            "tubular reactor pressure drop",
            "管式反应器管径",
            "管式反应器管长",
            "反应管根数",
            "管式反应器压降",
            "反应器雷诺数",
        ),
        inputs=(
            positive("flow", "Volume flow at the conditions of the reactor.", "m**3/h", "q"),
            positive("volume", "Volume of the reactor.", "m**3", "V"),
            positive(
                "diameter", "Inner diameter of the tubes. Give this or the velocity.", "mm", "d_g", required=False
            ),
            positive("velocity", "Wanted velocity.", "m/s", "u_g", required=False),
            positive(
                "tubes",
                "Number of parallel tubes.",
                "1",
                "N_t",
                required=False,
                whole=True,
                default=1.0,
                default_reason="one tube or coil",
            ),
            positive("density", "Density of the fluid.", "kg/m**3", "ρ"),
            positive("viscosity", "Dynamic viscosity of the fluid.", "mPa*s", "μ"),
            nonnegative(
                "roughness",
                "Roughness of the wall.",
                "mm",
                "k_s",
                required=False,
                default=0.046,
                default_reason="clean commercial steel pipe",
            ),
            nonnegative(
                "fittings",
                "Sum of the loss coefficients of bends and other fittings in one tube.",
                "1",
                "ζ",
                required=False,
                default=0.0,
                default_reason="straight tube",
            ),
        ),
        outputs=(
            Output("length", "Length of each tube.", "m", "L"),
            Output("diameter_result", "Inner diameter.", "mm", "d"),
            Output("velocity_result", "Velocity.", "m/s", "u"),
            Output("residence_time", "Residence time.", "s", "τ"),
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("friction_factor", "Friction factor after Darcy.", "1", "f"),
            Output("pressure_drop", "Pressure drop, without the height.", "kPa", "Δ p"),
            Output("length_ratio", "Length over diameter.", "1", "R_L"),
        ),
        formulas=(
            "d = √[4·q/(π·N_t·u)] or u = 4·q/(π·N_t·d²)",
            "L = 4·V/(π·N_t·d²), τ = V/q, R_L = L/d",
            "Re = ρ·u·d/μ, f = 64/Re (Re < 2000)",
            "1/√f = −2·lg[k_s/(3.7·d) + 2.51/(Re·√f)] (Re ≥ 2000)",
            "Δp = (f·L/d + ζ)·ρ·u²/2",
        ),
        assumptions=("The fluid keeps its density along the tube and is shared evenly between the tubes.",),
        limitations=(
            "For a gas whose pressure falls by more than a tenth, split the tube into parts.",
            (
                "Tubes filled with catalyst are in mechanical/S-6301, coils lose more pressure than straight tubes, "
                "see mechanical/P-332."
            ),
        ),
        sources=(
            own(
                "Continuity and pressure drop of a pipe",
                "Length and velocity from the continuity equation; the friction factor is that of mechanical/P-303 (Colebrook equation).",
            ),
        ),
        related=(
            "mechanical/U-3201",
            "mechanical/P-303",
            "mechanical/P-332",
            "mechanical/S-6301",
        ),
        formula=_formula,
    )
)
