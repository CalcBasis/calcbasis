"""mechanical/G-8505 — central braces under seismic action: brace buckling check and the unbalanced force on the
beam of chevron and V braces, GB 50011 clause 8.2.6."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2302_gb_axial_stability import COEFFICIENTS, stability_factor

CALC_ID = "mechanical/G-8505"
GAMMA_RE_STABILITY = 0.80
POST_BUCKLING = 0.3
CYCLIC = 0.35

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50011 = Source(
    title="GB/T 50011-2010 (2024 edition), Standard for seismic design of buildings (建筑抗震设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.2.6, expressions (8.2.6-1) to (8.2.6-3), with the commentary",
    note="Brace in compression: N/(φ·A_br) ≤ ψ·f/γ_RE, with the strength reduction factor for cyclic load "
    "ψ = 1/(1 + 0.35·λ_n) and λ_n = (λ/π)·√(f_ay/E). The beam of a chevron or V brace stays continuous and is "
    "checked without the support of the braces under gravity load and the unbalanced force after the brace buckles, "
    "taken from the least yield capacity of the tension brace and 0.3 times the largest buckling capacity of the "
    "compression brace; the commentary describes the force as the vertical component of the tension brace less 30 % "
    "of that of the buckled compression brace. Not required for roof beams. Here the yield capacity is A·f_ay and the "
    "buckling capacity φ·A·f_ay. Method cited; text not reproduced. Checked against a public online copy of "
    "GB/T 50011-2010 (2024 edition) on 2026-12-21.",
)
GB_55002 = Source(
    title="GB 55002-2021, General code for seismic precaution of buildings and municipal engineering",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="4.3.1 and table 4.3.1",
    note="S ≤ R/γ_RE with γ_RE = 0.80 for the stability of steel columns and braces. Method cited; text not "
    "reproduced. Checked against a public online copy of GB 55002-2021 on 2026-12-21.",
)
GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="MOHURD",
    license_status="method_cited",
    section="7.2.1 and appendix D",
    note="Stability factor φ of section classes a to d from the normalised slenderness, as in G-2302.",
)


def _formula(v, ctx):
    lam, fay, e, area = v["slenderness"], v["yield_strength"], v["elastic_modulus"], v["area"]
    lam_n = lam / math.pi * math.sqrt(fay / e)
    phi = stability_factor(lam_n, v["section_class"])
    psi = 1.0 / (1.0 + CYCLIC * lam_n)
    out = {"stability_factor": phi, "cyclic_factor": psi, "normalised_slenderness": lam_n}
    if v["axial_force"] is not None:
        if v["design_strength"] is None:
            raise CalcError(
                "missing_input",
                "The brace check needs the design strength f.",
                hint="Enter design_strength, or leave out axial_force to get only the unbalanced force.",
            )
        resistance = phi * area * psi * v["design_strength"] / GAMMA_RE_STABILITY / 1e3
        out["brace_resistance"] = resistance
        out["brace_ratio"] = v["axial_force"] / resistance
        if out["brace_ratio"] > 1.0:
            ctx.warn("brace_fails", f"The brace is at {out['brace_ratio']:.2f} of its seismic buckling resistance.")
    if v["layout"] != "single_diagonal":
        tension = area * fay / 1e3
        compression = POST_BUCKLING * phi * area * fay / 1e3
        angle = math.radians(v["brace_angle"])
        out["tension_yield"] = tension
        out["compression_post_buckling"] = compression
        out["unbalanced_vertical"] = (tension - compression) * math.sin(angle)
        out["unbalanced_horizontal"] = (tension + compression) * math.cos(angle)
        direction = "downward" if v["layout"] == "chevron" else "upward"
        ctx.warn(
            "unbalanced_force",
            f"Check the beam as continuous without the brace support, under gravity load and {out['unbalanced_vertical']:.0f} kN "
            f"acting {direction} at the brace point (not needed for roof beams).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Central braces under seismic action: buckling check and chevron beam unbalanced force (GB 50011)",
        version="1.0.0",
        summary=(
            "Checks a central brace of a steel frame under seismic action by GB 50011 clause 8.2.6: buckling with the "
            "cyclic strength reduction ψ = 1/(1 + 0.35·λ_n) and γ_RE = 0.80 from GB 55002, and for chevron (inverted "
            "V) and V braces the unbalanced force on the beam after the compression brace buckles, from the yield "
            "capacity of the tension brace and 0.3 times the buckling capacity of the compression brace."
        ),
        keywords=(
            "chevron brace unbalanced force",
            "V brace beam unbalanced load",
            "inverted V bracing seismic",
            "central brace cyclic reduction",
            "人字形支撑 不平衡力",
            "V形支撑 横梁",
            "中心支撑 抗震验算",
            "支撑 强度降低系数",
        ),
        inputs=(
            Param(
                "layout",
                "Brace layout: chevron (inverted V, braces meet the beam from below), V (from above) or a single "
                "diagonal.",
                kind="choice",
                choices=("chevron", "v", "single_diagonal"),
            ),
            Param("slenderness", "Slenderness ratio of the brace.", symbol="λ", **_POS),
            Param("section_class", "GB 50017 section class for buckling.", kind="choice", choices=tuple(COEFFICIENTS)),
            Param("area", "Section area of each brace.", unit="mm**2", symbol="A_br", **_POS),
            Param("yield_strength", "Yield strength of the brace steel.", unit="MPa", symbol="f_ay", **_POS),
            Param(
                "elastic_modulus",
                "Elastic modulus of the brace steel.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="the value of GB 50017 table 4.4.8",
                **_POS,
            ),
            Param(
                "design_strength",
                "Design strength of the brace steel.",
                unit="MPa",
                symbol="f",
                required=False,
                default=None,
                default_reason="needed only for the brace check",
                **_POS,
            ),
            Param(
                "axial_force",
                "Design compression in the brace from the seismic combination.",
                unit="kN",
                symbol="N",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "brace_angle",
                "Angle between the braces and the beam.",
                unit="deg",
                symbol="θ",
                default=45.0,
                default_reason="a common layout; enter the actual angle",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("brace_ratio", "N/(φ·A_br) over ψ·f/γ_RE.", "1"),
            Output("brace_resistance", "φ·A_br·ψ·f/γ_RE.", "kN", "N_Rd"),
            Output("unbalanced_vertical", "Vertical unbalanced force on the beam.", "kN", "F_v"),
            Output("unbalanced_horizontal", "Horizontal force on the beam from the two braces.", "kN", "F_h"),
            Output("tension_yield", "A_br·f_ay of the tension brace.", "kN", intermediate=True),
            Output("compression_post_buckling", "0.3·φ·A_br·f_ay of the compression brace.", "kN", intermediate=True),
            Output("stability_factor", "φ.", "1", "φ", intermediate=True),
            Output("cyclic_factor", "ψ = 1/(1 + 0.35·λ_n).", "1", "ψ", intermediate=True),
            Output("normalised_slenderness", "λ_n = (λ/π)·√(f_ay/E).", "1", "λ_n", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "N/(φ·A_br) ≤ ψ·f/γ_RE,   γ_RE = 0.80",
            "ψ = 1/(1 + 0.35·λ_n),   λ_n = (λ/π)·√(f_ay/E)",
            "F_v = (A_br·f_ay − 0.3·φ·A_br·f_ay)·sin θ",
            "F_h = (A_br·f_ay + 0.3·φ·A_br·f_ay)·cos θ",
        ),
        assumptions=(
            "Both braces of a chevron or V pair have the same section and angle.",
            "The yield capacity is A·f_ay and the buckling capacity φ·A·f_ay with the nominal yield strength.",
            "The horizontal force on the beam is plain statics of the two brace forces, not a rule of the clause.",
        ),
        limitations=(
            "The beam check itself is not done: apply the unbalanced force to the beam with its gravity load.",
            "Slenderness and width-to-thickness limits for braces (GB 55002, former 8.4.1) are not covered.",
        ),
        sources=(GB_50011, GB_55002, GB_50017),
        related=("mechanical/G-2302", "mechanical/G-8506"),
        formula=_formula,
    )
)
