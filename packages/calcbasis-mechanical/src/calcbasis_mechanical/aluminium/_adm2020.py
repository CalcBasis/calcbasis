"""Shared parts of the calculations to the Specification for Aluminum Structures of the Aluminum Design Manual 2020.
The provisions were read from the free errata sheets of the Aluminum Association and from published lecture slides.
Buckling constants: the form of tables B.4.1 and B.4.2, checked against published worked examples to the 2020 edition."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Param, Source

from ._aa1967 import KSI, crippling, tube_elastic, tube_limit
from ._en1999 import EPS, choice, outside, positive

ADM_NOTE = (
    "Follows the Aluminum Design Manual 2020. The 2026 edition has replaced its Part I, so check the result against the "
    "edition that your project names."
)
CONSTANTS_NOTE = (
    "The buckling constants B, D and C reproduce those of published examples to the 2020 edition and its allowable stress "
    "tables for 6351-T6 and 7005-T53. For flat and curved plates of T5 to T9 tempers in compression the reference stresses "
    "1500 and 50 000 ksi are the 1967 numbers in the new form. The printed values agree with them but do not prove them."
)

# B = lead·F·(1 + (F/reference)^power) in ksi, D = B/slope·(inner·B/E)^root, C = limit·B/D
CONSTANTS = {
    ("column", "other"): ((1.0, 1000.0, 1 / 2), (20.0, 6.0, 1 / 2), 2 / 3),
    ("plate", "other"): ((1.0, 440.0, 1 / 3), (20.0, 6.0, 1 / 2), 2 / 3),
    ("tube", "other"): ((1.0, 6500.0, 1 / 5), (3.7, 1.0, 1 / 3), None),
    ("bar", "other"): ((1.3, 340.0, 1 / 3), (20.0, 6.0, 1 / 2), 2 / 3),
    ("tube_bending", "other"): ((1.5, 6500.0, 1 / 5), (2.7, 1.0, 1 / 3), None),
    ("shear", "other"): ((1.0, 240.0, 1 / 3), (20.0, 6.0, 1 / 2), 2 / 3),
    ("column", "aged"): ((1.0, 2250.0, 1 / 2), (10.0, 1.0, 1 / 2), 0.41),
    ("plate", "aged"): ((1.0, 1500.0, 1 / 3), (10.0, 1.0, 1 / 2), 0.41),
    ("tube", "aged"): ((1.0, 50000.0, 1 / 5), (4.5, 1.0, 1 / 3), None),
    ("bar", "aged"): ((1.3, 340.0, 1 / 3), (20.0, 6.0, 1 / 2), 2 / 3),
    ("tube_bending", "aged"): ((1.5, 50000.0, 1 / 5), (2.7, 1.0, 1 / 3), None),
    ("shear", "aged"): ((1.0, 800.0, 1 / 3), (10.0, 1.0, 1 / 2), 0.41),
}

_ALUMINUM_ORG = "https://www.aluminum.org/sites/default/files/"


def _source(title, url, section, note, publisher="The Aluminum Association"):
    return Source(
        title=title,
        publisher=publisher,
        url=url,
        license_status="method_cited",
        section=section,
        note=f"{note} Method cited; text not reproduced. Read online on 2026-12-24.",
    )


def errata_may(section, note):
    return _source(
        "Aluminum Design Manual 2020, errata 1 (May 2020)",
        _ALUMINUM_ORG + "2021-11/Erratum%201_Parts%20I_II_VI_Final%20(2)_Correct%20Document.pdf",
        section,
        note,
    )


def errata_january(section, note):
    return _source(
        "Aluminum Design Manual 2020, errata 2 (January 2021)",
        _ALUMINUM_ORG + "2021-10/ADM2020_Erratum2_January2021.pdf",
        section,
        note,
    )


def errata_2015(section, note):
    return _source(
        "Aluminum Design Manual 2015, errata 1 (March 2015)",
        _ALUMINUM_ORG + "2021-10/ADM2015Errata%231.pdf",
        section,
        note,
    )


def errata_2015_3(section, note):
    return _source(
        "Aluminum Design Manual 2015, errata 3 (November 2015)",
        _ALUMINUM_ORG + "2021-10/ADM2015Errata%233version2.1.pdf",
        section,
        note,
    )


def lecture(section, note):
    return _source(
        "Designing Aluminum Structures, lecture slides (R. Kissell)",
        "https://cdn.fs.pathlms.com/oTJthtsTqW3sAlG6ZuII",
        section,
        note,
        "Trinity Consultants",
    )


def lecture_basis(section, note):
    return _source(
        "Introduction to Aluminum as a Structural Material, lecture slides (R. Kissell)",
        "https://cdn.fs.pathlms.com/6s1hNVyQG3gOdGJGJ1zQ",
        section,
        note,
        "Trinity Consultants",
    )


def example(section, note):
    return _source(
        "ADM 2020 Aluminum Member Design, example report to the Aluminum Design Manual 2020",
        "https://skyciv.com/wp-content/uploads/2026/04/ADM2020AluminumMemberDesignReport_Example_ASD.pdf",
        section,
        note,
        "SkyCiv",
    )


# Safety factor (ASD) and resistance factor (LRFD)
FACTORS = {
    "yield": (1.65, 0.90),
    "buckling": (1.65, 0.90),
    "rupture": (1.95, 0.75),
    "weld": (1.95, 0.75),
    "fastener": (2.34, 0.65),
    "screw": (3.00, 0.50),
    "beam_brace": (2.00, 0.75),
}

METHOD = choice(
    "method",
    "Design method: asd (strength over a safety factor, service loads) or lrfd (strength times a resistance factor, "
    "factored loads).",
    "asd",
    "lrfd",
    default="asd",
    default_reason="Allowable strength design; choose lrfd for factored loads.",
)
TEMPER = choice(
    "temper",
    "Temper of the alloy: aged for T5 to T9, such as 6061-T6; other for O, H and T1 to T4.",
    "aged",
    "other",
)
COMPRESSIVE_YIELD = positive("compressive_yield", "Compressive yield strength of the alloy.", "MPa", "F_cy")
TENSILE_YIELD = positive("tensile_yield", "Tensile yield strength of the alloy.", "MPa", "F_ty")
TENSILE_ULTIMATE = positive("tensile_ultimate", "Tensile strength of the alloy.", "MPa", "F_tu")
MODULUS = positive(
    "modulus",
    "Modulus of elasticity.",
    "MPa",
    "E",
    default=69637.0,
    default_reason="10 100 ksi, the value for all alloys of the specification.",
)
TENSION_FACTOR = positive(
    "tension_factor",
    "Factor k_t of the alloy: 1.25 for 2014-T6, 2219-T87, 6005-T5 and 6105-T5, 1.1 for 6066-T6 and 6070-T6, otherwise 1.",
    "1",
    "k_t",
    hard_min=1.0,
    hard_min_exclusive=False,
    hard_max=1.25,
    default=1.0,
    default_reason="Most alloys, such as 6061-T6 and 6063-T5.",
)


def optional_load(name, description, unit, symbol):
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, required=False)


def available(nominal, state, method):
    safety, resistance = FACTORS[state]
    return nominal / safety if method == "asd" else nominal * resistance


def buckling_constants(kind, temper, strength, modulus):
    """Intercept B and slope D in MPa and limit C (None for round walls) for a strength in MPa."""
    (lead, reference, power), (slope, inner, root), limit = CONSTANTS[kind, temper]
    b = lead * strength * (1.0 + (strength / KSI / reference) ** power)
    d = b / slope * (inner * b / modulus) ** root
    return b, d, None if limit is None else limit * b / d


# Elements: constants, factor on the slenderness, last branch, factor on the yield strength. The web factor m varies.
ELEMENTS = {
    "one_edge": ("plate", 5.0, "post", 1.0),
    "one_edge_elastic": ("plate", 5.0, "elastic", 1.0),
    "both_edges": ("plate", 1.6, "post", 1.0),
    "middle_stiffener": ("column", 1.0, "elastic", 1.0),
    "direct_uniform": ("plate", 1.0, "post", 1.0),
    "web_bending": ("bar", None, "post", 1.5),
    "free_edge_bending": ("bar", 3.5, "elastic", 1.5),
    "stiffened_web_bending": ("bar", 0.29, "post", 1.5),
    "direct_bending": ("bar", 1.0, "post", 1.5),
}


def element_stress(kind, ratio, temper, strength, modulus, web_factor=None):
    """Nominal stress in MPa, limits lambda_1 and lambda_2 and the name of the branch for a flat element."""
    constants, k, last, shape = ELEMENTS[kind]
    k = web_factor if k is None else k
    b, d, c = buckling_constants(constants, temper, strength, modulus)
    first = max(0.0, (b - shape * strength) / (k * d))
    k1, k2 = crippling(constants, temper)
    second = c / k if last == "elastic" else k1 * b / (k * d)
    if ratio <= first * (1.0 + EPS):
        return shape * strength, first, second, 1
    if ratio < second:
        return min(shape * strength, b - k * d * ratio), first, second, 2
    if last == "elastic":
        return pi**2 * modulus / (k * ratio) ** 2, first, second, 3
    return k2 * sqrt(b * modulus) / (k * ratio), first, second, 3


def round_stress(kind, ratio, temper, strength, modulus, calc_id):
    """The same for a round wall; ratio is R_b/t. The limits are roots of R_b/t."""
    b, d, _ = buckling_constants("tube", temper, strength, modulus)
    limit = tube_limit(b, d, modulus)
    if limit is None:
        raise outside(
            calc_id,
            "the straight line and the elastic curve for round walls do not meet for this low strength.",
            "Take the constant C_t from the design manual.",
        )
    root, second = sqrt(ratio), sqrt(limit)
    if kind == "round":
        first = (b - strength) / d
        if root <= first * (1.0 + EPS):
            return strength, first, second, 1
    else:
        upper, slope, _ = buckling_constants("tube_bending", temper, strength, modulus)
        first = (upper - b) / (slope - d)
        if root <= first:
            return upper - slope * root, first, second, 1
    if root < second:
        return b - d * root, first, second, 2
    return tube_elastic(ratio, modulus), first, second, 3


def column_stress(slenderness, temper, strength, modulus):
    """Member buckling stress of E.2 in MPa, with the limits lambda_1 and lambda_2."""
    b, d, c = buckling_constants("column", temper, strength, modulus)
    first = (b - strength) / d
    if slenderness <= first * (1.0 + EPS):
        return strength, first, c
    if slenderness < c:
        return (b - d * slenderness) * (0.85 + 0.15 * (c - slenderness) / (c - first)), first, c
    return 0.85 * pi**2 * modulus / slenderness**2, first, c


def shear_stress(kind, ratio, temper, strength, modulus):
    """Nominal shear stress of G.2, G.3 and G.4 in MPa; strength is the shear yield strength."""
    k, share = {"web": (1.25, 1.0), "one_edge": (3.0, 1.0), "pipe": (1.25, 1.3)}[kind]
    b, d, c = buckling_constants("shear", temper, strength, modulus)
    first, second = max(0.0, (share * b - strength) / (share * k * d)), c / k
    if ratio < second:
        return min(strength, share * (b - k * d * ratio)), first, second
    return min(strength, share * pi**2 * modulus / (k * ratio) ** 2), first, second
