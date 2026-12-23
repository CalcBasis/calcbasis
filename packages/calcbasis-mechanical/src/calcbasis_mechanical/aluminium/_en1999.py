"""Shared parts of the aluminium calculations to EN 1999-1-1:2007 with amendment A1:2009. Factors and small tables were
read from the page images of a public online copy."""

from __future__ import annotations

from dataclasses import replace
from math import pi, sin, sqrt

from calcbasis import Source

from ._gb50429 import EPS, POISSON, bad, choice, load, need, outside, passes, positive  # noqa: F401  (re-exported)

YOUNG, SHEAR = 70000.0, 27000.0  # 3.2.5, MPa

EN_NOTE = (
    "Based on EN 1999-1-1:2007 with amendment A1:2009. A newer edition (EN 1999-1-1:2023) exists, and national annexes "
    "may change the partial factors. Check which edition applies to your project."
)

# Table 6.2, limits of beta/eps for classes 1, 2 and 3; key (part, buckling class, welds)
LIMITS = {
    ("internal", "A", "no"): (11.0, 16.0, 22.0),
    ("internal", "A", "yes"): (9.0, 13.0, 18.0),
    ("internal", "B", "no"): (13.0, 16.5, 18.0),
    ("internal", "B", "yes"): (10.0, 13.5, 15.0),
    ("outstand", "A", "no"): (3.0, 4.5, 6.0),
    ("outstand", "A", "yes"): (2.5, 4.0, 5.0),
    ("outstand", "B", "no"): (3.5, 4.5, 5.0),
    ("outstand", "B", "yes"): (3.0, 3.5, 4.0),
}
# Table 6.3, constants C1 and C2
LOCAL = {
    ("internal", "A", "no"): (32.0, 220.0),
    ("internal", "A", "yes"): (29.0, 198.0),
    ("internal", "B", "no"): (29.0, 198.0),
    ("internal", "B", "yes"): (25.0, 150.0),
    ("outstand", "A", "no"): (10.0, 24.0),
    ("outstand", "A", "yes"): (9.0, 20.0),
    ("outstand", "B", "no"): (9.0, 20.0),
    ("outstand", "B", "yes"): (8.0, 16.0),
}
FLEXURAL = {"A": (0.20, 0.10), "B": (0.32, 0.00)}  # table 6.6, alpha and lambda_0
TORSIONAL = {"general": (0.35, 0.4), "radiating": (0.20, 0.6)}  # table 6.7
LATERAL = {"class_1_2": (0.10, 0.6), "class_3_4": (0.20, 0.4)}  # 6.3.2.2(2)


def en1999(section: str, note: str) -> Source:
    return Source(
        title="EN 1999-1-1:2007+A1:2009, Eurocode 9: Design of aluminium structures, general structural rules",
        publisher="CEN",
        license_status="method_cited",
        section=section,
        note=note + " Method cited; text not reproduced. Read from page images of a public online copy on 2026-12-23.",
    )


def reduction(slenderness, imperfection, plateau):
    """Reduction factor of (6.50) and (6.56)."""
    phi = 0.5 * (1.0 + imperfection * (slenderness - plateau) + slenderness**2)
    root = phi * phi - slenderness**2
    if slenderness <= plateau or root <= 0.0:
        return 1.0
    return min(1.0, 1.0 / (phi + sqrt(root)))


def local_factor(part, buckling_class, welds, relative, unsymmetrical=False):
    """rho_c of 6.1.5 for relative = beta/eps."""
    if relative <= LIMITS[part, buckling_class, welds][2] * (1.0 + EPS):
        return 1.0
    first, second = LOCAL[part, buckling_class, welds]
    share = min(1.0, first / relative - second / relative**2)
    return min(share, 120.0 / relative**2) if unsymmetrical else share


def weld_kappa(buckling_class, slenderness, haz_area, area, haz_factor):
    """kappa of table 6.5 for flexural buckling of members with lengthwise welds."""
    if haz_area <= 0.0:
        return 1.0
    if buckling_class == "A":
        share = 1.0 - haz_area * (1.0 - haz_factor) / area
        power = slenderness ** (1.3 * (1.0 - slenderness)) if slenderness > 0.0 else 0.0
        return min(1.0, 1.0 - (1.0 - share) * 10.0**-slenderness - (0.05 + 0.1 * share) * power)
    if slenderness <= 0.2:
        return 1.0
    return min(
        1.0,
        1.0 + 0.04 * (4.0 * slenderness) ** (0.5 - slenderness) - 0.22 * slenderness ** (1.4 * (1.0 - slenderness)),
    )


def euler(inertia, length):
    """Critical force in kN for a second moment of area in mm**4 and a buckling length in mm."""
    return pi**2 * YOUNG * inertia / length**2 / 1.0e3


CLASS = choice(
    "buckling_class",
    "Buckling class of the alloy and temper, table 3.2: A for most alloys in temper T6, B for most others.",
    "A",
    "B",
)
WELDS = choice(
    "welds",
    "yes if the part has a weld at an edge or within its width.",
    "no",
    "yes",
    default="no",
    default_reason="Extruded parts have no welds.",
)
PART = choice("part", "internal if held along both edges, outstand if one edge is free.", "internal", "outstand")
PROOF = positive("proof_strength", "0.2 % proof strength, characteristic value.", "MPa", "f_o")
ULTIMATE = positive("ultimate_strength", "Tensile strength, characteristic value.", "MPa", "f_u")
RHO_O = positive(
    "haz_proof_factor", "Factor on the proof strength in the soft zone, table 3.2 (A-1203).", "1", "ρ_o", hard_max=1.0
)
RHO_U = positive(
    "haz_ultimate_factor",
    "Factor on the tensile strength in the soft zone, table 3.2 (A-1203).",
    "1",
    "ρ_u",
    hard_max=1.0,
)


def _factor(name, description, symbol, value):
    return positive(
        name,
        description,
        "1",
        symbol,
        hard_min=1.0,
        hard_min_exclusive=False,
        hard_max=2.0,
        default=value,
        default_reason="Recommended value; a national annex may set another.",
    )


GAMMA_1 = _factor("gamma_m1", "Partial factor for yielding and buckling.", "γ_M1", 1.10)
GAMMA_2 = _factor("gamma_m2", "Partial factor for fracture, bolts and bearing.", "γ_M2", 1.25)
GAMMA_W = _factor("gamma_mw", "Partial factor for welds.", "γ_Mw", 1.25)


def optional(param):
    return replace(param, required=False)


def check_strengths(v):
    if v["ultimate_strength"] < v["proof_strength"] * (1.0 - EPS):
        raise bad("The tensile strength is below the proof strength.", "Check the two strengths.")


ACROSS = (
    positive(
        "local_weld_factor",
        "Factor for one weld across the member (A-1203); without such a weld leave it out.",
        "1",
        "ω_0",
        hard_max=1.0,
        required=False,
    ),
    load(
        "weld_distance",
        "Distance from that weld to the nearest pinned end or point of contraflexure of the buckled shape. Without a "
        "value the weld is taken at the middle.",
        "mm",
        "x_s",
        required=False,
    ),
)


def across_factor(chi, local, distance, length):
    """omega_x of (6.65); distance None stands for the middle of the buckling length."""
    if distance is None:
        return local
    return local / (chi + (1.0 - chi) * sin(pi * distance / length))


def _shape(name, axis, symbol):
    return positive(
        name,
        f"Shape factor for bending about the {axis} axis (A-3101), for the better exponents. Without it the safe "
        "exponents apply.",
        "1",
        symbol,
        hard_max=3.0,
        required=False,
    )


SHAPES = (_shape("shape_factor_y", "y", "α_y"), _shape("shape_factor_z", "z", "α_z"))
LOCAL_FACTOR = positive(
    "local_weld_factor",
    "Factor for a weld or holes at the checked section (A-1203 or A-2205).",
    "1",
    "ω_0",
    hard_max=1.0,
    default=1.0,
    default_reason="No weld across the member and no open holes.",
)
FORCES = (
    load("force", "Design axial force.", "kN", "N_Ed"),
    load("moment_y", "Design moment about the y axis (strong axis).", "kN*m", "M_y"),
    load(
        "moment_z",
        "Design moment about the z axis (weak axis).",
        "kN*m",
        "M_z",
        default=0.0,
        default_reason="Bending about one axis.",
    ),
)
RESISTANCES = (
    positive("axial_resistance", "Resistance of the section to the axial force (A-2201).", "kN", "N_Rd"),
    positive("moment_resistance_y", "Bending resistance about the y axis (A-3101).", "kN*m", "M_y,Rd"),
    positive(
        "moment_resistance_z",
        "Bending resistance about the z axis; needed with a moment about it.",
        "kN*m",
        "M_z,Rd",
        required=False,
    ),
)


def between(value, low, high):
    return min(high, max(low, value))


def open_exponents(v, cap=None):
    """eta_0, gamma_0 and xi_0 of (6.42); shape factors no larger than cap."""
    ay, az = v["shape_factor_y"], v["shape_factor_z"]
    if cap is not None:
        ay, az = (None if a is None else min(a, cap) for a in (ay, az))
    eta = 1.0 if ay is None or az is None else between(ay**2 * az**2, 1.0, 2.0)
    gamma = 1.0 if az is None else between(az**2, 1.0, 1.56)
    xi = 1.0 if ay is None else between(ay**2, 1.0, 1.56)
    return eta, gamma, xi


def moment_ratios(v):
    """M_y/M_y,Rd and M_z/M_z,Rd without local factors."""
    weak = v["moment_z"]
    if weak > 0.0:
        weak /= need(v, "moment_resistance_z", "A moment about the z axis")
    return v["moment_y"] / v["moment_resistance_y"], weak


def shear_coefficient(length, depth):
    """Shear buckling coefficient of (6.127) and (6.128) without lengthwise stiffeners."""
    share = (depth / length) ** 2
    return 5.34 + 4.0 * share if length >= depth else 4.0 + 5.34 * share


def web_eta(proof, ultimate):
    """eta of table 6.13."""
    return min(1.2, 0.7 + 0.35 * ultimate / proof)


def shear_reduction(slenderness, eta, rigid):
    """rho_v of table 6.13."""
    if slenderness <= 0.83 / eta:
        return eta
    if rigid and slenderness >= 0.937:
        return 2.3 / (1.66 + slenderness)
    return 0.83 / slenderness
