"""mechanical/M-5308 — constant force spring from rolled strip."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-5308"
ROLLED = Source(
    title="Strip that was rolled to a coil and is pulled straight or onto a second drum",
    license_status="own_derivation",
    note="Bending a strip from its natural curvature 1/r_n to the curvature κ stores E'·I·(κ − 1/r_n)²/2 per unit of length. Pulled off by dx, "
    "a piece dx leaves the coil and becomes straight, or lies on the output drum with the opposite curvature. The force is the difference of both "
    "energies and does not depend on the length.",
)


def _formula(v, ctx):
    b, t = v["strip_width"], v["strip_thickness"]
    natural = v["natural_diameter"] / 2.0
    held = natural if v["storage_diameter"] is None else v["storage_diameter"] / 2.0
    if held < natural * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the drum of {2 * held:g} mm is thinner than the natural coil, so the strip does not lie on it.",
            hint="Make the storage drum a little thicker than natural_diameter, mostly 10 % to 20 %.",
        )
    if natural < 10.0 * t:
        ctx.warn("coil_tight", "The coil is so tight that the strip hardly stays elastic.")
    stiff = v["elastic_modulus"] / (1.0 - v["poisson_ratio"] ** 2) * b * t**3 / 12.0
    slope = v["elastic_modulus"] / (1.0 - v["poisson_ratio"] ** 2) * t / 2.0
    rest = (1.0 / natural - 1.0 / held) ** 2
    out = {
        "stored_curvature_stress": slope * (1.0 / natural - 1.0 / held),
        "natural_stress": slope / natural,
    }
    if v["output_diameter"] is None:
        out["force"] = stiff / 2.0 * (1.0 / natural**2 - rest)
        peak = slope / natural
    else:
        drum = v["output_diameter"] / 2.0
        back = 1.0 / natural + 1.0 / drum
        out["output_torque"] = stiff / 2.0 * (back**2 - rest) * drum / 1e3
        out["force"] = stiff / 2.0 * (back**2 - rest)
        peak = slope * back
    out["largest_stress"] = peak
    out["bending_strain"] = 100.0 * peak * (1.0 - v["poisson_ratio"] ** 2) / v["elastic_modulus"]
    if v["travel"] is not None:
        dead = v["dead_turns"] * math.pi * 2.0 * held
        strip = v["travel"] + dead
        if v["output_diameter"] is not None:
            out["output_turns"] = v["travel"] / (math.pi * v["output_diameter"])
        out["strip_length"] = strip / 1e3
        out["coil_diameter"] = 2.0 * math.sqrt(held**2 + strip * t / math.pi)
        out["energy"] = out["force"] * v["travel"] / 1e3
        out["strip_mass"] = strip * b * t * v["density"] * 1e-9
    if v["yield_strength"] is not None:
        out["stress_share"] = 100.0 * peak / v["yield_strength"]
        if peak > v["yield_strength"] * (1.0 + 1e-9):
            ctx.warn("strip_yields", "The strip yields when it is pulled off. Use a thinner strip or a larger coil.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Constant force spring",
        version="1.0.0",
        summary="Force of a rolled strip spring that is pulled off straight, or torque when it winds onto an output drum, with stress, strip length and "
        "coil size.",
        keywords=(
            "constant force spring",
            "constant torque spring",
            "rolled strip spring",
            "spring motor",
            "tape spring retraction",
            "negator spring",
            "恒力弹簧",
            "恒扭矩弹簧",
            "定力弹簧",
            "卷带弹簧",
            "发条弹簧恒力",
        ),
        inputs=(
            positive("strip_width", "Width of the strip.", "mm", "b"),
            positive("strip_thickness", "Thickness of the strip.", "mm", "t"),
            positive("natural_diameter", "Diameter to which the free strip rolls itself.", "mm", "D_n"),
            optional(
                "storage_diameter",
                "Diameter of the drum on which the coil sits. Left out for a free coil.",
                "mm",
                "D_s",
            ),
            optional(
                "output_diameter",
                "Output drum onto which the strip is wound backwards, for a spring motor.",
                "mm",
                "D_o",
            ),
            MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio of the strip. Enter 0 for a narrow strip whose edges can curl.",
                symbol="ν",
                default=0.3,
                default_reason="steel strip much wider than thick",
                hard_min=0.0,
                hard_max=0.5,
            ),
            optional("travel", "Length that is pulled off.", "mm", "s"),
            Param(
                "dead_turns",
                "Turns that stay on the storage drum.",
                unit="1",
                symbol="n_d",
                default=1.5,
                default_reason="one and a half turns hold the strip by friction",
                hard_min=0.0,
            ),
            positive("density", "Density of the strip.", "kg/m**3", "ρ", default=7850.0, default_reason="steel"),
            optional("yield_strength", "Yield strength of the strip.", "MPa", "R_e"),
        ),
        outputs=(
            Output("force", "Force of the strip.", "N", "F"),
            Output("output_torque", "Torque on the output drum.", "N*m", "T"),
            Output("largest_stress", "Largest bending stress.", "MPa", "σ"),
            Output("natural_stress", "Bending stress of the straight strip.", "MPa", "σ_0"),
            Output("stored_curvature_stress", "Bending stress on the storage drum.", "MPa", "σ_s"),
            Output("stress_share", "Largest stress over the yield strength.", "percent", "U"),
            Output("bending_strain", "Largest strain at the surface.", "percent", "ε"),
            Output("strip_length", "Length of the strip.", "m", "L"),
            Output("coil_diameter", "Outside diameter of the full coil.", "mm", "D_c"),
            Output("output_turns", "Turns of the output drum.", "1", "n_o"),
            Output("energy", "Work over the travel.", "J", "W"),
            Output("strip_mass", "Mass of the strip.", "kg", "m"),
        ),
        formulas=(
            "E' = E/(1 − ν²), I = b·t³/12, κ_n = 2/D_n, κ_s = 2/D_s, κ_o = 2/D_o",
            "F = E'·I·[κ_n² − (κ_n − κ_s)²]/2 for a straight strip",
            "F = E'·I·[(κ_n + κ_o)² − (κ_n − κ_s)²]/2, T = F·D_o/2 with an output drum",
            "σ = E'·t·κ_n/2 or E'·t·(κ_n + κ_o)/2, σ_0 = E'·t·κ_n/2, σ_s = E'·t·(κ_n − κ_s)/2",
            "L = s + n_d·π·D_s, D_c = √(D_s² + 4·L·t/π), n_o = s/(π·D_o)",
            "W = F·s, m = ρ·b·t·L, ε = σ·(1 − ν²)/E",
        ),
        assumptions=(
            "The strip is thin and stays elastic, and its layers slide on each other without friction.",
            "The curvature of the outer layers is taken as that on the drum.",
        ),
        limitations=(
            "The force builds up over the first turn, until the strip has left the coil.",
            "Friction of drum and layers changes the force by some percent.",
            "The strip is stressed near its yield strength; the number of cycles has to come from the maker.",
        ),
        sources=(ROLLED,),
        related=("mechanical/M-5307", "mechanical/M-5112"),
        formula=_formula,
    )
)
