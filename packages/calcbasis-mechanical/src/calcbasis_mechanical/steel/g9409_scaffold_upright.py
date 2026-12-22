"""mechanical/G-9409 — tubular upright of a scaffold or falsework, second-order check, Hong Kong steel code 2011."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9409"
E = 205000.0  # MPa, 3.1.2
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

HK_CODE = Source(
    title="Code of Practice for the Structural Use of Steel 2011 (with later amendments)",
    publisher="Buildings Department, Hong Kong",
    license_status="method_cited",
    section="6.8.3 (6.12); table 7.2; 8.2.2.1 (8.2), (8.3); 13.4.1 to 13.4.8 (13.5) to (13.8)",
    note="Imperfections and tolerances of temporary works, section check of the second-order direct analysis and tube "
    "class limits. Read from the page images of the public PDF on 2026-12-22. Method cited; text not reproduced.",
)
MECHANICS = Source(
    title="Beam-column with an initial sine bow, end eccentricity and uniform lateral load (strength of materials)",
    license_status="own_derivation",
    note="Exact mid-height moment of a pin-ended strut: the bow grows by 1/(1 − F/N_cr), the end eccentricity by sec u "
    "and the lateral load gives (w·EI/F)·(sec u − 1), with u = (π/2)·√(F/N_cr).",
)


def out_of_plumb(height: float) -> float:
    """Inclination of the whole structure, (13.5) and (13.6); height in m."""
    return 0.01 if height <= 10.0 else 0.1 / height


def mid_moment(force, critical, bow, eccentricity, load, length) -> float:
    """Second-order moment at mid-height, N·mm; load in N/mm."""
    ratio = force / critical
    if ratio < 1e-9:
        return force * (bow + eccentricity) + load * length**2 / 8.0
    u = math.pi / 2.0 * math.sqrt(ratio)
    # sec u − 1 written with sin² so that it keeps its digits for a small force
    growth = 2.0 * math.sin(u / 2.0) ** 2 / math.cos(u)
    stiffness = critical * length**2 / math.pi**2
    return force * bow / (1.0 - ratio) + force * eccentricity * (1.0 + growth) + load * stiffness / force * growth


def _formula(v, ctx):
    d, t, py = v["outside_diameter"], v["wall_thickness"], v["design_strength"]
    if 2.0 * t >= d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a wall of {t:g} mm leaves no bore in a tube of {d:g} mm. No result is returned.",
            hint="Check the diameter and the wall thickness.",
        )
    eps2 = 275.0 / py
    if d / t > 80.0 * eps2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: D/t = {d / t:.1f} is above 80ε² = {80.0 * eps2:.1f}, so the tube is slender in compression. "
            "No result is returned.",
            hint="Use a thicker tube.",
        )
    number = 1 if d / t <= 40.0 * eps2 else 2 if d / t <= 50.0 * eps2 else 3
    bore = d - 2.0 * t
    area = math.pi * (d**2 - bore**2) / 4.0
    inertia = math.pi * (d**4 - bore**4) / 64.0
    elastic, plastic = 2.0 * inertia / d, (d**3 - bore**3) / 6.0
    moment_capacity = py * (min(plastic, 1.2 * elastic) if number < 3 else elastic)
    squash = area * py

    length = v["effective_length"]
    critical = math.pi**2 * E * inertia / length**2
    force, load = v["axial_force"] * 1e3, v["lateral_load"]  # kN/m = N/mm
    bow = length / 500.0 / math.sqrt(v["parallel_uprights"])
    shape = (critical, bow, v["end_eccentricity"], load, length)
    if force >= critical:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is not below the elastic critical load {critical / 1e3:.2f} kN. "
            "No result is returned.",
            hint="Shorten the lift, add ties or use a stiffer tube.",
        )
    moment = mid_moment(force, *shape)
    use = force / squash + moment / moment_capacity

    capacity = 0.0
    if load * length**2 / 8.0 < moment_capacity:
        low, high = 0.0, min(critical * (1.0 - 1e-12), squash)
        for _ in range(100):
            middle = (low + high) / 2.0
            if middle / squash + mid_moment(middle, *shape) / moment_capacity < 1.0:
                low = middle
            else:
                high = middle
        capacity = low

    slenderness = length / math.sqrt(inertia / area)
    phi = out_of_plumb(v["structure_height"])
    if use > 1.0:
        ctx.warn("strength_exceeded", f"The utilization is {use:.2f}; the upright is not strong enough.")
    if slenderness > 200.0:
        ctx.warn(
            "slenderness_above_200",
            f"The slenderness is {slenderness:.0f}. The code limits it to 200 unless self-weight and other member loads "
            "are in the second-order analysis (6.6.4).",
        )
    if t < 2.0:
        ctx.warn("thin_wall", "The code asks for members of temporary works at least 2.0 mm thick (13.4.1).")
    return {
        "utilization": use,
        "axial_capacity": capacity / 1e3,
        "notional_horizontal_force": phi * v["axial_force"],
        "allowed_inclination": 5.0 if length < 1450.0 else min(0.0035 * length, 25.0),
        "allowed_bow": 5.0 if length < 3350.0 else min(0.0015 * length, 25.0),
        "second_order_moment": moment / 1e6,
        "moment_capacity": moment_capacity / 1e6,
        "critical_load": critical / 1e3,
        "slenderness": slenderness,
        "design_bow": bow,
        "out_of_plumb": phi,
        "section_class": number,
    }


def _mm(name, text, symbol, **extra):
    return Param(name, text, unit="mm", symbol=symbol, **{**_POS, **extra})


register(
    Calculation(
        id=CALC_ID,
        name="Scaffold and falsework upright check (Hong Kong steel code)",
        version="1.0.0",
        summary=(
            "Second-order check of a tubular scaffold standard or falsework prop between two ties: initial bow L/500, load "
            "eccentricity and wind on the tube, by the Code of Practice for the Structural Use of Steel 2011. It also "
            "returns the largest axial load, the notional horizontal force for the bracing and the erection tolerances."
        ),
        keywords=(
            "scaffold standard buckling",
            "falsework prop capacity",
            "scaffold tube axial capacity",
            "shoring post design",
            "temporary works out-of-plumb notional force",
            "脚手架 立杆 稳定",
            "模板支撑 立杆 承载力",
            "满堂架 钢管 稳定验算",
            "脚手架钢管 48.3 承载力",
        ),
        inputs=(
            _mm("outside_diameter", "Outside diameter of the tube.", "D"),
            _mm("wall_thickness", "Wall thickness, less any corrosion.", "t"),
            Param(
                "design_strength",
                "Design strength of the steel (yield strength over its material factor).",
                unit="MPa",
                symbol="p_y",
                hard_min=100.0,
                hard_max=460.0,
            ),
            _mm("effective_length", "Effective length between the points held by ledgers with bracing or ties.", "L"),
            Param(
                "axial_force",
                "Factored axial compression in one upright.",
                unit="kN",
                symbol="F_c",
                hard_min=0.0,
            ),
            Param("structure_height", "Height of the whole temporary structure.", unit="m", symbol="H", **_POS),
            _mm(
                "end_eccentricity",
                "Eccentricity of the load at both ends, on the side of the bow.",
                "e_o",
                hard_min_exclusive=False,
                default=5.0,
                default_reason="The largest eccentricity that the code tolerates for a beam (13.4.8).",
            ),
            Param(
                "lateral_load",
                "Factored uniform lateral load on the upright, such as wind.",
                unit="kN/m",
                symbol="w",
                default=0.0,
                default_reason="No wind on the upright.",
                hard_min=0.0,
            ),
            Param(
                "parallel_uprights",
                "Number of parallel uprights with the same supports, which reduces the design bow. Use 1 when a common "
                "cause can bend them all the same way.",
                symbol="n",
                whole=True,
                default=1,
                default_reason="No reduction.",
                hard_min=1,
            ),
        ),
        outputs=(
            Output("utilization", "Axial force and second-order moment over the section capacity.", "1", "U"),
            Output("axial_capacity", "Largest axial force with the same eccentricity and lateral load.", "kN", "F_max"),
            Output(
                "notional_horizontal_force",
                "Horizontal force per upright at the load level, for the bracing and ties.",
                "kN",
                "F_h",
            ),
            Output("allowed_inclination", "Largest inclination of the upright on site.", "mm", "v"),
            Output("allowed_bow", "Largest out-of-straightness of the upright on site.", "mm", "δ_s"),
            Output("second_order_moment", "Moment at mid-height.", "kN*m", "M", intermediate=True),
            Output("moment_capacity", "Moment capacity of the tube.", "kN*m", "M_c", intermediate=True),
            Output("critical_load", "Elastic critical load.", "kN", "N_cr", intermediate=True),
            Output("slenderness", "Slenderness ratio.", "1", "λ", intermediate=True),
            Output("design_bow", "Initial bow used in the check.", "mm", "δ", intermediate=True),
            Output("out_of_plumb", "Inclination of the whole structure.", "1", "φ", intermediate=True),
            Output("section_class", "1 plastic, 2 compact, 3 semi-compact.", "1", "class", intermediate=True),
        ),
        formulas=(
            "F_c/(A·p_y) + M/M_c ≤ 1",
            "M = F_c·δ/(1 − F_c/N_cr) + F_c·e_o·sec(u) + (w·EI/F_c)·(sec(u) − 1)",
            "u = (π/2)·√(F_c/N_cr)",
            "δ = L/(500·√n)",
            "φ = 0.01 for H ≤ 10 m, else 0.1/H",
            "F_h = φ·F_c",
        ),
        assumptions=(
            "The upright is pinned at both ends of the effective length, and bow, eccentricity and wind act to one side.",
            "Bracing and ties hold the ends of the lift. They carry the notional horizontal force and the wind.",
            "Plastic and compact tubes use the plastic modulus, up to 1.2 times the elastic one.",
        ),
        limitations=(
            "Sway of an unbraced frame needs a second-order analysis of the whole scaffold; so does a structure with an "
            "elastic critical load factor below 5.",
            "Joint looseness, couplers, base jacks, ledgers, foundations and overturning (safety factor 2.0) are not covered.",
            "Other countries have their own scaffold rules, such as JGJ 130 and EN 12811-1; they were not used here.",
        ),
        sources=(HK_CODE, MECHANICS),
        related=("mechanical/G-1203", "mechanical/G-4606"),
        formula=_formula,
    )
)
