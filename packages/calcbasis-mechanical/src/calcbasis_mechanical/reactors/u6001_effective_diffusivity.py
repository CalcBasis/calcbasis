"""mechanical/U-6001 — effective diffusivity in a catalyst particle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GAS_CONSTANT, ZERO, missing, own, positive, temperature
from ._particles import DIFFUSION_CHAPTER

CALC_ID = "mechanical/U-6001"


def _formula(v, ctx):
    pore = molecular = v["molecular_diffusivity"]
    out = {}
    if v["fluid"] == "gas":
        if v["temperature"] is None or v["molar_mass"] is None:
            raise missing(CALC_ID, "a gas needs both for Knudsen diffusion.", "Give temperature and molar_mass.")
        radius = v["pore_radius"]
        if radius is None:
            if v["pore_volume"] is None or v["inner_surface"] is None:
                raise missing(
                    CALC_ID, "the size of the pores is missing.", "Give pore_radius, or pore_volume with inner_surface."
                )
            radius = 2000.0 * v["pore_volume"] / v["inner_surface"]
        elif v["pore_volume"] is not None or v["inner_surface"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the size of the pores is given twice.",
                hint="Leave out pore_radius, or both others.",
            )
        speed = math.sqrt(8000.0 * GAS_CONSTANT * (v["temperature"] + ZERO) / (math.pi * v["molar_mass"]))
        knudsen = 2.0 / 3.0 * radius * 1e-7 * speed * 100.0
        pore = 1.0 / (1.0 / molecular + 1.0 / knudsen)
        out = {"knudsen": knudsen, "radius_used": radius, "molecular_share": pore / molecular}
        if radius < 1.0:
            ctx.warn("narrow_pores", "Pores below about 1 nm: the size of the molecules slows them down further.")
    return {"effective": pore * v["porosity"] * v["constriction"] / v["tortuosity"], "in_pore": pore, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Effective diffusivity in a porous catalyst particle",
        version="1.0.0",
        summary=(
            "Diffusivity in the pores from molecular and Knudsen diffusion, with the pore radius given or found "
            "from pore volume and surface, and the effective diffusivity with porosity, tortuosity and "
            "constriction."
        ),
        keywords=(
            "effective diffusivity",
            "Knudsen diffusion",
            "pore diffusion catalyst",
            "tortuosity",
            "constriction factor",
            "mean pore radius",
            "Bosanquet",
            "有效扩散系数",
            "努森扩散",
            "孔扩散",
            "曲折因子",
            "催化剂孔径",
        ),
        inputs=(
            Param(
                "fluid",
                "Fluid in the pores.",
                kind="choice",
                choices=("gas", "liquid"),
                default="gas",
                default_reason="the usual case; a liquid has no Knudsen diffusion",
            ),
            positive(
                "molecular_diffusivity",
                "Molecular diffusivity of the reactant in the fluid at the conditions in the particle.",
                "cm**2/s",
                "D_AB",
            ),
            Param(
                "porosity",
                "Volume of the pores over the volume of the particle.",
                unit="1",
                symbol="ε_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            temperature("temperature", "Temperature, needed for a gas.", "t", required=False),
            positive("molar_mass", "Molar mass of the reactant, needed for a gas.", "g/mol", "M", required=False),
            positive(
                "pore_radius",
                "Mean radius of the pores. For a gas give this, or pore_volume with inner_surface.",
                "nm",
                "r_p",
                required=False,
            ),
            positive("pore_volume", "Volume of the pores per mass.", "cm**3/g", "V_g", required=False),
            positive("inner_surface", "Inner surface per mass.", "m**2/g", "S_a", required=False),
            Param(
                "tortuosity",
                "Length of the path in the pores over the straight distance.",
                unit="1",
                symbol="τ_p",
                hard_min=1.0,
                hard_max=100.0,
                required=False,
                default=3.0,
                default_reason="typical value of the source",
            ),
            Param(
                "constriction",
                "Factor for the changing width of the pores.",
                unit="1",
                symbol="σ_c",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=0.8,
                default_reason="typical value of the source",
            ),
        ),
        outputs=(
            Output("effective", "Effective diffusivity, per total cross-section of the particle.", "cm**2/s", "D_e"),
            Output("in_pore", "Diffusivity in a straight pore.", "cm**2/s", "D_p"),
            Output("knudsen", "Knudsen diffusivity.", "cm**2/s", "D_K"),
            Output("radius_used", "Pore radius used.", "nm", "r_u"),
            Output("molecular_share", "Share of the resistance from collisions between molecules.", "1", "f_m"),
        ),
        formulas=(
            "r_u = 2·V_g/S_a if r_p is not given",
            "D_K = (2/3)·r_u·√(8·R·T/(π·M))",
            "1/D_p = 1/D_AB + 1/D_K for a gas, D_p = D_AB for a liquid",
            "D_e = D_p·ε_p·σ_c/τ_p",
        ),
        assumptions=(
            (
                "Long cylindrical pores of one size; the resistances of the two kinds of diffusion add up, as for "
                "equal molar flow in both directions."
            ),
        ),
        limitations=(
            "Particles with small and large pores need a model with two pore sizes.",
            "In zeolites the molecules are as large as the pores; then use measured values.",
            (
                "Surface diffusion and flow driven by pressure are left out. A measured value is always better: "
                "tortuosities from 1 to 10 occur."
            ),
        ),
        sources=(
            DIFFUSION_CHAPTER,
            own(
                "Knudsen diffusivity from the kinetic theory of gases",
                "Two thirds of the pore radius times the mean speed of the molecules.",
            ),
        ),
        related=(
            "mechanical/U-6002",
            "mechanical/U-6003",
            "mechanical/U-6008",
        ),
        formula=_formula,
    )
)
