"""mechanical/U-6011 — mass transfer to particles."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import missing, positive, scope_error
from ._particles import TRANSFER_CHAPTER, bed_surface

CALC_ID = "mechanical/U-6011"


def _formula(v, ctx):
    d, nu, diffusivity = v["diameter"] / 1000.0, v["viscosity"] / 1e6, v["diffusivity"] / 1e4
    re, sc = v["velocity"] * d / nu, nu / diffusivity
    kind, void = v["arrangement"], v["void_fraction"]
    if kind == "single_sphere":
        sh = 2.0 + 0.6 * math.sqrt(re) * sc ** (1.0 / 3.0)
    elif void is None:
        raise missing(CALC_ID, "a bed needs its void fraction.", "Give void_fraction.")
    elif kind == "bed_thoenes_kramers":
        if not 0.25 <= void <= 0.5:
            raise scope_error(CALC_ID, "the correlation covers void fractions from 0.25 to 0.5.", "Take the other one.")
        solid = (1.0 - void) * v["shape_factor"]
        sh = math.sqrt(re / solid) * sc ** (1.0 / 3.0) * solid / void
        if not (40.0 <= re / solid <= 4000.0 and 1.0 <= sc <= 4000.0):
            ctx.warn("out_of_range", "The Reynolds or the Schmidt number is outside the range of the correlation.")
    else:
        sh = re * sc ** (1.0 / 3.0) / void * (0.765 / re**0.82 + 0.365 / re**0.386)
        if re < (10.0 if sc < 10.0 else 0.01):
            ctx.warn("out_of_range", "The Reynolds number is below the range of the correlation.")
    coefficient = sh * diffusivity / d
    out = {"transfer_coefficient": coefficient, "sherwood": sh, "reynolds": re, "schmidt": sc}
    if void is not None and kind != "single_sphere":
        out["outer_surface"] = bed_surface(d, void) * v["shape_factor"]
        out["volumetric"] = coefficient * out["outer_surface"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mass transfer coefficient between a fluid and particles",
        version="1.0.0",
        summary=(
            "Mass transfer coefficient of a single sphere by Frössling and of a packed bed by Thoenes and Kramers "
            "or by Dwivedi and Upadhyay, with the Reynolds, Schmidt and Sherwood numbers and the outer surface "
            "per bed volume."
        ),
        keywords=(
            "mass transfer coefficient packed bed",
            "Sherwood number sphere",
            "Frössling correlation",
            "Thoenes Kramers",
            "Dwivedi Upadhyay",
            "J factor mass transfer",
            "Schmidt number",
            "传质系数",
            "舍伍德数",
            "固定床传质",
            "颗粒外表面传质",
            "施密特数",
        ),
        inputs=(
            Param(
                "arrangement",
                "Single sphere, or a packed bed with one of two correlations.",
                kind="choice",
                choices=("single_sphere", "bed_thoenes_kramers", "bed_dwivedi_upadhyay"),
                default="bed_dwivedi_upadhyay",
                default_reason="covers the widest range of flow",
            ),
            positive(
                "diameter",
                "Diameter of the particle; for other shapes that of a sphere of the same volume (Thoenes, Kramers) or of the same surface (Dwivedi, Upadhyay).",
                "mm",
                "d_p",
            ),
            positive(
                "velocity", "Velocity of the fluid: relative to the sphere, or superficial in the bed.", "m/s", "u"
            ),
            positive("viscosity", "Kinematic viscosity of the fluid.", "mm**2/s", "ν"),
            positive("diffusivity", "Molecular diffusivity of the reactant in the fluid.", "cm**2/s", "D_AB"),
            Param(
                "void_fraction",
                "Void fraction of the bed.",
                unit="1",
                symbol="ε",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.95,
                required=False,
            ),
            positive(
                "shape_factor",
                "Outer surface of the particle over π·d_p², for Thoenes and Kramers.",
                "1",
                "γ",
                required=False,
                default=1.0,
                default_reason="spheres",
            ),
        ),
        outputs=(
            Output("transfer_coefficient", "Mass transfer coefficient.", "m/s", "k_c"),
            Output("sherwood", "Sherwood number k_c·d_p/D_AB.", "1", "Sh"),
            Output("reynolds", "Reynolds number u·d_p/ν.", "1", "Re"),
            Output("schmidt", "Schmidt number.", "1", "Sc"),
            Output("outer_surface", "Outer surface per volume of bed.", "m**2/m**3", "a_c"),
            Output("volumetric", "Transfer coefficient times outer surface.", "1/s", "k_a"),
        ),
        formulas=(
            "Re = u·d_p/ν, Sc = ν/D_AB, k_c = Sh·D_AB/d_p",
            "single sphere: Sh = 2 + 0.6·Re^(1/2)·Sc^(1/3)",
            "Thoenes, Kramers: Sh·ε/[(1 − ε)·γ] = {Re/[(1 − ε)·γ]}^(1/2)·Sc^(1/3)",
            "Dwivedi, Upadhyay: ε·Sh/(Re·Sc^(1/3)) = 0.765/Re^0.82 + 0.365/Re^0.386",
            "a_c = 6·(1 − ε)·γ/d_p, k_a = k_c·a_c",
        ),
        assumptions=(
            "Properties of the fluid at the mean temperature between fluid and surface; the reactant is dilute.",
        ),
        limitations=(
            (
                "Thoenes and Kramers: void fraction 0.25 to 0.5, Re/[(1 − ε)·γ] from 40 to 4000, Schmidt number 1 to "
                "4000. Outside of these numbers of Reynolds and Schmidt a warning is given."
            ),
            "Dwivedi and Upadhyay: Reynolds number above 10 for gases and above 0.01 for liquids.",
            "Correlations for packed beds scatter; two of them can differ by some ten percent.",
        ),
        sources=(TRANSFER_CHAPTER,),
        related=(
            "mechanical/U-6002",
            "mechanical/U-6007",
            "mechanical/U-6012",
            "mechanical/H-3304",
        ),
        formula=_formula,
    )
)
