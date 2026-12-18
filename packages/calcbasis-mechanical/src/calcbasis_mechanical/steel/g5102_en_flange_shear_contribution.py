"""mechanical/G-5102 — EN 1993-1-5 contribution of the flanges to the shear buckling resistance."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5102"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="5.4(1) and (2) (2006 edition with corrigendum AC:2009)",
    note="V_bf,Rd = b_f·t_f²·f_yf/(c·γ_M1)·(1 − (M_Ed/M_f,Rd)²) with c = a·(0.25 + 1.6·b_f·t_f²·f_yf/(t·h_w²·f_yw)), "
    "b_f not larger than 15·ε·t_f on each side of the web; with an axial force M_f,Rd is multiplied by "
    "1 − N_Ed/((A_f1 + A_f2)·f_yf/γ_M0). Method cited; text not reproduced. Checked against the text of "
    "EN 1993-1-5:2006 (BS EN copy with the corrigendum) on 2026-12-18.",
)


def anchorage_length(a: float, bf: float, tf: float, fyf: float, t: float, hw: float, fyw: float) -> float:
    """c of clause 5.4(1), in the unit of a."""
    return a * (0.25 + 1.6 * bf * tf**2 * fyf / (t * hw**2 * fyw))


def _formula(v, ctx):
    bf, tf, fyf = v["flange_width"], v["flange_thickness"], v["flange_yield_strength"]
    hw, t, fyw, a = v["web_depth"], v["web_thickness"], v["web_yield_strength"], v["stiffener_spacing"]
    eps = math.sqrt(235.0 / fyf)
    b_used = min(bf, 30.0 * eps * tf)
    if b_used < bf:
        ctx.warn(
            "flange_width_limited",
            f"The flange width counted is limited to 15·ε·t_f on each side of the web: {b_used:.1f} mm "
            f"instead of {bf:.1f} mm.",
        )
    m_f = v["flange_moment_resistance"]
    if m_f is None:
        m_f = bf * tf * fyf * (hw + tf) / v["gamma_m0"] * 1e-6
    factor = 1.0
    if v["axial_force"] is not None and v["axial_force"] > 0.0:
        capacity = 2.0 * bf * tf * fyf / v["gamma_m0"] * 1e-3
        factor = 1.0 - v["axial_force"] / capacity
        if factor <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"The axial force {v['axial_force']:.0f} kN is not below the resistance of the two flanges, "
                f"{capacity:.0f} kN, so the flanges have nothing left for bending.",
                hint="Check the axial force; with this much of it the flange contribution is zero.",
            )
    m_f_red = m_f * factor
    c = anchorage_length(a, b_used, tf, fyf, t, hw, fyw)
    ratio = v["design_moment"] / m_f_red
    full = b_used * tf**2 * fyf / (c * v["gamma_m1"]) * 1e-3
    if ratio >= 1.0:
        contribution = 0.0
        ctx.warn(
            "flanges_fully_used",
            f"The design moment is {ratio:.2f} times the moment resistance of the flanges alone, so the "
            "flanges contribute nothing to the shear resistance and the web also carries bending; check the "
            "interaction of clause 7.1 (G-5103).",
        )
    else:
        contribution = full * (1.0 - ratio**2)
    return {
        "flange_shear_contribution": contribution,
        "anchorage_length": c,
        "flange_moment_resistance_used": m_f_red,
        "moment_ratio": ratio,
        "unreduced_contribution": full,
        "flange_width_used": b_used,
        "axial_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 flange contribution to shear buckling resistance",
        version="1.0.0",
        summary=(
            "Contribution of the flanges to the shear buckling resistance of a plate girder, V_bf,Rd of "
            "EN 1993-1-5 clause 5.4, for flanges that are not fully used by the bending moment. Returns "
            "V_bf,Rd, the length c over which the flange anchors the tension field and the moment "
            "resistance of the flanges used, with the reduction for an axial force."
        ),
        keywords=(
            "flange contribution to shear resistance",
            "Vbf,Rd",
            "plate girder shear buckling flanges",
            "EN 1993-1-5 clause 5.4",
            "tension field anchorage",
            "翼缘对受剪承载力的贡献",
            "欧标板梁受剪",
            "翼缘贡献",
            "拉力场锚固",
        ),
        inputs=(
            Param(
                "flange_width",
                "Width of the flange with the smaller axial resistance.",
                unit="mm",
                symbol="b_f",
                **_POS,
            ),
            Param("flange_thickness", "Thickness of that flange.", unit="mm", symbol="t_f", **_POS),
            Param("flange_yield_strength", "Yield strength of the flanges.", unit="MPa", symbol="f_yf", **_POS),
            Param("web_depth", "Clear depth of the web between the flanges.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t", **_POS),
            Param("web_yield_strength", "Yield strength of the web.", unit="MPa", symbol="f_yw", **_POS),
            Param(
                "stiffener_spacing",
                "Distance between the transverse stiffeners that bound the panel.",
                unit="mm",
                symbol="a",
                **_POS,
            ),
            Param("design_moment", "Design bending moment in the panel.", unit="kN*m", symbol="M_Ed", hard_min=0.0),
            Param(
                "flange_moment_resistance",
                "Moment resistance of the section made of the effective flanges only. Leave out for a "
                "girder with two equal, fully effective flanges: b_f·t_f·f_yf·(h_w + t_f)/γ_M0 is then used.",
                unit="kN*m",
                symbol="M_f,Rd",
                required=False,
                **_POS,
            ),
            Param(
                "axial_force",
                "Design axial force, if any. It reduces the moment resistance of the flanges.",
                unit="kN",
                symbol="N_Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "gamma_m0",
                "Partial factor γ_M0.",
                symbol="γ_M0",
                default=1.0,
                default_reason="the value recommended by EN 1993-1-1; the National Annex may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "gamma_m1",
                "Partial factor γ_M1.",
                symbol="γ_M1",
                default=1.0,
                default_reason="the value recommended by EN 1993-1-1 for buildings; the National Annex and "
                "the application part (for bridges, EN 1993-2) may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output(
                "flange_shear_contribution", "Contribution of the flanges to the shear resistance.", "kN", "V_bf,Rd"
            ),
            Output("anchorage_length", "Length c of flange that anchors the tension field.", "mm", "c"),
            Output(
                "flange_moment_resistance_used",
                "Moment resistance of the flanges alone, reduced for the axial force.",
                "kN*m",
                "M_f,Rd",
            ),
            Output("moment_ratio", "Design moment divided by the flange moment resistance.", "1", "M_Ed/M_f,Rd"),
            Output(
                "unreduced_contribution",
                "Flange contribution without bending moment.",
                "kN",
                "V_bf,0",
                intermediate=True,
            ),
            Output("flange_width_used", "Flange width counted.", "mm", "b_f,used", intermediate=True),
            Output("axial_factor", "Factor on M_f,Rd for the axial force.", "1", "k_N", intermediate=True),
        ),
        formulas=(
            "V_bf,Rd = b_f·t_f²·f_yf/(c·γ_M1)·(1 − (M_Ed/M_f,Rd)²)",
            "c = a·(0.25 + 1.6·b_f·t_f²·f_yf/(t·h_w²·f_yw))",
            "k_N = 1 − N_Ed/(2·b_f·t_f·f_yf/γ_M0)",
            "M_f,Rd = b_f·t_f·f_yf·(h_w + t_f)/γ_M0",
        ),
        assumptions=(
            "b_f is not taken larger than 15·ε·t_f on each side of the web, with ε = √(235/f_yf); the limit "
            "applied is 30·ε·t_f in total.",
            "The last expression is used only when no flange moment resistance is entered; it is the couple "
            "of two equal flanges at the distance between their centroids. The axial factor likewise takes "
            "the two flanges as equal.",
            "When the design moment reaches M_f,Rd the flange contribution is zero.",
        ),
        limitations=(
            "The total V_bw,Rd + V_bf,Rd may not exceed η·f_yw·h_w·t/(√3·γ_M1); the web part and that limit "
            "come from G-5101.",
            "Flanges of class 4 need their effective area in M_f,Rd; enter it yourself in that case. Unequal "
            "flanges also need M_f,Rd entered.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5101", "mechanical/G-5103", "mechanical/G-5005"),
        formula=_formula,
    )
)
