"""mechanical/G-7209 — fly brace of a portal frame, GB 51022 clause 8.4."""

from __future__ import annotations

from math import cos, pi, radians, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2302_gb_axial_stability import stability_factor

CALC_ID = "mechanical/G-7209"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    tilt = cos(radians(v["angle"]))
    force = v["flange_area"] * v["flange_strength"] / (60.0 * tilt)
    if v["arrangement"] == "pair":
        force /= 2.0
    out = {"brace_force": force / 1e3, "purlin_force": force * tilt / 1e3}
    brace = [v["brace_length"], v["brace_radius"], v["brace_area"]]
    if any(x is not None for x in brace):
        if None in brace:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the brace needs its length, radius of gyration and area. No result is returned.",
                hint="Enter all three values, or none.",
            )
        slender = brace[0] / brace[1]
        normal = slender / pi * sqrt(v["brace_yield_strength"] / v["elastic_modulus"])
        factor = stability_factor(normal, v["section_class"])
        strength = v["strength_factor"] * factor * brace[2] * v["brace_strength"]
        out |= {
            "slenderness": slender,
            "stability_factor": factor,
            "brace_strength": strength / 1e3,
            "use": force / strength,
        }
        if out["use"] > 1.0:
            ctx.warn("brace_too_weak", f"The brace is used to {out['use']:.2f}.")
        if slender > 200.0:
            ctx.warn(
                "brace_too_slender",
                f"The slenderness is {slender:.0f}. GB 50017 allows 200 for bracing in compression.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fly brace of a portal frame rafter or column (GB 51022)",
        version="1.0.0",
        summary="Compression in the diagonal fly brace that holds the inner flange of a portal frame rafter or column to a purlin or girt, with a column check of the brace, GB 51022-2015 clause 8.4.",
        keywords=(
            "GB 51022 8.4.2",
            "fly brace force",
            "flange brace purlin",
            "knee brace inner flange",
            "portal frame flange bracing",
            "隅撑",
            "隅撑轴力",
            "隅撑设计",
            "门式刚架隅撑",
            "檩条 隅撑 下翼缘",
        ),
        inputs=(
            Param("flange_area", "Area of the braced flange.", unit="mm**2", symbol="A_f", **_POS),
            Param(
                "flange_strength", "Compressive design strength of the flange steel.", unit="MPa", symbol="f_f", **_POS
            ),
            Param("angle", "Angle between the brace and the purlin.", unit="deg", symbol="θ", hard_max=89.0, **_POS),
            Param(
                "arrangement",
                "pair: a brace on both sides of the frame. single: a brace on one side.",
                kind="choice",
                choices=("pair", "single"),
            ),
            Param("brace_length", "Buckling length of the brace.", unit="mm", symbol="l", required=False, **_POS),
            Param(
                "brace_radius", "Least radius of gyration of the brace.", unit="mm", symbol="i", required=False, **_POS
            ),
            Param("brace_area", "Area of the brace.", unit="mm**2", symbol="A", required=False, **_POS),
            Param(
                "brace_strength",
                "Compressive design strength of the brace.",
                unit="MPa",
                symbol="f",
                default=215.0,
                default_reason="Q235 up to 16 mm.",
                **_POS,
            ),
            Param(
                "brace_yield_strength",
                "Yield strength of the brace.",
                unit="MPa",
                symbol="f_y",
                default=235.0,
                default_reason="Q235.",
                **_POS,
            ),
            Param(
                "strength_factor",
                "Reduction of the strength, for example for a single angle joined by one leg.",
                unit="1",
                symbol="ψ",
                default=1.0,
                default_reason="No reduction; enter the factor of GB 50017 clause 7.6.1 for a single angle.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "section_class",
                "Column curve of the brace.",
                kind="choice",
                choices=("a", "b", "c", "d"),
                default="b",
                default_reason="Usual for angles.",
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="Value of GB 50017 for steel.",
                **_POS,
            ),
        ),
        outputs=(
            Output("brace_force", "Compression in each brace.", "kN", "N"),
            Output("purlin_force", "Part of it along the purlin.", "kN", "N_p"),
            Output("brace_strength", "Strength of the brace as a column.", "kN", "N_R"),
            Output("use", "Force over strength.", "1", "N/N_R"),
            Output("slenderness", "Slenderness of the brace.", "1", "λ", intermediate=True),
            Output("stability_factor", "Stability factor of the brace.", "1", "φ", intermediate=True),
        ),
        formulas=(
            "single: N = A_f·f_f/(60·cos(θ))",
            "pair: N = A_f·f_f/(120·cos(θ))",
            "N_p = N·cos(θ)",
            "λ = l/i",
            "N_R = ψ·φ·A·f",
        ),
        assumptions=(
            "The brace holds a compressed flange. φ is the column factor of GB 50017 clause 7.2.1, as in G-2302.",
        ),
        limitations=(
            "Check the bolts of the brace and the purlin for the same force.",
            "The stability of the rafter that relies on the braces is in G-7719.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="GB 51022-2015, Technical code for steel structure of light-weight building with gabled frames (门式刚架轻型房屋钢结构技术规范)",
                publisher="Ministry of Housing and Urban-Rural Development of the PRC",
                url="https://www.yuanlin8.com/guifan/jiegou/45346c56.html",
                license_status="method_cited",
                section="8.4.1 and 8.4.2, formula (8.4.2)",
                note="Axial force of a fly brace, halved for braces in pairs. Method cited; text not reproduced. Text read from yuanlin8.com and the formulas from the images of a public online copy on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-2302",
            "mechanical/G-7719",
            "mechanical/G-7208",
        ),
        formula=_formula,
    )
)
