"""mechanical/A-9601 — first size of a footbridge girder (mechanics)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import load, need, passes, positive

CALC_ID = "mechanical/A-9601"


def _formula(v, ctx):
    span, count = v["span"], v["girders"]
    strip = v["width"] / count / 1.0e3
    dead, live = v["dead_load"] * strip, v["people_load"] * strip
    young, metres = v["youngs_modulus"], span / 1.0e3
    moment = (v["gamma_g"] * dead + v["gamma_q"] * live) * metres**2 / 8.0
    mass = dead * 1.0e3 / 9.80665
    needed = {
        "inertia_deflection": 5.0 * live * span**3 * v["deflection_ratio"] / (384.0 * young),
        "inertia_frequency": mass * (2.0 * metres**2 * v["frequency_limit"] / pi) ** 2 / young * 1.0e6,
    }
    inertia, modulus = max(needed.values()), moment * 1.0e6 / v["design_strength"]
    out = {
        "inertia_needed": inertia,
        "modulus_needed": modulus,
        **needed,
        "balanced_depth": 2.0 * inertia / modulus,
        "design_moment": moment,
        "mass": mass,
    }
    given = v["inertia"]
    if given is not None:
        out["frequency"] = pi / (2.0 * metres**2) * sqrt(young * given / mass / 1.0e6)
        out["deflection"] = 5.0 * live * span**4 / (384.0 * young * given)
        strength = need(v, "section_modulus", "The check of a girder") * v["design_strength"]
        uses = [
            needed["inertia_deflection"] / given,
            v["frequency_limit"] / out["frequency"],
            moment * 1.0e6 / strength,
        ]
        out["utilization"] = max(uses)
        passes(ctx, out["utilization"], "The girder")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="First size of an aluminium footbridge: strength, deflection, frequency",
        version="1.0.0",
        summary=(
            "Second moment of area and section modulus that each main girder of a single-span aluminium "
            "footbridge needs for strength, deflection under people and natural frequency."
        ),
        keywords=(
            "aluminium footbridge preliminary design",
            "pedestrian bridge girder natural frequency deflection aluminum",
            "footbridge 5 Hz required inertia",
            "铝合金 人行天桥 初选",
            "铝合金天桥 主梁 惯性矩 自振频率",
        ),
        inputs=(
            positive("span", "Span between the supports.", "mm", "L"),
            positive("width", "Width of the deck.", "mm", "B"),
            positive(
                "girders",
                "Number of equal main girders.",
                "1",
                "n",
                whole=True,
                default=2,
                default_reason="Bridge with two main girders.",
            ),
            positive("dead_load", "Weight of the bridge per deck area, with girders, deck and railings.", "kPa", "g"),
            load("people_load", "Load of people per deck area, characteristic value.", "kPa", "q"),
            positive("gamma_g", "Partial factor for the weight, from your code.", "1", "γ_G", hard_max=3.0),
            positive("gamma_q", "Partial factor for the people, from your code.", "1", "γ_Q", hard_max=3.0),
            positive(
                "design_strength", "Design strength of the girder in bending, with welds and buckling.", "MPa", "f_d"
            ),
            positive(
                "deflection_ratio",
                "Deflection limit under people as a part of the span: 250 stands for L/250.",
                "1",
                "n_d",
                hard_min=50.0,
                hard_max=2000.0,
            ),
            positive(
                "frequency_limit",
                "Lowest natural frequency wanted, empty bridge.",
                "Hz",
                "f_min",
                default=5.0,
                default_reason="Below 5 Hz EN 1990, A2.4.3.2 asks for a check of the comfort (G-8111).",
            ),
            positive("inertia", "Second moment of area of one girder, to check it.", "mm**4", "I", required=False),
            positive("section_modulus", "Section modulus of one girder, to check it.", "mm**3", "W", required=False),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
        ),
        outputs=(
            Output("inertia_needed", "Second moment of area needed for one girder.", "mm**4", "I_req"),
            Output("modulus_needed", "Section modulus needed for one girder.", "mm**3", "W_req"),
            Output("inertia_deflection", "Second moment of area for the deflection.", "mm**4", "I_d"),
            Output("inertia_frequency", "Second moment of area for the frequency.", "mm**4", "I_f"),
            Output("balanced_depth", "Depth of a symmetric girder that just meets both values.", "mm", "h_b"),
            Output("design_moment", "Design moment of one girder.", "kN*m", "M_Ed"),
            Output("mass", "Mass per length on one girder, empty bridge.", "kg/m", "m"),
            Output("frequency", "Natural frequency of the given girder.", "Hz", "f"),
            Output("deflection", "Deflection of the given girder under people.", "mm", "w"),
            Output("utilization", "Largest utilization of the given girder; at most 1.", "1", "U"),
        ),
        formulas=(
            "g_1 = g·B/n, q_1 = q·B/n, m = g_1/(9.80665 m/s²)",
            "M_Ed = (γ_G·g_1 + γ_Q·q_1)·L²/8, W_req = M_Ed/f_d",
            "I_d = 5·q_1·L³·n_d/(384·E)",
            "I_f = m·(2·L²·f_min/π)²/E, I_req = max(I_d; I_f)",
            "h_b = 2·I_req/W_req",
            "f = π/(2·L²)·√(E·I/m), w = 5·q_1·L⁴/(384·E·I)",
            "U = max(I_d/I; f_min/f; M_Ed/(W·f_d))",
        ),
        assumptions=(
            "One span on two supports, with the load spread evenly over all girders.",
            "The girders have the same section over the span.",
        ),
        limitations=(
            (
                "This is a first size. Uneven load, wind, sideways stiffness, single loads, fatigue and joints "
                "need their own checks."
            ),
            "A bridge below the frequency limit can still be fine if its acceleration is checked.",
        ),
        sources=(
            Source(
                title="Simple beam under even load with its first natural frequency (own derivation)",
                license_status="own_derivation",
                note=(
                    "Bending moment, deflection and frequency of the uniform beam on two supports, solved for the "
                    "section. The limit of 5 Hz is the value in EN 1990:2002+A1:2005, A2.4.3.2(2), read for G-8111."
                ),
            ),
        ),
        related=(
            "mechanical/G-8111",
            "mechanical/A-3705",
            "mechanical/A-9306",
        ),
        formula=_formula,
    )
)
