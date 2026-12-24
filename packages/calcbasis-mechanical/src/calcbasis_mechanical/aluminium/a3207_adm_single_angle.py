"""mechanical/A-3207 — bending of single angles (Aluminum Design Manual 2020)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, Param, register

from ._adm2020 import (
    ADM_NOTE,
    COMPRESSIVE_YIELD,
    CONSTANTS_NOTE,
    METHOD,
    MODULUS,
    TEMPER,
    TENSILE_YIELD,
    available,
    buckling_constants,
    errata_2015_3,
    errata_january,
    errata_may,
    optional_load,
)
from ._en1999 import EPS, bad, choice, need, outside, passes, positive

CALC_ID = "mechanical/A-3207"
STATES = ("local", "yield", "lateral")


def _local(tip, ratio, v, section):
    """Nominal moment of F.5a: a leg with its tip in compression, or a leg in uniform compression."""
    kind, k, shape = ("bar", 4.0, 1.5) if tip else ("plate", 5.0, 1.0)
    b, d, c = buckling_constants(kind, v["temper"], v["compressive_yield"], v["modulus"])
    first, second = max(0.0, (b - shape * v["compressive_yield"]) / (k * d)), c / k
    top = shape * v["compressive_yield"]
    if ratio <= first * (1.0 + EPS):
        return top * section
    if ratio < second:
        return min(top, b - k * d * ratio) * section
    return pi**2 * v["modulus"] / (k * ratio) ** 2 * section


def _lateral(elastic, first_yield):
    if elastic <= first_yield:
        return (0.92 - 0.17 * elastic / first_yield) * elastic
    return min(1.3, 1.92 - 1.17 * sqrt(first_yield / elastic)) * first_yield


def _elastic(v, tip):
    """Elastic lateral-torsional buckling moment of F.5.1 and F.5.2, N·mm."""
    length = need(v, "unbraced_length", "Lateral-torsional buckling")
    b, t, modulus, factor = v["leg"], v["thickness"], v["modulus"], v["moment_factor"]
    if v["axis"] == "major":
        why = "Bending about the major axis"
        area, radius = need(v, "area", why), need(v, "radius_minor", why)
        term = 4.4 * v["asymmetry"] * radius / (length * t)
        return 9.0 * modulus * area * radius * t * factor / (8.0 * length) * (sqrt(1.0 + term**2) + term)
    share = 0.73 if v["restraint"] == "at_largest_moment" else 0.58
    root = sqrt(1.0 + 0.88 * (length * t / b**2) ** 2)
    return share * modulus * b**4 * t * factor / length**2 * (root - 1.0 if tip else root + 1.0)


def _formula(v, ctx):
    axis, restraint = v["axis"], v["restraint"]
    if v["leg"] <= v["thickness"]:
        raise bad("The leg is not longer than the thickness.", "Enter the full leg and its thickness.")
    ratio, tip = v["leg"] / v["thickness"], v["tip"] == "compression"
    if axis == "geometric" and restraint != "continuous" and v["legs"] == "unequal":
        raise outside(
            CALC_ID,
            "an angle with unequal legs and without continuous restraint does not bend about an axis along a leg.",
            "Split the moment into the two principal axes and check each one.",
        )
    reduction = 0.8 if axis == "geometric" and restraint == "none" else 1.0
    compressed, stretched = reduction * v["modulus_compression"], reduction * v["modulus_tension"]
    first_yield = min(compressed * v["compressive_yield"], stretched * v["tensile_yield"])
    nominal = {}
    if axis == "geometric":
        if tip or restraint != "none":
            nominal["local"] = _local(tip, ratio, v, compressed)
        if not tip or restraint != "none":
            nominal["yield"] = 1.5 * first_yield
        lateral = restraint != "continuous"
    elif axis == "major":
        nominal["local"] = _local(True, ratio, v, compressed)
        lateral = True
    else:
        nominal["yield"] = 1.5 * first_yield
        if tip:
            nominal["local"] = _local(True, ratio, v, compressed)
        lateral = False
    out = {"first_yield_moment": first_yield / 1.0e6, "slenderness": ratio}
    if lateral:
        elastic = _elastic(v, tip)
        nominal["lateral"] = _lateral(elastic, first_yield)
        out["elastic_moment"] = elastic / 1.0e6
    governing = min(nominal, key=nominal.get)
    for state, moment in nominal.items():
        out[f"{state}_moment"] = moment / 1.0e6
    out["nominal_moment"] = nominal[governing] / 1.0e6
    out["available_moment"] = available(nominal[governing], "buckling", v["method"]) / 1.0e6
    out["governing"] = 1 + STATES.index(governing)
    if v["moment"] is not None:
        out["utilization"] = v["moment"] / out["available_moment"]
        passes(ctx, out["utilization"], "The angle")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending of single aluminium angles (US manual 2020)",
        version="1.0.0",
        summary=(
            "Moment that a single aluminium angle may carry about an axis along a leg or about a principal axis: local "
            "buckling, yielding and lateral-torsional buckling, by the Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum single angle bending ADM F.5",
            "aluminum angle flexural strength leg tip in compression",
            "aluminum angle lateral-torsional buckling principal axis",
            "角铝 受弯承载力 美标",
            "铝合金 单角铝 抗弯 侧扭屈曲",
        ),
        inputs=(
            choice(
                "axis",
                "Axis of bending: geometric (along a leg), major or minor (principal axes).",
                "geometric",
                "major",
                "minor",
            ),
            choice(
                "tip",
                "Stress at the tip of the leg that stands up from the axis, or at the tips for the minor axis: compression or "
                "tension. For the major axis one tip is always in compression.",
                "compression",
                "tension",
            ),
            choice(
                "restraint",
                "For the geometric axis: continuous restraint against twisting and moving sideways, at_largest_moment only, or "
                "none between the ends.",
                "continuous",
                "at_largest_moment",
                "none",
                default="none",
                default_reason="The angle is held at its ends only.",
            ),
            choice("legs", "Legs of the angle: equal or unequal.", "equal", "unequal"),
            positive("leg", "Full width of the leg with the compressed tip, or of the leg in compression.", "mm", "b"),
            positive("thickness", "Thickness of the legs.", "mm", "t"),
            positive("modulus_compression", "Elastic section modulus for the compressed edge.", "mm**3", "S_c"),
            positive("modulus_tension", "Elastic section modulus for the edge in tension.", "mm**3", "S_t"),
            positive("unbraced_length", "Length between braces.", "mm", "L_b", required=False),
            positive(
                "moment_factor",
                "Moment factor C_b (A-3206), at most 1.5 for angles.",
                "1",
                "C_b",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=1.5,
                default=1.0,
                default_reason="Constant moment, on the safe side.",
            ),
            positive("area", "For the major axis: area of the angle.", "mm**2", "A_g", required=False),
            positive(
                "radius_minor",
                "For the major axis: radius of gyration about the minor axis.",
                "mm",
                "r_z",
                required=False,
            ),
            Param(
                "asymmetry",
                "For the major axis: coefficient β_w, 0 for equal legs, positive with the short leg in compression, negative "
                "with the long leg.",
                unit="mm",
                symbol="β_w",
                default=0.0,
                default_reason="Angle with equal legs.",
            ),
            TEMPER,
            COMPRESSIVE_YIELD,
            TENSILE_YIELD,
            MODULUS,
            METHOD,
            optional_load("moment", "Bending moment.", "kN*m", "M_r"),
        ),
        outputs=(
            Output("available_moment", "Moment that the angle may carry.", "kN*m", "M_a"),
            Output("nominal_moment", "Nominal moment.", "kN*m", "M_n"),
            Output("local_moment", "Nominal moment for local buckling.", "kN*m", "M_nL"),
            Output("yield_moment", "Nominal moment for yielding.", "kN*m", "M_nY"),
            Output("lateral_moment", "Nominal moment for lateral-torsional buckling.", "kN*m", "M_nT"),
            Output("governing", "What governs: 1 local, 2 yielding, 3 lateral-torsional buckling.", "1", "n"),
            Output("utilization", "Moment over strength.", "1", "U"),
            Output("elastic_moment", "Elastic lateral-torsional buckling moment.", "kN*m", "M_e", intermediate=True),
            Output("first_yield_moment", "Moment at first yield.", "kN*m", "M_y", intermediate=True),
            Output("slenderness", "Leg over thickness.", "1", "λ", intermediate=True),
        ),
        formulas=(
            "λ = b/t, M_y = min(S_c·F_cy, S_t·F_ty); S_c and S_t times 0.8 for geometric axis without restraint",
            "M_nL = S_c·min(1.5·F_cy, B_br − 4·D_br·λ), π²·E·S_c/(4·λ)² for λ ≥ C_br/4 (tip in compression)",
            "M_nL = S_c·min(F_cy, B_p − 5·D_p·λ), π²·E·S_c/(5·λ)² for λ ≥ C_p/5 (leg in uniform compression)",
            "M_nY = 1.5·M_y",
            "M_nT = (0.92 − 0.17·M_e/M_y)·M_e for M_e ≤ M_y; min(1.92 − 1.17·sqrt(M_y/M_e), 1.3)·M_y for M_e > M_y",
            "M_e = c·E·b⁴·t·C_b/L_b²·(sqrt(1 + 0.88·(L_b·t/b²)²) ∓ 1), c = 0.73 (at_largest_moment), 0.58 (none)",
            "M_e = 9·E·A_g·r_z·t·C_b/(8·L_b)·(sqrt(1 + w²) + w), w = 4.4·β_w·r_z/(L_b·t) (major)",
            "M_n = min(M_nL, M_nY, M_nT) of those that apply",
            "M_a = M_n/1.65 (asd), 0.90·M_n (lrfd)",
            "U = M_r/M_a",
        ),
        assumptions=(
            ADM_NOTE,
            CONSTANTS_NOTE,
            "In the January 2021 errata the row for inelastic buckling of a leg with its tip in compression has B_p and D_p. "
            "The November 2015 errata, the limits and the text below the table have B_br and D_br, which are used here.",
            "Minus 1 in M_e applies with the tip in compression, plus 1 with the tip in tension.",
        ),
        limitations=(
            "Bending only. With axial compression, split the moment into the principal axes and use A-4203.",
            "For unequal legs take β_w from the commentary of the manual or work it out.",
            "Metal without welds.",
        ),
        sources=(
            errata_january("F.5 to F.5.1", "Local buckling, yielding, lateral-torsional buckling."),
            errata_2015_3("F.5", "Constants for a leg with its tip in compression."),
            errata_may("F.5.1, F.5.2", "Elastic moments for the geometric and principal axes."),
        ),
        related=("mechanical/A-3205", "mechanical/A-3206", "mechanical/A-4203"),
        formula=_formula,
    )
)
