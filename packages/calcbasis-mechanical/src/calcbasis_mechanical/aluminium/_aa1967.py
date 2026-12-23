"""Shared parts of the calculations to the Specifications for Aluminum Structures of 1967 (allowable stresses).
Formulas were read from the page images of a public online copy. They are written for ksi, so stresses are converted here."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Param, Source

from ._en1999 import EPS, bad, choice, positive

KSI = 6.894757293168361  # MPa

AA_NOTE = (
    "Follows the Specifications for Aluminum Structures of 1967, an old edition: for reference only. New work in the United "
    "States follows the current Aluminum Design Manual, with other formulas and factors."
)


def aa1967(section: str, note: str) -> Source:
    return Source(
        title="Specifications for Aluminum Structures (Aluminum Construction Manual), first edition, 1967",
        publisher="The Aluminum Association",
        license_status="method_cited",
        section=section,
        note=f"{note} Method cited; text not reproduced. Read from the public copy of the second printing (1968) at "
        "law.resource.org on 2026-12-23.",
    )


# Table 3.3.3: building and bridge
FACTORS = {"ultimate": (1.95, 2.20), "yield": (1.65, 1.85), "appearance": (1.20, 1.35)}

STRUCTURE = choice(
    "structure",
    "Kind of structure, which sets the factors of safety.",
    "building",
    "bridge",
    default="building",
    default_reason="Buildings and similar structures; bridges need larger factors.",
)
TEMPER = choice(
    "temper",
    "Temper of the alloy: aged for T5 to T9, such as 6061-T6; other for O, H and T1 to T4.",
    "aged",
    "other",
)
COMPRESSIVE_YIELD = positive("compressive_yield", "Compressive yield strength of the alloy, minimum.", "MPa", "F_cy")
TENSILE_YIELD = positive("tensile_yield", "Tensile yield strength of the alloy, minimum.", "MPa", "F_ty")
TENSILE_ULTIMATE = positive("tensile_ultimate", "Tensile strength of the alloy, minimum.", "MPa", "F_tu")
SHEAR_YIELD = positive("shear_yield", "Shear yield strength of the alloy, minimum.", "MPa", "F_sy")
MODULUS = positive(
    "modulus",
    "Compressive modulus of elasticity.",
    "MPa",
    "E",
    default=69637.0,
    default_reason="10 100 ksi, the value of the specification for alloys 6061 and 6063.",
)
WELDED_YIELD = positive(
    "welded_yield",
    "Compressive yield strength across a butt weld, only for metal within 1 inch (25.4 mm) of a weld.",
    "MPa",
    "F_cyw",
    required=False,
)
TENSION_FACTOR = positive(
    "tension_factor",
    "Factor on the tensile strength: 1.25 for alloy 2014-T6, otherwise 1.0.",
    "1",
    "k_t",
    hard_min=1.0,
    hard_min_exclusive=False,
    hard_max=1.25,
    default=1.0,
    default_reason="All listed alloys except 2014-T6.",
)
STRESS = Param(
    "stress",
    "Calculated stress, to compare with the allowable one.",
    unit="MPa",
    symbol="f",
    hard_min=0.0,
    required=False,
)

# Tables 3.3.4a and 3.3.4b: (intercept: factor, divisor, exponent), (slope: divisor, factor under the root, exponent)
CONSTANTS = {
    ("column", "other"): ((1.0, 1000.0**0.5, 1 / 2), (20.0, 6.0, 1 / 2), 2 / 3),
    ("plate", "other"): ((1.0, 7.6, 1 / 3), (20.0, 6.0, 1 / 2), 2 / 3),
    ("tube", "other"): ((1.0, 5.8, 1 / 5), (3.7, 1.0, 1 / 3), None),
    ("bar", "other"): ((1.3, 7.0, 1 / 3), (20.0, 6.0, 1 / 2), 2 / 3),
    ("tube_bending", "other"): ((1.5, 5.8, 1 / 5), (2.7, 1.0, 1 / 3), None),
    ("shear", "other"): ((1.0, 6.2, 1 / 3), (20.0, 6.0, 1 / 2), 2 / 3),
    ("column", "aged"): ((1.0, 2250.0**0.5, 1 / 2), (10.0, 1.0, 1 / 2), 0.41),
    ("plate", "aged"): ((1.0, 11.4, 1 / 3), (10.0, 1.0, 1 / 2), 0.41),
    ("tube", "aged"): ((1.0, 8.7, 1 / 5), (4.5, 1.0, 1 / 3), None),
    ("bar", "aged"): ((1.3, 7.0, 1 / 3), (20.0, 6.0, 1 / 2), 2 / 3),
    ("tube_bending", "aged"): ((1.5, 8.7, 1 / 5), (2.7, 1.0, 1 / 3), None),
    ("shear", "aged"): ((1.0, 9.3, 1 / 3), (10.0, 1.0, 1 / 2), 0.41),
}

# Table 3.3.6. specification: constants, factor on the ratio, form of the last branch, factor of safety there, factor on yield
RULES = {
    "7": ("column", 1.0, "elastic", "ultimate", 1.0),
    "8": ("plate", 5.1, "elastic", "ultimate", 1.0),
    "9": ("plate", 1.6, "crippling", "ultimate", 1.0),
    "10": ("tube", 1.0, "tube", "ultimate", 1.0),
    "11": ("column", 1 / 1.2, "elastic", "yield", 1.0),
    "12": ("tube_bending", 1.0, "tube", "yield", 1.17),
    "13": ("bar", 2.3, "elastic", "yield", 1.3),
    "14": ("column", 1.6, "elastic", "yield", 1.0),
    "15": ("plate", 5.1, "crippling", "yield", 1.0),
    "16": ("plate", 1.6, "crippling", "yield", 1.0),
    "17": ("bar", 3.5, "elastic", "yield", 1.3),
    "18": ("bar", 0.67, "crippling", "yield", 1.3),
    "19": ("bar", 0.29, "crippling", "yield", 1.3),
    "20": ("shear", 1.25, "elastic", "yield", 1.0),
    "21": ("shear", 1.25, "elastic", "appearance", 1.0),
}
COLUMN_RULES = ("7", "8", "9", "10")


def factor(kind, structure):
    return FACTORS[kind][0 if structure == "building" else 1]


def buckling_constants(kind, temper, strength, modulus):
    """Intercept B and slope D in MPa and limit C (None for tubes) for a strength in MPa."""
    (lead, divisor, power), (slope, inner, root), limit = CONSTANTS[kind, temper]
    f, young = strength / KSI, modulus / KSI
    b = lead * f * (1.0 + f**power / divisor)
    d = b / slope * (inner * b / young) ** root
    return b * KSI, d * KSI, None if limit is None else limit * b / d


def crippling(kind, temper):
    """k_1 and k_2."""
    return (0.35, 2.27) if temper == "aged" and kind == "plate" else (0.50, 2.04)


def tube_elastic(ratio, modulus):
    return pi**2 * modulus / (16.0 * ratio * (1.0 + sqrt(ratio) / 35.0) ** 2)


def tube_limit(b, d, modulus):
    """R/t where the straight line meets the elastic curve of tubes, by bisection."""
    low, high = 1.0, (b / d) ** 2
    if b - d * sqrt(low) > tube_elastic(low, modulus):
        raise bad("No limit is found for this tube.", "Check the strength and the modulus.")
    # the line lies above the curve somewhere in the middle; take the first crossing from the left
    steps = 4000
    x0 = low
    for i in range(1, steps + 1):
        x1 = low * (high / low) ** (i / steps)
        if b - d * sqrt(x1) >= tube_elastic(x1, modulus):
            for _ in range(80):
                mid = 0.5 * (x0 + x1)
                if b - d * sqrt(mid) >= tube_elastic(mid, modulus):
                    x1 = mid
                else:
                    x0 = mid
            return x1
        x0 = x1
    return None


def allowable(rule, ratio, v, strength=None, tensile=None, welded=None):
    """Allowable stress in MPa and the limits S_1 and S_2 of a specification of table 3.3.6 at a slenderness ratio.
    S_1 is None when the first branch reaches the last one."""
    kind, k, last, safety, shape = RULES[rule]
    temper, modulus, structure = v["temper"], v["modulus"], v["structure"]
    strength = v["compressive_yield"] if strength is None else strength
    n, n_y = factor(safety, structure), factor("yield", structure)
    k_c = (1.12 if temper == "aged" else 1.10) if rule in COLUMN_RULES else 1.0
    base = strength if tensile is None else min(strength, tensile)
    if welded is not None and welded <= 0.9 * strength:
        first = shape * welded / n_y
        if last == "tube":
            base, temper = welded, "other"
    else:
        first = shape * strength / (k_c * n_y)
    b, d, c = buckling_constants(kind, temper, base, modulus)
    root = rule in ("10", "12", "14")

    if last == "tube":
        line = lambda x: (b - d * sqrt(x)) / n  # noqa: E731
        if rule == "12":
            column = buckling_constants(
                "tube", temper, welded if temper == "other" and base == welded else strength, modulus
            )
            n_u = factor("ultimate", structure)
            share = n_u / n
            second = ((share * b - column[0]) / (share * d - column[1])) ** 2
            end = lambda x: allowable("10", x, v, strength, None, welded)[0]  # noqa: E731
        else:
            second = tube_limit(b, d, modulus)
            end = lambda x: tube_elastic(x, modulus) / n  # noqa: E731
        s1 = max(0.0, (b - n * first) / d) ** 2
    else:
        slender = (lambda x: k * sqrt(x)) if root else (lambda x: k * x)
        back = (lambda y: (y / k) ** 2) if root else (lambda y: y / k)
        line = lambda x: (b - d * slender(x)) / n  # noqa: E731
        if last == "elastic":
            limit = c
            end = lambda x: pi**2 * modulus / (n * slender(x) ** 2)  # noqa: E731
            cross = sqrt(pi**2 * modulus / (n * first))
        else:
            k1, k2 = crippling(kind, temper)
            limit = k1 * b / d
            end = lambda x: k2 * sqrt(b * modulus) / (n * slender(x))  # noqa: E731
            cross = k2 * sqrt(b * modulus) / (n * first)
        second = back(limit)
        s1 = back(max(0.0, (b - n * first) / d))
        if s1 >= second:
            s1, second = None, back(cross)
    if s1 is not None and ratio <= s1 * (1.0 + EPS):
        return first, s1, second
    if ratio < second:
        return first if s1 is None else min(first, line(ratio)), s1, second
    return min(first, end(ratio)), s1, second


def compare(ctx, out, stress, allowed, what="stress"):
    if stress is not None:
        out["utilization"] = stress / allowed
        if out["utilization"] > 1.0 + EPS:
            ctx.warn("limit_exceeded", f"The {what} is above the allowable value.")
