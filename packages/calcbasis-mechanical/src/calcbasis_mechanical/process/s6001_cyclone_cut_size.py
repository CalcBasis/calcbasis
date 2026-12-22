"""mechanical/S-6001 — cut size and efficiency of a gas cyclone."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, register

from ._common import CYCLONE_GUIDE, CYCLONE_SLIDES, CYCLONE_VELOCITY, positive

CALC_ID = "mechanical/S-6001"


def _formula(v, ctx):
    d = v["body_diameter"] / 1000.0
    height, width = v["inlet_height_ratio"] * d, v["inlet_width_ratio"] * d
    speed = v["gas_flow"] / 3600.0 / (height * width)
    turns = v["effective_turns"]
    if turns is None:
        turns = (v["body_length_ratio"] + v["cone_length_ratio"] / 2.0) / v["inlet_height_ratio"]
    delta = v["particle_density"] - v["gas_density"]
    cut = math.sqrt(9.0 * v["gas_viscosity"] / 1000.0 * width / (2.0 * math.pi * turns * speed * delta))
    if not 10.0 <= speed <= 30.0:
        ctx.warn("inlet_velocity", f"The inlet velocity is {speed:.3g} m/s; about 15 to 20 m/s is common.")
    out = {"cut_diameter": cut * 1e6, "inlet_velocity": speed, "turns": turns}
    if v["particle_diameter"] is not None:
        out["efficiency"] = 1.0 / (1.0 + (out["cut_diameter"] / v["particle_diameter"]) ** 2)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cyclone cut size and collection efficiency (Lapple)",
        version="1.0.0",
        summary=(
            "Particle size that a gas cyclone catches with 50 % efficiency, and the efficiency for a particle "
            "size of your choice, by the method of Lapple. Proportions default to the Lapple standard cyclone."
        ),
        keywords=(
            "cyclone separator",
            "cyclone cut diameter",
            "d50 cyclone",
            "Lapple",
            "cyclone efficiency",
            "dust collector cyclone",
            "旋风分离器",
            "切割粒径",
            "旋风除尘器",
            "分级效率",
            "除尘效率",
        ),
        inputs=(
            positive("gas_flow", "Gas flow through the cyclone.", "m**3/h", "Q"),
            positive("body_diameter", "Inside diameter of the cylindrical body.", "mm", "D"),
            positive("particle_density", "Density of the particles.", "kg/m**3", "ρ_p"),
            positive("gas_density", "Density of the gas.", "kg/m**3", "ρ_g"),
            positive("gas_viscosity", "Dynamic viscosity of the gas (air at 20 °C: 0.018 mPa·s).", "mPa*s", "μ"),
            positive("particle_diameter", "Particle size to get the efficiency for.", "um", "d_p", required=False),
            positive(
                "inlet_height_ratio",
                "Height of the inlet over the body diameter.",
                "1",
                "a",
                required=False,
                default=0.5,
                default_reason="Lapple standard cyclone",
            ),
            positive(
                "inlet_width_ratio",
                "Width of the inlet over the body diameter.",
                "1",
                "b",
                required=False,
                default=0.25,
                default_reason="Lapple standard cyclone",
            ),
            positive(
                "body_length_ratio",
                "Length of the cylindrical body over its diameter.",
                "1",
                "x_b",
                required=False,
                default=2.0,
                default_reason="Lapple standard cyclone",
            ),
            positive(
                "cone_length_ratio",
                "Length of the cone over the body diameter.",
                "1",
                "x_c",
                required=False,
                default=2.0,
                default_reason="Lapple standard cyclone",
            ),
            positive(
                "effective_turns",
                "Turns of the gas in the outer vortex, if known from tests.",
                "1",
                "N_t",
                required=False,
            ),
        ),
        checks=(
            Check(
                "particle_denser",
                "hard",
                "The particles must be denser than the gas",
                lambda v: v["particle_density"] > v["gas_density"],
                hint="Check whether the two densities were swapped.",
            ),
        ),
        outputs=(
            Output("cut_diameter", "Particle size caught with 50 % efficiency.", "um", "d_50"),
            Output("efficiency", "Share of particles of the given size that is caught.", "1", "η"),
            Output("inlet_velocity", "Gas velocity in the inlet.", "m/s", "v_i"),
            Output("turns", "Effective turns used.", "1", "N_e"),
        ),
        formulas=(
            "v_i = Q/(a·b·D²)",
            "N_e = (x_b + x_c/2)/a, or N_e = N_t",
            "d_50 = √[9·μ·b·D/(2·π·N_e·v_i·(ρ_p − ρ_g))]",
            "η = 1/[1 + (d_50/d_p)²]",
        ),
        assumptions=(
            ("Tangential inlet, gas out at the top, low dust load, round particles that follow Stokes' law."),
        ),
        limitations=(
            ("A simple method for a first size. Tests on real cyclones can differ by a good part of the cut size."),
            ("Air leaking in at the dust outlet ruins the efficiency."),
            ("For a dust with a size distribution add up the efficiency of each size class times its mass share."),
        ),
        sources=(
            CYCLONE_SLIDES,
            CYCLONE_GUIDE,
            CYCLONE_VELOCITY,
        ),
        related=(
            "mechanical/S-6002",
            "mechanical/S-1001",
        ),
        formula=_formula,
    )
)
