"""mechanical/G-3609 — beam with semi-rigid (rotational spring) end connections."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3609"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Beam with elastic rotational end restraints by the beam-line method (structural analysis texts; "
    "Batho & Rowan beam-line concept; Chen & Lui, Stability Design of Steel Frames)",
    license_status="public_domain",
    note="With equal springs S at both ends, the end moment is the fixed-end moment times λ/(1 + λ), "
    "λ = S·L/(2·E·I). EN 1993-1-8 figure 5.4 classifies a joint as rigid when S ≥ k_b·E·I/L (k_b = 8 where "
    "the bracing reduces the horizontal displacement by at least 80 %, 25 for other frames with K_b/K_c ≥ 0.1) and "
    "as nominally pinned when S ≤ 0.5·E·I/L; these limits were checked against the text of EN 1993-1-8:2005 (BS EN "
    "copy) on 2026-12-18.",
)


def _formula(v, ctx):
    span = v["span"] * 1.0e3
    ei = v["elastic_modulus"] * v["moment_of_inertia"]
    w = v["uniform_load"]  # kN/m = N/mm
    p = v["point_load"] * 1.0e3
    if w == 0.0 and p == 0.0:
        raise CalcError(
            "invalid_value",
            "Both loads are zero.",
            hint="Give a uniform load, a point load at midspan, or both.",
        )
    stiffness = v["connection_stiffness"] * 1.0e6  # N*mm per radian
    lam = stiffness * span / (2.0 * ei)
    fixity = lam / (1.0 + lam)
    fixed_end = w * span**2 / 12.0 + p * span / 8.0
    simple = w * span**2 / 8.0 + p * span / 4.0
    end = fixity * fixed_end
    deflection = 5.0 * w * span**4 / (384.0 * ei) + p * span**3 / (48.0 * ei) - end * span**2 / (8.0 * ei)
    rotation = end / stiffness if stiffness > 0.0 else (w * span**3 / 24.0 + p * span**2 / 16.0) / ei
    return {
        "end_moment": end / 1.0e6,
        "midspan_moment": (simple - end) / 1.0e6,
        "midspan_deflection": deflection,
        "fixity_factor": fixity,
        "end_rotation": math.degrees(rotation),
        "stiffness_ratio": stiffness * span / ei,
        "fixed_end_moment": fixed_end / 1.0e6,
        "simple_moment": simple / 1.0e6,
        "deflection_ratio": deflection / (5.0 * w * span**4 / (384.0 * ei) + p * span**3 / (48.0 * ei)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam with semi-rigid end connections",
        version="1.0.0",
        summary=(
            "End moment, midspan moment, midspan deflection and end rotation of a beam whose two end "
            "connections have the same rotational stiffness, under a uniform load, a point load at midspan "
            "or both. The result moves from the simply supported beam when the stiffness is zero to the "
            "fixed-ended beam when it is very large. The ratio S·L/(E·I) is returned for comparison with "
            "joint classification limits."
        ),
        keywords=(
            "semi-rigid connection",
            "partially restrained beam",
            "rotational spring end",
            "end fixity factor",
            "beam line method",
            "半刚性连接",
            "半刚性节点",
            "梁端部分约束",
            "梁端转动刚度",
            "固端系数",
        ),
        inputs=(
            Param("span", "Span between the connections.", unit="m", symbol="L", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param("moment_of_inertia", "Second moment of area of the beam.", unit="mm**4", symbol="I", **_POS),
            Param(
                "connection_stiffness",
                "Rotational stiffness of each end connection, moment per radian. Zero for pinned ends.",
                unit="kN*m",
                symbol="S",
                hard_min=0.0,
            ),
            Param(
                "uniform_load",
                "Uniform load over the whole span.",
                unit="kN/m",
                symbol="w",
                hard_min=0.0,
                default=0.0,
                default_reason="No uniform load.",
            ),
            Param(
                "point_load",
                "Point load at midspan.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
                default=0.0,
                default_reason="No point load.",
            ),
        ),
        outputs=(
            Output("end_moment", "Hogging moment at each connection.", "kN*m", "M_e"),
            Output("midspan_moment", "Sagging moment at midspan.", "kN*m", "M_m"),
            Output("midspan_deflection", "Deflection at midspan.", "mm", "δ"),
            Output("fixity_factor", "End moment over the fixed-end moment, λ/(1 + λ).", "1", "r"),
            Output("end_rotation", "Rotation of the connection.", "deg", "θ"),
            Output("stiffness_ratio", "S·L/(E·I), for joint classification.", "1", "S·L/(E·I)"),
            Output("fixed_end_moment", "End moment with fully fixed ends.", "kN*m", "M_F", intermediate=True),
            Output("simple_moment", "Midspan moment of the simply supported beam.", "kN*m", "M_0", intermediate=True),
            Output(
                "deflection_ratio",
                "Midspan deflection over that of the simply supported beam.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "λ = S·L/(2·E·I)",
            "M_e = λ/(1 + λ) · (w·L²/12 + P·L/8)",
            "M_m = w·L²/8 + P·L/4 − M_e",
            "δ = 5·w·L⁴/(384·E·I) + P·L³/(48·E·I) − M_e·L²/(8·E·I)",
            "θ = M_e/S",
        ),
        assumptions=(
            "Both connections have the same linear moment-rotation stiffness, and the supports do not rotate "
            "themselves (stiff columns).",
            "The beam is prismatic and elastic; shear deformation is ignored.",
            "connection_stiffness is entered in kN·m and means kN·m per radian.",
        ),
        limitations=(
            "Real connections are non-linear: use the secant stiffness at the expected moment, and check "
            "the end moment against the moment resistance of the connection.",
            "Unequal end stiffnesses, flexible columns and other load patterns are not covered.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3601", "mechanical/G-3603", "mechanical/G-3608"),
        formula=_formula,
    )
)
