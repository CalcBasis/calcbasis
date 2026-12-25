"""mechanical/G-3503 — stress check of non-HSS members under torsion and combined stress, AISC 360 section H3.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3503"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_H33 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter H, section H3.3 (non-HSS "
    "members under torsion and combined stress)",
    publisher="AISC",
    license_status="method_cited",
    note="Available stress φ_T·F_n or F_n/Ω_T with φ_T = 0.90 and Ω_T = 1.67. F_n = F_y for the limit state "
    "of yielding under normal stress, 0.6·F_y for shear yielding under shear stress, and F_cr for "
    "buckling, with F_cr found by analysis. Method cited; text not reproduced. Checked against the text "
    "of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def _formula(v, ctx):
    normal, shear, fy, fcr = v["normal_stress"], v["shear_stress"], v["yield_strength"], v["buckling_stress"]
    if normal is None and shear is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs normal_stress, shear_stress or both. No result is returned.",
            hint="Give the total normal stress, the total shear stress, or both, at the point checked.",
        )
    factor = 0.90 if v["design_basis"] == "LRFD" else 1.0 / 1.67
    out = {"available_normal_stress": factor * fy, "available_shear_stress": factor * 0.6 * fy}
    ratios = []
    if normal is not None:
        out["normal_ratio"] = normal / out["available_normal_stress"]
        ratios.append(out["normal_ratio"])
    if shear is not None:
        out["shear_ratio"] = shear / out["available_shear_stress"]
        ratios.append(out["shear_ratio"])
    if fcr is not None:
        out["available_buckling_stress"] = factor * fcr
        governing = max(x for x in (normal, shear) if x is not None)
        out["buckling_ratio"] = governing / out["available_buckling_stress"]
        ratios.append(out["buckling_ratio"])
    out["utilization"] = max(ratios)
    if out["utilization"] > 1.0:
        ctx.warn("stress_exceeded", f"The largest stress ratio is {out['utilization']:.2f}, above 1.0.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stress check of open sections under torsion and combined stress (AISC 360 H3.3)",
        version="1.1.0",
        summary=(
            "Check of total normal and shear stresses in a non-HSS member (W-shape, channel, tee, angle) under "
            "torsion combined with bending, shear and axial force, by AISC 360 section H3.3. The available "
            "stress is φ_T·F_n (LRFD) or F_n/Ω_T (ASD) with φ_T = 0.90 and Ω_T = 1.67, where F_n = F_y for "
            "normal stress, 0.6·F_y for shear stress and F_cr for buckling. Stresses come from an elastic "
            "analysis, including warping normal and shear stresses."
        ),
        keywords=(
            "AISC 360",
            "H3.3",
            "torsion open section",
            "warping normal stress",
            "combined stress check",
            "W-shape torsion",
            "non-HSS torsion",
            "Design Guide 9",
            "LRFD",
            "ASD",
            "美标",
            "开口截面受扭",
            "翘曲正应力",
            "扭转应力校核",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "design_basis",
                "LRFD: stresses from factored loads against φ_T·F_n. ASD: stresses from service loads against "
                "F_n/Ω_T. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "normal_stress",
                "Total normal stress at the point checked: axial plus bending plus warping (magnitude). Optional.",
                unit="MPa",
                symbol="f_n",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shear_stress",
                "Total shear stress at the point checked: flexural plus pure torsion plus warping shear "
                "(magnitude). Optional.",
                unit="MPa",
                symbol="f_v",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "buckling_stress",
                "Critical buckling stress found by analysis for the element checked, if buckling can govern. Optional.",
                unit="MPa",
                symbol="F_cr",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("utilization", "Largest ratio of stress to available stress.", "1"),
            Output("available_normal_stress", "φ_T·F_y or F_y/Ω_T.", "MPa"),
            Output("available_shear_stress", "φ_T·0.6·F_y or 0.6·F_y/Ω_T.", "MPa"),
            Output("available_buckling_stress", "φ_T·F_cr or F_cr/Ω_T, when F_cr is given.", "MPa"),
            Output("normal_ratio", "Normal stress over its available stress.", "1", intermediate=True),
            Output("shear_ratio", "Shear stress over its available stress.", "1", intermediate=True),
            Output(
                "buckling_ratio",
                "Larger of the two stresses over the available buckling stress.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "normal stress: f_n ≤ φ_T·F_y  (LRFD)  or  F_y/Ω_T  (ASD)",
            "shear stress: f_v ≤ φ_T·0.6·F_y  or  0.6·F_y/Ω_T",
            "buckling: f ≤ φ_T·F_cr  or  F_cr/Ω_T",
            "φ_T = 0.90,   Ω_T = 1.67",
        ),
        assumptions=(
            "Stresses are found by elastic analysis and added at the same point of the cross-section.",
            "Normal and shear stresses are checked separately, as the section does; they are not combined "
            "into an equivalent stress.",
        ),
        limitations=(
            "The stresses themselves are inputs; see G-3506 and G-3507 for warping torsion of I-sections.",
            "Local yielding is not allowed for: the highest stress at a point is compared with the available "
            "stress. The 2016 edition permitted some constrained local yielding; the 2022 edition does not "
            "have that sentence.",
            "HSS under torsion are covered by G-3501 and G-3502.",
        ),
        sources=(AISC_H33,),
        related=("mechanical/G-3506", "mechanical/G-3507", "mechanical/G-3501"),
        formula=_formula,
    )
)
