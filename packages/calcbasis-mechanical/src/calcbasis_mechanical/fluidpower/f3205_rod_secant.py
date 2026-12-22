"""mechanical/F-3205 — piston rod under an eccentric push."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-3205"

SECANT = Source(
    title="CalcBasis derivation: pinned column with eccentric load and initial bow",
    license_status="own_derivation",
    note="Solution of E·I·y'' = -F·(y + e + w_0·sin(π·x/l)) with y = 0 at both ends. The part of the eccentricity is the "
    "secant formula.",
)


def _edge(force: float, v, area: float, inertia: float):
    # largest deflection from the line of the load (mm) and stress at the edge (MPa); force in N
    critical = math.pi**2 * v["elastic_modulus"] * inertia / v["buckling_length"] ** 2
    angle = math.pi / 2.0 * math.sqrt(force / critical)
    arm = v["eccentricity"] / math.cos(angle) + v["initial_bow"] / (1.0 - force / critical)
    return arm, force / area + force * arm * v["rod_diameter"] / (2.0 * inertia)


def _formula(v, ctx):
    d, inner = v["rod_diameter"], v["inner_diameter"]
    area = math.pi * (d**2 - inner**2) / 4.0
    inertia = math.pi * (d**4 - inner**4) / 64.0
    force = 1000.0 * v["force"]
    critical = math.pi**2 * v["elastic_modulus"] * inertia / v["buckling_length"] ** 2
    if force >= critical:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the push reaches the buckling load of {critical / 1000.0:.4g} kN. No result is returned.",
            hint="Take a thicker rod or a shorter buckling length.",
        )
    arm, stress = _edge(force, v, area, inertia)
    out = {
        "largest_stress": stress,
        "deflection": arm - v["eccentricity"] - v["initial_bow"],
        "plain_stress": force / area,
        "buckling_load": critical / 1000.0,
        "buckling_safety": critical / force,
        "bending_moment": force * arm / 1e6,
    }
    if v["yield_strength"] is not None:
        low, high = 0.0, min(critical, v["yield_strength"] * area)
        for _ in range(200):
            middle = (low + high) / 2.0
            if middle >= critical or _edge(middle, v, area, inertia)[1] >= v["yield_strength"]:
                high = middle
            else:
                low = middle
        out["yield_load"] = low / 1000.0
        out["yield_safety"] = low / force
        if stress >= v["yield_strength"]:
            ctx.warn("rod_yields", "The stress at the edge of the rod is above the yield strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Piston rod with eccentric load: secant formula",
        version="1.0.0",
        summary=(
            "Stress and deflection of a piston rod that is pushed off its centre line or is slightly bent, with "
            "the load at which its edge starts to yield. This is the secant formula, which Euler and Johnson "
            "leave out."
        ),
        keywords=(
            "secant formula",
            "eccentric load column",
            "piston rod eccentric load",
            "bent piston rod",
            "initial bow rod",
            "second order stress rod",
            "正割公式",
            "偏心受压",
            "活塞杆偏心载荷",
            "压弯组合",
            "活塞杆初始弯曲",
        ),
        inputs=(
            positive("force", "Push on the rod.", "kN", "F"),
            positive("rod_diameter", "Outside diameter of the rod.", "mm", "d"),
            positive(
                "buckling_length",
                "Length between the hinges of an equal pinned rod, see mechanical/F-3202.",
                "mm",
                "l_K",
            ),
            Param(
                "eccentricity",
                "Distance of the push from the centre line, the same at both ends.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
            ),
            Param(
                "initial_bow",
                "Bow of the rod in the middle without load.",
                unit="mm",
                symbol="w_0",
                required=False,
                default=0.0,
                default_reason="straight rod",
                hard_min=0.0,
            ),
            Param(
                "inner_diameter",
                "Bore of a hollow rod.",
                unit="mm",
                symbol="d_i",
                required=False,
                default=0.0,
                default_reason="solid rod",
                hard_min=0.0,
            ),
            positive(
                "elastic_modulus",
                "Modulus of elasticity.",
                "MPa",
                "E",
                required=False,
                default=210000.0,
                default_reason="steel",
            ),
            positive(
                "yield_strength",
                "Yield strength of the rod, to get the load at which its edge yields.",
                "MPa",
                "R_e",
                required=False,
            ),
        ),
        checks=(
            Check(
                "bore_smaller_than_rod",
                "hard",
                "The bore of the rod must be smaller than its outside diameter.",
                lambda v: v["inner_diameter"] < v["rod_diameter"],
                hint="Use 0 for a solid rod.",
            ),
        ),
        outputs=(
            Output("largest_stress", "Largest pressure stress at the edge in the middle.", "MPa", "σ_max"),
            Output("deflection", "Deflection in the middle that the load adds.", "mm", "y"),
            Output("yield_load", "Push at which the edge starts to yield.", "kN", "F_y"),
            Output("yield_safety", "That push over the present one.", "1", "S_y"),
            Output("buckling_load", "Euler load of the straight, centred rod.", "kN", "F_E"),
            Output("buckling_safety", "Euler load over the present push.", "1", "S_E"),
            Output("bending_moment", "Bending moment in the middle.", "kN*m", "M"),
            Output("plain_stress", "Stress of the push alone.", "MPa", "σ_0"),
        ),
        formulas=(
            "A = π/4·(d² − d_i²), I = π/64·(d⁴ − d_i⁴)",
            "F_E = π²·E·I/l_K²",
            "y_m = e/cos[π/2·√(F/F_E)] + w_0/(1 − F/F_E), y = y_m − e − w_0",
            "M = F·y_m, σ_0 = F/A",
            "σ_max = σ_0 + M·d/(2·I)",
            "F_y from σ_max(F_y) = R_e",
            "S_y = F_y/F, S_E = F_E/F",
        ),
        assumptions=(
            ("The rod is hinged at both ends and has the same section over its length."),
            ("The eccentricity at both ends and the bow lie on the same side."),
            ("The material is elastic up to the yield strength."),
        ),
        limitations=(
            ("The stress grows faster than the load: put the safety on the load, not on the stress."),
            ("The barrel of the cylinder is taken as stiff as the rod."),
        ),
        sources=(SECANT,),
        related=(
            "mechanical/F-3202",
            "mechanical/F-3118",
            "mechanical/F-3204",
            "mechanical/F-3003",
        ),
        formula=_formula,
    )
)
