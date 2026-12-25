"""mechanical/G-3010 — flexural strength of rectangular bars and rounds, AISC 360 section F11."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3010"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_F11 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter F, section F11 "
    "(rectangular bars and rounds)",
    publisher="AISC",
    license_status="method_cited",
    note="Yielding: M_n = M_p = F_y·Z ≤ 1.5·F_y·S_x for rectangular bars and ≤ 1.6·F_y·S_x for rounds. "
    "Lateral-torsional buckling of rectangular bars bent about the major axis: none for L_b·d/t² ≤ "
    "0.08·E/F_y; M_n = C_b·[1.52 − 0.274·(L_b·d/t²)·F_y/E]·M_y ≤ M_p up to 1.9·E/F_y; beyond that M_n = "
    "F_cr·S_x ≤ M_p with F_cr = 1.9·E·C_b/(L_b·d/t²). Rounds and bars bent about the minor axis do not "
    "buckle laterally. φ_b = 0.90, Ω_b = 1.67. Method cited; text not reproduced. Checked against the "
    "text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def _formula(v, ctx):
    fy, e = v["yield_strength"], v["elastic_modulus"]
    shape = v["shape"]
    parameter = 0.0
    if shape == "round":
        d = v["depth"]
        s, z = math.pi * d**3 / 32.0, d**3 / 6.0
    else:
        if v["thickness"] is None:
            raise CalcError(
                "missing_input",
                "thickness is needed for a rectangular bar.",
                hint="Give the width of the bar parallel to the axis of bending.",
            )
        d, t = v["depth"], v["thickness"]
        s, z = t * d**2 / 6.0, t * d**2 / 4.0
        if shape == "rectangular_major_axis":
            if d < t:
                raise CalcError(
                    "out_of_scope",
                    "For major-axis bending the depth must be at least the thickness.",
                    hint="Swap depth and thickness, or choose rectangular_minor_axis.",
                )
            if v["unbraced_length"] is None:
                raise CalcError(
                    "missing_input",
                    "unbraced_length is needed for a rectangular bar bent about its major axis.",
                    hint="Give the distance between points braced against lateral movement of the bar.",
                )
            parameter = v["unbraced_length"] * d / t**2
    my, mp = fy * s, min(fy * z, (1.6 if shape == "round" else 1.5) * fy * s)
    nominal = mp
    state = 0.0
    if parameter > 1.9 * e / fy:
        nominal = min(1.9 * e * v["moment_gradient_factor"] / parameter * s, mp)
        state = 2.0
    elif parameter > 0.08 * e / fy:
        nominal = min(v["moment_gradient_factor"] * (1.52 - 0.274 * parameter * fy / e) * my, mp)
        state = 1.0
    if nominal < mp * (1.0 - 1e-12):
        ctx.warn("lateral_torsional_buckling", "Lateral-torsional buckling governs over the plastic moment.")
    nominal /= 1.0e6
    available = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
    out = {
        "available_strength": available,
        "nominal_strength": nominal,
        "plastic_moment": mp / 1.0e6,
        "yield_moment": my / 1.0e6,
        "slenderness_parameter": parameter,
        "buckling_range": state,
    }
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / available
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required moment is {out['utilization']:.2f} times the available flexural strength.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flexural strength of rectangular bars and rounds (AISC 360 F11)",
        version="1.1.0",
        summary=(
            "Flexural strength of a solid rectangular bar or a solid round by AISC 360 section F11. Rounds "
            "and bars bent flatwise reach the plastic moment, capped at 1.6 times the yield moment for "
            "rounds and 1.5 times for bars. A deep bar bent about its major axis can buckle sideways, which "
            "is governed by L_b·d/t². Typical uses are plates loaded on edge, such as lifting lugs, hangers "
            "and connection plates."
        ),
        keywords=(
            "AISC 360",
            "F11",
            "rectangular bar",
            "round bar",
            "flat bar bending",
            "plate on edge",
            "lateral-torsional buckling",
            "Lb d/t2",
            "LRFD",
            "ASD",
            "美标",
            "矩形实心杆受弯",
            "圆钢受弯",
            "扁钢",
            "受弯承载力",
        ),
        inputs=(
            Param(
                "shape",
                "rectangular_major_axis: bar bent on edge. rectangular_minor_axis: bar bent flatwise. round: solid "
                "round.",
                kind="choice",
                choices=("rectangular_major_axis", "rectangular_minor_axis", "round"),
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                **_POS,
            ),
            Param(
                "depth",
                "Dimension of the bar in the plane of bending (perpendicular to the axis of bending), or the "
                "diameter of a round.",
                unit="mm",
                symbol="d",
                **_POS,
            ),
            Param(
                "thickness",
                "Dimension of a rectangular bar parallel to the axis of bending.",
                unit="mm",
                symbol="t",
                required=False,
                **_POS,
            ),
            Param(
                "design_basis",
                "LRFD: φ_b·M_n, to compare with factored loads. ASD: M_n/Ω_b, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "unbraced_length",
                "Length between points braced against lateral displacement or twist. Needed for a bar bent about "
                "its major axis.",
                unit="mm",
                symbol="L_b",
                required=False,
                **_POS,
            ),
            Param(
                "moment_gradient_factor",
                "Lateral-torsional buckling modification factor C_b (G-3013).",
                symbol="C_b",
                default=1.0,
                default_reason="uniform moment, the safe value",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
            Param(
                "required_strength",
                "Required flexural strength on the same basis. Optional.",
                unit="kN*m",
                symbol="M_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "φ_b·M_n (LRFD) or M_n/Ω_b (ASD).", "kN*m", "M_c"),
            Output("nominal_strength", "Nominal flexural strength.", "kN*m", "M_n"),
            Output("utilization", "required_strength / available strength (when the moment is given).", "1"),
            Output(
                "plastic_moment",
                "F_y·Z, not more than 1.5·F_y·S_x (rectangular) or 1.6·F_y·S_x (round).",
                "kN*m",
                "M_p",
                intermediate=True,
            ),
            Output("yield_moment", "F_y·S_x.", "kN*m", "M_y", intermediate=True),
            Output(
                "slenderness_parameter",
                "L_b·d/t² (zero where lateral-torsional buckling does not apply).",
                "1",
                intermediate=True,
            ),
            Output(
                "buckling_range",
                "0: no lateral-torsional buckling; 1: inelastic range; 2: elastic range.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "M_p = F_y·Z ≤ 1.5·F_y·S_x (rectangular) or 1.6·F_y·S_x (round),   M_y = F_y·S_x",
            "rectangular: S_x = t·d²/6, Z = t·d²/4;   round: S = π·d³/32, Z = d³/6",
            "L_b·d/t² ≤ 0.08·E/F_y: M_n = M_p",
            "0.08·E/F_y < L_b·d/t² ≤ 1.9·E/F_y: M_n = C_b·[1.52 − 0.274·(L_b·d/t²)·F_y/E]·M_y ≤ M_p",
            "L_b·d/t² > 1.9·E/F_y: M_n = F_cr·S_x ≤ M_p,   F_cr = 1.9·E·C_b/(L_b·d/t²)",
            "φ_b = 0.90 (LRFD),   Ω_b = 1.67 (ASD)",
        ),
        assumptions=("Solid, prismatic bar bent about a principal axis without torsion.",),
        limitations=(
            "Bars with holes or notches at the critical section need a net-section check as well.",
            "Shear and bearing at lugs and pins are separate checks.",
        ),
        sources=(AISC_F11,),
        related=("mechanical/G-3013", "mechanical/G-3001", "mechanical/G-3005"),
        formula=_formula,
    )
)
