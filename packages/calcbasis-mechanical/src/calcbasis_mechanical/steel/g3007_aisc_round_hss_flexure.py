"""mechanical/G-3007 — flexural strength of round HSS, AISC 360 section F8."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3007"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_F8 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter F, section F8 (round HSS)",
    publisher="AISC",
    license_status="method_cited",
    note="For D/t below 0.45·E/F_y: yielding M_p = F_y·Z; noncompact walls (D/t above 0.07·E/F_y) "
    "M_n = (0.021·E/(D/t) + F_y)·S; slender walls (D/t above 0.31·E/F_y) M_n = 0.33·E/(D/t)·S. φ_b = 0.90, "
    "Ω_b = 1.67. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def _formula(v, ctx):
    fy, e, d, t = v["yield_strength"], v["elastic_modulus"], v["outside_diameter"], v["wall_thickness"]
    if 2.0 * t >= d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the wall thickness ({t:g} mm) is not below half the "
            f"outside diameter ({d:g} mm). No result is returned.",
            hint="Check the diameter and the wall thickness.",
        )
    ratio = d / t
    if ratio >= 0.45 * e / fy:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: D/t = {ratio:.1f} is not below 0.45·E/F_y = "
            f"{0.45 * e / fy:.1f}, the limit of section F8. No result is returned.",
            hint="Use a thicker wall, or a shell buckling method for very thin tubes.",
        )
    inner = d - 2.0 * t
    s = math.pi * (d**4 - inner**4) / (32.0 * d)
    z = (d**3 - inner**3) / 6.0
    plastic = fy * z / 1.0e6
    lam_p, lam_r = 0.07 * e / fy, 0.31 * e / fy
    if ratio <= lam_p:
        nominal = plastic
    elif ratio <= lam_r:
        nominal = min(plastic, (0.021 * e / ratio + fy) * s / 1.0e6)
        ctx.warn("noncompact_wall", f"D/t = {ratio:.1f} is above 0.07·E/F_y = {lam_p:.1f}: local buckling governs.")
    else:
        nominal = 0.33 * e / ratio * s / 1.0e6
        ctx.warn(
            "slender_wall", f"D/t = {ratio:.1f} is above 0.31·E/F_y = {lam_r:.1f}: elastic local buckling governs."
        )
    available = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
    out = {
        "available_strength": available,
        "nominal_strength": nominal,
        "diameter_ratio": ratio,
        "plastic_modulus": z,
        "section_modulus": s,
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
        name="Flexural strength of round HSS (AISC 360 F8)",
        version="1.0.0",
        summary=(
            "Flexural strength of a round hollow structural section by AISC 360 section F8, for D/t below "
            "0.45·E/F_y. Compact walls reach M_p = F_y·Z. Noncompact walls (D/t above 0.07·E/F_y) give "
            "M_n = (0.021·E/(D/t) + F_y)·S and slender walls (above 0.31·E/F_y) M_n = 0.33·E/(D/t)·S. The section "
            "moduli are worked out from the diameter and the design wall thickness."
        ),
        keywords=(
            "AISC 360",
            "F8",
            "round HSS",
            "pipe bending strength",
            "circular hollow section",
            "local buckling",
            "LRFD",
            "ASD",
            "美标",
            "圆管受弯",
            "圆管抗弯承载力",
            "径厚比",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress, for example 46 ksi (317 MPa) for ASTM A500 grade C round HSS. No "
                "default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param("outside_diameter", "Outside diameter.", unit="mm", symbol="D", **_POS),
            Param(
                "wall_thickness",
                "Design wall thickness: 0.93 times the nominal thickness for ASTM A500 HSS, the nominal thickness "
                "for A1085 and for pipe made to a tighter tolerance.",
                unit="mm",
                symbol="t",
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
                "Required flexural strength on the same basis (M_u for LRFD, M_a for ASD). Optional.",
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
            Output("diameter_ratio", "D/t.", "1", "D/t", intermediate=True),
            Output("plastic_modulus", "Z = (D³ − (D − 2·t)³)/6.", "mm**3", "Z", intermediate=True),
            Output("section_modulus", "S = π·(D⁴ − (D − 2·t)⁴)/(32·D).", "mm**3", "S", intermediate=True),
        ),
        formulas=(
            "applies for D/t < 0.45·E/F_y;   Z = (D³ − (D − 2·t)³)/6,   S = π·(D⁴ − (D − 2·t)⁴)/(32·D)",
            "D/t ≤ 0.07·E/F_y: M_n = M_p = F_y·Z",
            "0.07·E/F_y < D/t ≤ 0.31·E/F_y: M_n = (0.021·E/(D/t) + F_y)·S ≤ M_p",
            "D/t > 0.31·E/F_y: M_n = F_cr·S,   F_cr = 0.33·E/(D/t)",
            "φ_b = 0.90 (LRFD),   Ω_b = 1.67 (ASD)",
        ),
        assumptions=("Round section of uniform wall thickness; there is no lateral-torsional buckling.",),
        limitations=("Tubes with D/t of 0.45·E/F_y or more are outside section F8.",),
        sources=(AISC_F8,),
        related=("mechanical/G-1203", "mechanical/G-3404", "mechanical/G-4001"),
        formula=_formula,
    )
)
