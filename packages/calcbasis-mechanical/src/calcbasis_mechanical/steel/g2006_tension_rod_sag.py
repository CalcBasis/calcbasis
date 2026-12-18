"""mechanical/G-2006 — sag of a tension rod under its own weight and equivalent (Ernst) modulus."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2006"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
WEIGHT_DENSITY = 7850.0 * 9.80665 * 1.0e-9  # N/mm³

CABLE = Source(
    title="Parabolic approximation of a taut cable under its own weight (Irvine, Cable Structures); Ernst, "
    "Der E-Modul von Seilen unter Berücksichtigung des Durchhanges, Der Bauingenieur, 1965",
    license_status="public_domain",
    note="Sag f = w·L²/(8·T) for a shallow profile; extra length 8·f²/(3·L); equivalent tangent modulus "
    "E_eq = E/(1 + (γ·l)²·E/(12·σ³)) with γ the weight per unit volume, l the horizontal projection and "
    "σ the tensile stress.",
)


def _formula(v, ctx):
    d, tension = v["diameter"], v["tension"] * 1.0e3
    chord = v["length"] * 1.0e3
    e = v["elastic_modulus"]
    area = math.pi * d**2 / 4.0
    w = WEIGHT_DENSITY * area  # N/mm
    stress = tension / area
    sag = w * chord**2 / (8.0 * tension)
    horizontal = chord * math.cos(math.radians(v["inclination"]))
    ratio = 1.0 / (1.0 + (WEIGHT_DENSITY * horizontal) ** 2 * e / (12.0 * stress**3))
    out = {
        "sag": sag,
        "span_over_sag": chord / sag,
        "stress": stress,
        "equivalent_modulus": e * ratio,
        "modulus_ratio": ratio,
        "slack": 8.0 * sag**2 / (3.0 * chord),
        "elastic_elongation": tension * chord / (e * area),
        "weight_per_length": w * 1.0e3 / 9.80665,
        "area": area,
    }
    if v["target_span_over_sag"] is not None:
        out["required_tension"] = w * chord * v["target_span_over_sag"] / 8.0 / 1.0e3
    if chord / sag < 20.0:
        ctx.warn(
            "large_sag",
            f"The sag is 1/{chord / sag:.0f} of the length, more than 1/20: the shallow-parabola formulas "
            "are inaccurate and the rod is effectively slack.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sag of a tension rod under its own weight",
        version="1.0.0",
        summary=(
            "Sag of a round steel tie rod or bracing rod under its own weight at a given tension, the "
            "tension needed to keep the sag within a chosen fraction of the length, and the equivalent "
            "(Ernst) modulus that accounts for the sag when the rod is used as a brace or a stay. Long, "
            "lightly stressed rods sag visibly and are much softer than E·A/L until the sag is pulled out."
        ),
        keywords=(
            "tie rod sag",
            "tension rod self weight sag",
            "Ernst equivalent modulus",
            "pretension to limit sag",
            "bracing rod slack",
            "拉杆下垂",
            "拉杆自重垂度",
            "预张紧",
            "Ernst 等效弹性模量",
            "柔性支撑预拉力",
        ),
        inputs=(
            Param("diameter", "Diameter of the round rod.", unit="mm", symbol="d", **_POS),
            Param("length", "Length of the rod between its ends (the chord).", unit="m", symbol="L", **_POS),
            Param("tension", "Tension in the rod.", unit="kN", symbol="T", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param(
                "inclination",
                "Angle of the rod to the horizontal.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=90.0,
                default=0.0,
                default_reason="Horizontal rod.",
            ),
            Param(
                "target_span_over_sag",
                "Wanted ratio of length to sag (for example 100 for L/100), to get the tension it needs. Optional.",
                unit="1",
                symbol="n",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("sag", "Vertical sag at mid-length.", "mm", "f"),
            Output("span_over_sag", "Length over sag.", "1", "L/f"),
            Output("stress", "Tensile stress.", "MPa", "σ"),
            Output("equivalent_modulus", "Ernst equivalent tangent modulus.", "MPa", "E_eq"),
            Output("modulus_ratio", "E_eq/E.", "1", "E_eq/E"),
            Output("required_tension", "Tension that limits the sag to L/n.", "kN", "T_req"),
            Output("slack", "Extra length of the sagging rod over the chord.", "mm", "ΔL"),
            Output("elastic_elongation", "Elastic stretch T·L/(E·A).", "mm", "δ"),
            Output("weight_per_length", "Mass per metre at 7850 kg/m³.", "kg/m", "m", intermediate=True),
            Output("area", "Cross-sectional area.", "mm**2", "A", intermediate=True),
        ),
        formulas=(
            "f = w·L²/(8·T)",
            "T_req = w·L·n/8",
            "E_eq = E/(1 + (γ·L·cos θ)²·E/(12·σ³))",
            "ΔL = 8·f²/(3·L)",
            "δ = T·L/(E·A)",
        ),
        assumptions=(
            "Solid round steel rod, 7850 kg/m³, carrying only its own weight between the ends.",
            "The profile is a shallow parabola (sag below about 1/20 of the length).",
            "The sag is vertical, at mid-length, measured from the chord; it is the same for an inclined rod "
            "of the same length and tension.",
        ),
        limitations=(
            "Turnbuckles, couplers and intermediate hangers are not included.",
            "The equivalent modulus is a tangent value at the given tension; over a large change of tension "
            "use the secant form.",
            "This is not a strength check: see G-2005 for threaded rods in tension.",
        ),
        sources=(CABLE,),
        related=("mechanical/G-2005", "mechanical/G-4410"),
        formula=_formula,
    )
)
