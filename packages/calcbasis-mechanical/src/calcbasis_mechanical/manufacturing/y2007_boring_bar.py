"""mechanical/Y-2007 — boring bar: deflection, stress and natural frequency."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BENDING, ring_inertia, scope_error

CALC_ID = "mechanical/Y-2007"


def _formula(v, ctx):
    d, arm = v["diameter"], v["overhang"]
    if v["bore"] >= d:
        raise scope_error(CALC_ID, "the bore must be smaller than the diameter.", "Check the two diameters.")
    inertia = ring_inertia(d, v["bore"])
    stiffness = 3.0 * v["elastic_modulus"] * 1000.0 * inertia / arm**3  # N/mm
    mass = v["density"] * math.pi / 4.0 * (d - v["bore"]) * (d + v["bore"]) * arm * 1.0e-9
    if arm < 3.0 * d:
        ctx.warn("short_bar", "The bar is short: the give of its clamp counts for more than its bending.")
    return {
        "radial_deflection": v["passive_force"] / stiffness,
        "diameter_error": 2.0 * v["passive_force"] / stiffness,
        "tangential_deflection": v["cutting_force"] / stiffness,
        "stiffness": stiffness,
        "stress": math.hypot(v["cutting_force"], v["passive_force"]) * arm * d / (2.0 * inertia),
        "overhang_ratio": arm / d,
        "bar_mass": mass,
        "natural_frequency": math.sqrt(stiffness * 1000.0 / (v["head_mass"] + 0.2427 * mass)) / (2.0 * math.pi),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Boring bar: deflection, stress and natural frequency",
        version="1.0.0",
        summary="Tip deflection, error of the bore, bending stress, overhang ratio and first natural frequency of a round boring bar, solid or with a bore, with the mass of the head.",
        keywords=(
            "boring bar deflection",
            "boring bar overhang",
            "length to diameter ratio",
            "chatter",
            "natural frequency boring bar",
            "镗杆挠度",
            "镗杆悬伸",
            "长径比",
            "镗刀振动",
            "固有频率",
        ),
        inputs=(
            Param("diameter", "Diameter of the bar.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bore",
                "Bore of the bar, for coolant.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="solid bar",
                hard_min=0.0,
            ),
            Param(
                "overhang",
                "Distance from the clamp to the cutting edge.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the bar.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("density", "Density of the bar.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "cutting_force",
                "Main cutting force, along the surface of the bore.",
                unit="N",
                symbol="F_c",
                hard_min=0.0,
            ),
            Param(
                "passive_force",
                "Force that pushes the edge away from the surface.",
                unit="N",
                symbol="F_p",
                hard_min=0.0,
            ),
            Param(
                "head_mass",
                "Mass of the head at the tip beyond that of the bar.",
                unit="kg",
                symbol="m_h",
                required=False,
                default=0.0,
                default_reason="no separate head",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("radial_deflection", "Deflection away from the surface.", "mm", "δ_p"),
            Output("diameter_error", "Error of the bore; it comes out too small.", "mm", "e"),
            Output("tangential_deflection", "Deflection in the direction of the cutting force.", "mm", "δ_c"),
            Output("stiffness", "Stiffness at the tip.", "N/mm", "k"),
            Output("stress", "Largest bending stress at the clamp.", "MPa", "σ"),
            Output("overhang_ratio", "Overhang over diameter.", "1", "L/D"),
            Output("bar_mass", "Mass of the bar over the overhang.", "kg", "m"),
            Output("natural_frequency", "First natural frequency of bending.", "Hz", "f_1"),
        ),
        formulas=(
            "I = π·(D⁴ − d⁴)/64, k = 3·E·I/L³",
            "δ_p = F_p/k, e = 2·δ_p, δ_c = F_c/k",
            "σ = √(F_c² + F_p²)·L·D/(2·I)",
            "f_1 = √(k/(m_h + 0.2427·m))/(2·π)",
        ),
        assumptions=(
            "The bar is clamped rigidly and has the same section over the whole overhang.",
            "The share 0.2427 of the mass of the bar gives the exact frequency of a bar without a head and stays within about 2 % with one.",
        ),
        limitations=(
            "The static deflection does not tell whether the bar will chatter; that also depends on damping and on the cut.",
            "A bar with a damper inside does not follow this model.",
        ),
        sources=(BENDING,),
        related=(
            "mechanical/Y-2001",
            "mechanical/Y-2006",
            "mechanical/Y-2004",
        ),
        formula=_formula,
    )
)
