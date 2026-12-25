"""mechanical/H-9203 — pore radius, permeability and conductivity of a heat pipe wick."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error
from ._heatpipe import OPEN_GROOVE, handbook

CALC_ID = "mechanical/H-9203"


WICKS = handbook(
    "Sections 3.2.1, 4.1.1 and 4.1.2, equations 3-30, 4-1, 4-2, 4-7 to 4-10, 4-12, 4-16, 4-20 and 4-21",
    "Read for the pore radius and the permeability of the kinds of wick, the porosity of a screen with a crimp of 1.05 "
    "and the bounds of the conductivity.",
)
NEEDS = {
    "single_screen": ("wire_diameter", "mesh"),
    "wrapped_screen": ("wire_diameter", "mesh"),
    "sintered_spheres": ("sphere_diameter", "porosity"),
    "felt": ("wire_diameter", "porosity", "measured_permeability"),
    "grooves": ("groove_width", "groove_depth", "land_width"),
    "round_holes": ("hole_diameter", "porosity"),
}


def _formula(v, ctx):
    kind, out = v["wick"], {}
    missing = [n for n in NEEDS[kind] if v[n] is None]
    if missing:
        raise CalcError("missing_input", f"{CALC_ID}: {kind} needs {', '.join(missing)}.", hint="Give all of them.")
    micro = 1000.0  # lengths in µm
    if kind.endswith("screen"):
        wire, pitch = v["wire_diameter"] * micro, 25400.0 / v["mesh"]
        void = 1.0 - 1.05 * math.pi / 4.0 * wire / pitch
        if pitch <= wire or void <= 0.2:
            raise scope_error(CALC_ID, "the wires of the screen leave no opening.", "Check wire and mesh.")
        out["opening"] = (pitch - wire) / micro
        radius = pitch / 2.0 if kind == "single_screen" else (pitch - wire) / 2.0
        passing = wire**2 * void**3 / (122.0 * (1.0 - void) ** 2)
    elif kind == "sintered_spheres":
        size, void = v["sphere_diameter"] * micro, v["porosity"]
        radius, passing = 0.41 * size / 2.0, size**2 * void**3 / (150.0 * (1.0 - void) ** 2)
    elif kind == "felt":
        void, passing = v["porosity"], v["measured_permeability"]
        radius = (v["wire_diameter"] * micro + math.sqrt(32.0 * passing / void)) / 2.0
    elif kind == "grooves":
        width, depth = v["groove_width"] * micro, v["groove_depth"] * micro
        if depth < width / 2.0:
            raise scope_error(CALC_ID, "the grooves are less deep than half their width.", "Take deeper grooves.")
        void = width / (width + v["land_width"] * micro)
        series = sum(math.tanh(n * math.pi * depth / width) / n**5 for n in range(1, 60, 2))
        radius, passing = width, void * width**2 / 12.0 * (1.0 - 96.0 * width / (math.pi**5 * depth) * series)
    else:
        size, void = v["hole_diameter"] * micro, v["porosity"]
        radius, passing = size / 2.0, void * size**2 / 32.0
    out |= {"pore_radius": radius, "permeability": passing, "wick_porosity": void, "pumping": passing / radius}
    solid, liquid = v["solid_conductivity"], v["liquid_conductivity"]
    if (solid is None) != (liquid is None):
        raise CalcError("missing_input", f"{CALC_ID}: give both conductivities or none.", hint="Give solid and liquid.")
    if solid is not None:
        out["conductivity_low"] = solid * liquid / (void * solid + (1.0 - void) * liquid)
        out["conductivity_high"] = (1.0 - void) * solid + void * liquid
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wick of a heat pipe: pore radius, permeability and conductivity",
        version="1.0.0",
        summary=(
            "Effective pore radius, permeability, porosity and bounds of the thermal conductivity of a wick of "
            "screen, sintered powder, felt, grooves or parallel holes, from its dimensions."
        ),
        keywords=(
            "wick permeability",
            "effective pore radius",
            "screen mesh wick",
            "sintered wick",
            "grooved wick",
            "wick effective thermal conductivity",
            "吸液芯渗透率",
            "有效毛细半径",
            "丝网吸液芯",
            "烧结吸液芯",
            "沟槽吸液芯",
            "吸液芯导热系数",
        ),
        inputs=(
            Param(
                "wick",
                "Kind of wick: one layer of screen, several layers of screen, sintered or packed spheres, fibre felt, open rectangular grooves, parallel round holes.",
                kind="choice",
                choices=("single_screen", "wrapped_screen", "sintered_spheres", "felt", "grooves", "round_holes"),
            ),
            positive(
                "wire_diameter",
                "Diameter of the wire of the screen or of the fibre of the felt.",
                "mm",
                "d",
                required=False,
            ),
            positive("mesh", "Wires per length of the screen.", "1/inch", "N", required=False),
            positive("sphere_diameter", "Diameter of the spheres.", "mm", "d_s", required=False),
            Param(
                "porosity",
                "Share of the voids, for spheres, felt and holes; for screens and grooves it follows from the dimensions.",
                unit="1",
                symbol="ε",
                hard_min=0.05,
                hard_max=0.99,
                required=False,
            ),
            positive(
                "measured_permeability", "Measured permeability, needed for felt.", "um**2", "K_m", required=False
            ),
            positive("groove_width", "Width of the grooves.", "mm", "w", required=False),
            positive("groove_depth", "Depth of the grooves.", "mm", "a", required=False),
            Param(
                "land_width",
                "Width of the metal between the grooves.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                required=False,
            ),
            positive("hole_diameter", "Diameter of the holes.", "mm", "d_h", required=False),
            positive(
                "solid_conductivity", "Conductivity of the material of the wick.", "W/(m*K)", "k_s", required=False
            ),
            positive("liquid_conductivity", "Conductivity of the liquid.", "W/(m*K)", "k_l", required=False),
        ),
        outputs=(
            Output("pore_radius", "Effective pore radius.", "um", "r_e"),
            Output("permeability", "Permeability.", "um**2", "K"),
            Output("wick_porosity", "Porosity.", "1", "ε_w"),
            Output(
                "pumping",
                "Permeability over pore radius: the larger, the more heat the wick feeds in a level pipe.",
                "um",
                "K_r",
            ),
            Output("opening", "Clear opening of the screen.", "mm", "δ"),
            Output(
                "conductivity_low", "Conductivity of the full wick with solid and liquid in series.", "W/(m*K)", "k_1"
            ),
            Output("conductivity_high", "Conductivity with solid and liquid side by side.", "W/(m*K)", "k_2"),
        ),
        formulas=(
            "δ = 1/N − d, ε = 1 − 1.05·π·N·d/4, K = d²·ε³/(122·(1 − ε)²) (screens)",
            "r_e = (d + δ)/2 (one layer), r_e = δ/2 (several layers)",
            "r_e = 0.41·d_s/2, K = d_s²·ε³/(150·(1 − ε)²) (spheres)",
            "r_e = (d + (32·K/ε)^0.5)/2 (felt)",
            "r_e = w, ε = w/(w + b), K = ε·w²/12·[1 − 96·w/(π⁵·a)·Σ tanh(n·π·a/w)/n⁵], n = 1, 3, 5, … (grooves)",
            "r_e = d_h/2, K = ε·d_h²/32 (holes)",
            "k_1 = k_s·k_l/(ε·k_s + (1 − ε)·k_l), k_2 = (1 − ε)·k_s + ε·k_l",
        ),
        assumptions=(
            "The wick is full, and the liquid flows slowly.",
            (
                "Several layers of screen touch each other, and the end at the evaporator is closed, so that the gaps "
                "between the layers do not count."
            ),
            "Grooves are full to the top and at least half as deep as they are wide.",
        ),
        limitations=(
            (
                "Pore radii of wrapped screens were found between a quarter and half of the opening; half, the "
                "cautious value, is used."
            ),
            (
                "The true conductivity lies between the two bounds, which are far apart for metals with water or "
                "ammonia: take the lower one if boiling in the wick would stop the pipe, or measure it."
            ),
            "Loose layers of screen pass more liquid than the equation for the wrapped screen gives.",
        ),
        sources=(
            WICKS,
            OPEN_GROOVE,
        ),
        related=(
            "mechanical/H-9201",
            "mechanical/H-9202",
            "mechanical/H-9204",
        ),
        formula=_formula,
    )
)
