"""mechanical/M-1503 — buckling of a machine column: Euler, Johnson and secant formula."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._drive import positive
from ._strength import MODULUS, bisect, optional, ring

CALC_ID = "mechanical/M-1503"
EULER = Source(
    title="Buckling of a straight bar",
    license_status="own_derivation",
    note="Euler's load from the bending equation of the bar. Short bars follow the parabola that starts at the yield strength "
    "and touches Euler's curve at half the yield strength (J. B. Johnson). The secant formula is the exact elastic solution "
    "for a load that acts off centre at both ends. The length factor 0.699 is π divided by the first root 4.4934 of tan x = x.",
)
LENGTH_FACTOR = {
    "both_pinned": 1.0,
    "fixed_pinned": math.pi / 4.493409457909064,
    "both_fixed": 0.5,
    "fixed_free": 2.0,
    "fixed_guided": 1.0,
}


def _critical(slenderness: float, modulus: float, yielding: float) -> float:
    if slenderness >= math.sqrt(2.0 * math.pi**2 * modulus / yielding):
        return math.pi**2 * modulus / slenderness**2
    return yielding - (yielding * slenderness / (2.0 * math.pi)) ** 2 / modulus


def _secant(load: float, area: float, gyration: float, effective: float, edge: float, modulus: float, off: float):
    """Largest stress for a load in N; infinite at and above Euler's load."""
    angle = effective / (2.0 * gyration) * math.sqrt(load / (area * modulus))
    if angle >= math.pi / 2.0:
        return math.inf
    return load / area * (1.0 + off * edge / gyration**2 / math.cos(angle))


def _load(outer: float, inner: float, v, effective: float) -> float:
    """Load in N that the column carries without safety factor."""
    modulus, yielding, off = v["elastic_modulus"], v["yield_strength"], v["eccentricity"]
    area, second = ring(outer, inner)
    gyration = math.sqrt(second / area)
    straight = area * _critical(effective / gyration, modulus, yielding)
    if off == 0.0:
        return straight
    top = min(area * yielding, math.pi**2 * modulus * second / effective**2)
    bent = bisect(
        lambda f: _secant(f, area, gyration, effective, outer / 2.0, modulus, off) - yielding, top * 1e-9, top
    )
    return min(straight, bent)


def _formula(v, ctx):
    outer, inner = v["outer_diameter"], v["inner_diameter"]
    modulus, yielding = v["elastic_modulus"], v["yield_strength"]
    factor = LENGTH_FACTOR[v["ends"]] if v["length_factor"] is None else v["length_factor"]
    effective = factor * v["length"]
    area, second = ring(outer, inner)
    gyration = math.sqrt(second / area)
    slenderness = effective / gyration
    limit = math.sqrt(2.0 * math.pi**2 * modulus / yielding)
    load = _load(outer, inner, v, effective)
    safety = v["safety_factor"]
    force = v["force"] * 1e3
    out = {
        "critical_load": load / 1e3,
        "allowable_load": load / safety / 1e3,
        "safety_factor_result": load / force,
        "utilization": force * safety / load,
        "critical_stress": _critical(slenderness, modulus, yielding),
        "slenderness": slenderness,
        "limit_slenderness": limit,
        "effective_length": effective,
        "euler_load": math.pi**2 * modulus * second / effective**2 / 1e3,
    }
    if v["eccentricity"] > 0.0:
        peak = _secant(force, area, gyration, effective, outer / 2.0, modulus, v["eccentricity"])
        if math.isfinite(peak):
            out["largest_stress"] = peak
    share = inner / outer
    high = outer
    while _load(high, share * high, v, effective) < safety * force:
        high *= 2.0
        if high > 1e7:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: no diameter below 10 km carries the load.",
                hint="Check force and yield strength.",
            )
    out["required_diameter"] = bisect(lambda d: _load(d, share * d, v, effective) - safety * force, high * 1e-6, high)
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("column_too_weak", "The column does not reach the wanted safety factor.")
    if slenderness > 200.0:
        ctx.warn(
            "very_slender",
            "The slenderness is above 200; small side loads and vibrations matter more than the buckling load.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buckling of rods and machine columns",
        version="1.0.0",
        summary="Buckling load of a round or tubular rod by Euler and Johnson, with an off-centre load by the secant formula, and the "
        "diameter for a wanted safety factor.",
        keywords=(
            "column buckling",
            "euler johnson",
            "push rod buckling",
            "secant formula",
            "connecting rod buckling",
            "压杆稳定",
            "推杆失稳",
            "欧拉公式",
            "约翰逊公式",
            "偏心压杆",
        ),
        inputs=(
            positive("force", "Compressive force.", "kN", "F"),
            positive("length", "Length of the rod between its supports.", "mm", "L"),
            positive("outer_diameter", "Outside diameter.", "mm", "d"),
            Param(
                "inner_diameter",
                "Bore of a tube.",
                unit="mm",
                symbol="d_i",
                default=0.0,
                default_reason="solid rod",
                hard_min=0.0,
            ),
            Param(
                "ends",
                "How the ends are held. fixed_guided: one end fixed, the other cannot turn but can move sideways.",
                kind="choice",
                choices=tuple(LENGTH_FACTOR),
                default="both_pinned",
                default_reason="the usual safe assumption for rods with joints",
            ),
            optional("length_factor", "Length factor, in place of the one for the ends.", None, "K"),
            positive("yield_strength", "Yield strength.", "MPa", "R_e"),
            MODULUS,
            Param(
                "eccentricity",
                "Distance of the load from the axis at both ends.",
                unit="mm",
                symbol="e",
                default=0.0,
                default_reason="central load",
                hard_min=0.0,
            ),
            Param(
                "safety_factor",
                "Wanted safety factor against buckling.",
                symbol="S",
                default=3.0,
                default_reason="a common value for machine parts; set your own",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("critical_load", "Load at which the rod fails.", "kN", "F_c"),
            Output("allowable_load", "Load with the wanted safety factor.", "kN", "F_zul"),
            Output("safety_factor_result", "Safety factor at the given force.", "1", "S_F"),
            Output("utilization", "Force over allowable load.", "1", "u"),
            Output(
                "required_diameter", "Outside diameter for the wanted safety factor, same bore ratio.", "mm", "d_req"
            ),
            Output("largest_stress", "Largest stress with the off-centre load.", "MPa", "σ_max"),
            Output("critical_stress", "Buckling stress for a central load.", "MPa", "σ_c"),
            Output("slenderness", "Slenderness.", "1", "λ"),
            Output("limit_slenderness", "Slenderness at which Euler begins to hold.", "1", "λ_1"),
            Output("effective_length", "Effective length.", "mm", "L_e"),
            Output("euler_load", "Euler load.", "kN", "F_E"),
        ),
        formulas=(
            "L_e = K·L, i = √(I/A), λ = L_e/i, λ_1 = √(2·π²·E/R_e)",
            "λ ≥ λ_1: σ_c = π²·E/λ²",
            "λ < λ_1: σ_c = R_e − (R_e·λ/(2·π))²/E",
            "e = 0: F_c = A·σ_c; e > 0: F_c = min(A·σ_c, F at σ_max = R_e)",
            "σ_max = F/A·(1 + (e·d/(2·i²))/cos((λ/2)·√(F/(E·A))))",
            "F_zul = F_c/S, S_F = F_c/F, F_E = π²·E·I/L_e²",
            "K = 1 (pinned), 0.699 (fixed and pinned), 0.5 (fixed), 2 (free end)",
        ),
        assumptions=(
            "Straight rod with constant round section and an elastic, ductile material.",
            "The load keeps its direction while the rod bends.",
        ),
        limitations=(
            "For steel structures use the column curves of the building codes, which include crookedness and residual stress.",
            "Fully fixed ends are rare in machines. Take pinned ends if in doubt.",
            "Local buckling of thin tubes and side loads are not included.",
        ),
        checks=(
            Check(
                "bore_smaller_than_rod",
                "hard",
                "The bore must be smaller than the outside diameter (d_i < d).",
                lambda v: v["inner_diameter"] < v["outer_diameter"],
            ),
        ),
        sources=(EULER,),
        related=("mechanical/M-1213", "mechanical/M-5104"),
        formula=_formula,
    )
)
