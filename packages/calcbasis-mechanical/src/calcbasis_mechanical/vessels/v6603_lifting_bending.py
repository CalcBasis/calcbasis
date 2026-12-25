"""mechanical/V-6603 — bending of a vessel shell lifted horizontally at two points."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6603"
G = 9.80665

BEAM = Source(
    title="Bending of a uniformly loaded beam with two overhangs (strength of materials); the usual treatment "
    "of a vessel lifted or transported horizontally, for example Moss, Pressure Vessel Design Manual, "
    "chapter on transportation and erection",
    license_status="public_domain",
    note="The vessel is a beam of uniform weight w = W·DAF/L hung from two vertical slings at a and b from "
    "its ends. Statics give the sling loads; the bending moment is −w·a²/2 and −w·b²/2 at the lifting "
    "points and largest between them where the shear is zero. The stress is M/Z with the thin-ring section "
    "modulus of the shell, Z = π·(D_o⁴ − D_i⁴)/(32·D_o). With equal overhangs of 0.2071·L the hogging and "
    "sagging moments are equal, the smallest possible. Beam theory restated from memory; the book was not "
    "read. Local stresses at lugs and trunnions and buckling of the compressed side are separate checks.",
)


def moments(weight: float, length: float, a: float, b: float) -> tuple[float, float, float, float, float]:
    """Sling loads at the two points, the moments at them and the largest moment between them (sagging
    positive), for a total weight on a length with overhangs a and b (consistent units)."""
    w = weight / length
    span = length - a - b
    r2 = weight * (length / 2.0 - a) / span
    r1 = weight - r2
    m1, m2 = 0.0 - w * a * a / 2.0, 0.0 - w * b * b / 2.0
    x0 = r1 / w  # position of zero shear from the first end
    x0 = min(max(x0, a), length - b)
    m_span = r1 * (x0 - a) - w * x0 * x0 / 2.0
    return r1, r2, m1, m2, m_span


def _formula(v, ctx):
    length, a = v["length"], v["first_lift_position"]
    b = v["second_lift_position"]
    if b is None:
        b = a
    if a + b >= length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the overhangs {a:g} m and {b:g} m leave no span on a length of {length:g} m.",
            hint="Positions are measured from each end to the nearer lifting point.",
        )
    d_o, t = v["outside_diameter"], v["thickness"]
    if 2.0 * t >= d_o:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a wall of {t:g} mm on {d_o:g} mm outside diameter is not a shell.",
            hint="Thickness is one wall.",
        )
    factor = v["dynamic_factor"]
    weight = v["mass"] * G * factor  # N
    r1, r2, m1, m2, m_span = moments(weight, length, a, b)
    if r1 < 0.0 or r2 < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the centre of gravity is outside the lifting points; one sling would go slack.",
            hint="Move the lifting points so that the mid-length lies between them.",
        )
    modulus = math.pi * (d_o**4 - (d_o - 2.0 * t) ** 4) / (32.0 * d_o)  # mm³
    worst = max(abs(m1), abs(m2), abs(m_span))
    stress = worst * 1e3 / modulus  # N·m → N·mm
    out = {
        "bending_stress": stress,
        "largest_moment": worst / 1e3,
        "moment_at_first_lift": m1 / 1e3,
        "moment_at_second_lift": m2 / 1e3,
        "moment_in_span": m_span / 1e3,
        "first_sling_load": r1 / 1e3,
        "second_sling_load": r2 / 1e3,
        "section_modulus": modulus / 1e9,
    }
    allowable = v["allowable_stress"]
    if allowable is not None:
        out["utilisation"] = stress / allowable
        if stress > allowable:
            ctx.warn(
                "overstressed",
                f"Bending stress {stress:.4g} MPa exceeds the allowable {allowable:.4g} MPa: move the lifting "
                "points inwards or add a third support or a strongback.",
            )
    if d_o / t > 400.0:
        ctx.warn(
            "thin_shell",
            f"D/t = {d_o / t:.4g}: check the compressed side of the shell for buckling (mechanical/V-3305) and "
            "the shell for ovalling at the lifting points.",
        )
    return out


def _positive(name, text, unit, symbol, **kw):
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Bending stress in a vessel lifted horizontally at two points",
        version="1.0.1",
        summary=(
            "Sling loads, bending moments and the longitudinal bending stress in the shell of a vessel or "
            "column lifted or carried horizontally at two points, treated as a uniformly loaded beam with "
            "overhangs, with a dynamic factor."
        ),
        keywords=(
            "lifting",
            "horizontal lift",
            "two point lift",
            "bending stress during lifting",
            "transport saddles",
            "tailing",
            "erection",
            "吊装",
            "起吊弯曲应力",
            "两点吊",
            "卧式吊装",
            "运输鞍座",
        ),
        inputs=(
            Param(
                "mass",
                "Mass lifted (the vessel as lifted, with internals).",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _positive("length", "Overall length over which the mass is spread.", "m", "L"),
            Param(
                "first_lift_position",
                "Distance from one end to the nearer lifting point.",
                unit="m",
                symbol="a",
                hard_min=0.0,
            ),
            Param(
                "second_lift_position",
                "Distance from the other end to its lifting point (optional; equal to the first when not given).",
                unit="m",
                symbol="b",
                required=False,
                hard_min=0.0,
            ),
            _positive("outside_diameter", "Outside diameter of the shell.", "mm", "D_o"),
            _positive("thickness", "Shell thickness.", "mm", "t"),
            Param(
                "dynamic_factor",
                "Dynamic amplification factor on the weight. No default: 1.0 gives the static values; lifting "
                "specifications ask for 1.1 to 2 depending on the crane and the lift.",
                symbol="DAF",
                hard_min=1.0,
                hard_max=5.0,
            ),
            _positive(
                "allowable_stress",
                "Allowable longitudinal stress for the lift (optional).",
                "MPa",
                "S",
                required=False,
            ),
        ),
        outputs=(
            Output("bending_stress", "Largest longitudinal bending stress in the shell.", "MPa", "σ_b"),
            Output("largest_moment", "Largest bending moment (magnitude).", "kN*m", "M_max"),
            Output("first_sling_load", "Vertical load at the first lifting point.", "kN", "R_1"),
            Output("second_sling_load", "Vertical load at the second lifting point.", "kN", "R_2"),
            Output("utilisation", "Stress over allowable.", "", "σ_b/S"),
            Output(
                "moment_at_first_lift",
                "Moment at the first point (hogging negative).",
                "kN*m",
                "M_1",
                intermediate=True,
            ),
            Output("moment_at_second_lift", "Moment at the second point.", "kN*m", "M_2", intermediate=True),
            Output(
                "moment_in_span",
                "Largest moment between the points (sagging positive).",
                "kN*m",
                "M_s",
                intermediate=True,
            ),
            Output("section_modulus", "Section modulus of the shell.", "m**3", "Z", intermediate=True),
        ),
        formulas=(
            "w = DAF·m·g/L",
            "R_2 = w·L·(L/2 − a)/(L − a − b);  R_1 = w·L − R_2",
            "M_1 = −w·a²/2;  M_2 = −w·b²/2;  M_s = R_1·(x_0 − a) − w·x_0²/2 at x_0 = R_1/w",
            "σ_b = M_max/Z;  Z = π·(D_o⁴ − D_i⁴)/(32·D_o)",
        ),
        assumptions=(
            "Uniform mass along the length and a uniform shell section; vertical slings (a spreader beam), "
            "so no axial force in the shell.",
            "The shell keeps its circular shape (thin-ring beam theory).",
        ),
        limitations=(
            "Heavy heads, skirts or internals at one end make the weight non-uniform; inclined slings add "
            "axial compression. Neither is covered.",
            "Lifting lugs, trunnions, tailing lugs and the local shell stresses they cause are separate "
            "checks, as is buckling of the compressed side.",
        ),
        sources=(BEAM,),
        related=("mechanical/V-6001", "mechanical/V-3305", "mechanical/V-6308"),
        formula=_formula,
    )
)
