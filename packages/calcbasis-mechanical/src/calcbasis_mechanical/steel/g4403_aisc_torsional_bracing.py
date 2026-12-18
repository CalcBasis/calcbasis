"""mechanical/G-4403 — point torsional bracing of beams, AISC 360 appendix 6.3.2a."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4403"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_A6 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, appendix 6, section 6.3.2a (point "
    "torsional bracing of beams)",
    publisher="AISC",
    license_status="method_cited",
    note="2016 edition: M_br = 0.02·M_r (A-6-9); β_br = β_T/(1 − β_T/β_sec) (A-6-10); β_T = (1/φ)·2.4·L/"
    "(n·E·I_yeff)·(M_r/C_b)² (LRFD, A-6-11a) or Ω·2.4·L/(n·E·I_yeff)·(M_r/C_b)² (ASD, A-6-11b), φ = 0.75, "
    "Ω = 3.00; β_sec = 3.3·E/h_o·(1.5·h_o·t_w³/12 + t_st·b_s³/12) (A-6-12). Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18. Later printings of "
    "the 2016 edition and the 2022 edition were not read and may give a different coefficient in β_T.",
)


def system_stiffness(moment_nmm, span, count, e, iy_eff, cb, basis):
    """Required overall brace system stiffness β_T in N·mm/rad."""
    factor = 1.0 / 0.75 if basis == "LRFD" else 3.00
    return factor * 2.4 * span / (count * e * iy_eff) * (moment_nmm / cb) ** 2


def web_stiffness(e, ho, tw, tst, bs):
    """Web distortional stiffness β_sec in N·mm/rad, including a web stiffener when given."""
    return 3.3 * e / ho * (1.5 * ho * tw**3 / 12.0 + tst * bs**3 / 12.0)


def _formula(v, ctx):
    count = v["brace_count"]
    if abs(count - round(count)) > 1e-9:
        raise CalcError(
            "invalid_value",
            f"brace_count must be a whole number; got {count:g}.",
            hint="Give the number of braced points within the span.",
        )
    mr = v["required_moment"] * 1.0e6
    span = v["span"] * 1000.0
    beta_t = system_stiffness(mr, span, count, v["elastic_modulus"], v["effective_inertia"], v["cb"], v["design_basis"])
    out = {"brace_moment": 0.02 * v["required_moment"], "system_stiffness": beta_t / 1.0e6}
    ctx.warn(
        "edition_2016_first_printing",
        "β_T uses the coefficient 2.4 of equation A-6-11 as printed in ANSI/AISC 360-16 on July 7, 2016. Later "
        "printings and the 2022 edition were not read and may require a larger stiffness; check the edition "
        "that governs the design.",
    )
    web = (v["flange_centroid_distance"], v["web_thickness"])
    if (web[0] is None) != (web[1] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: flange_centroid_distance and web_thickness go together; one was given without the other.",
            hint="Give both to include web distortion, or neither.",
        )
    if web[0] is None:
        out["brace_stiffness"] = out["system_stiffness"]
        ctx.warn(
            "web_distortion_not_included",
            "No web dimensions were given: the required brace stiffness equals β_T, which is only right when "
            "the web cannot distort (full-depth stiffeners or a cross-frame attached near both flanges).",
        )
    else:
        beta_sec = web_stiffness(v["elastic_modulus"], web[0], web[1], v["stiffener_thickness"], v["stiffener_width"])
        out["web_stiffness"] = beta_sec / 1.0e6
        if beta_sec <= beta_t:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} cannot size the brace: the web distortional stiffness ({beta_sec / 1e6:.0f} kN·m/rad) "
                f"is not above the required system stiffness ({beta_t / 1e6:.0f} kN·m/rad), so no brace is "
                "stiff enough. No result is returned.",
                hint="Add or enlarge a web stiffener at the brace, or add braces.",
            )
        out["brace_stiffness"] = beta_t / (1.0 - beta_t / beta_sec) / 1.0e6
    if v["provided_stiffness"] is not None:
        out["stiffness_utilization"] = out["brace_stiffness"] / v["provided_stiffness"]
        if out["stiffness_utilization"] > 1.0:
            ctx.warn(
                "brace_too_flexible",
                f"The required brace stiffness is {out['stiffness_utilization']:.2f} times the stiffness provided.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Point torsional bracing of beams (AISC 360 appendix 6.3.2)",
        version="1.1.0",
        summary=(
            "Required moment and stiffness of point torsional braces of a beam (cross-frames, diaphragms, or "
            "a deck or floor beam attached to the flange) by AISC 360 appendix 6.3.2a, 2016 edition. The brace "
            "moment is M_br = 0.02·M_r. The required brace stiffness is β_br = β_T/(1 − β_T/β_sec), where β_T is "
            "the required overall system stiffness and β_sec the distortional stiffness of the beam web with "
            "its stiffener."
        ),
        keywords=(
            "AISC 360",
            "appendix 6",
            "torsional bracing",
            "cross-frame",
            "diaphragm bracing",
            "web distortional stiffness",
            "beam bracing stiffness",
            "LRFD",
            "ASD",
            "美标",
            "梁扭转支撑",
            "横向联系",
            "腹板畸变刚度",
            "支撑刚度",
        ),
        inputs=(
            Param(
                "required_moment",
                "Largest required flexural strength of the beam within the span.",
                unit="kN*m",
                symbol="M_r",
                **_POS,
            ),
            Param("span", "Span of the beam.", unit="m", symbol="L", **_POS),
            Param("brace_count", "Number of braced points within the span.", symbol="n", hard_min=1.0, hard_max=50.0),
            Param(
                "effective_inertia",
                "Effective out-of-plane moment of inertia, I_yeff = I_yc + (t/c)·I_yt; equal to I_y for a doubly "
                "symmetric section.",
                unit="mm**4",
                symbol="I_yeff",
                **_POS,
            ),
            Param(
                "design_basis",
                "LRFD: φ = 0.75. ASD: Ω = 3.00. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "cb",
                "Lateral-torsional buckling modification factor (see G-3001).",
                symbol="C_b",
                default=1.0,
                default_reason="uniform moment, the conservative case",
                hard_min=1.0,
                soft_max=3.0,
                range_reason="C_b lies between 1.0 and 3.0 for the usual moment diagrams.",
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
                "flange_centroid_distance",
                "Distance between flange centroids, to include web distortion. Optional, with web_thickness.",
                unit="mm",
                symbol="h_o",
                required=False,
                **_POS,
            ),
            Param("web_thickness", "Beam web thickness.", unit="mm", symbol="t_w", required=False, **_POS),
            Param(
                "stiffener_thickness",
                "Thickness of the web stiffener at the brace.",
                unit="mm",
                symbol="t_st",
                default=0.0,
                default_reason="no web stiffener",
                hard_min=0.0,
            ),
            Param(
                "stiffener_width",
                "Stiffener width for a one-sided stiffener; twice the individual width for a pair.",
                unit="mm",
                symbol="b_s",
                default=0.0,
                default_reason="no web stiffener",
                hard_min=0.0,
            ),
            Param(
                "provided_stiffness",
                "Torsional stiffness of the brace as built (moment per radian), to compare. Optional.",
                unit="kN*m",
                symbol="β_b",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("brace_moment", "Required flexural strength of the brace.", "kN*m", "M_br"),
            Output("brace_stiffness", "Required torsional stiffness of the brace, per radian.", "kN*m", "β_br"),
            Output(
                "stiffness_utilization",
                "Required over provided brace stiffness, when the provided stiffness is given.",
                "1",
            ),
            Output(
                "system_stiffness", "Required overall system stiffness, per radian.", "kN*m", "β_T", intermediate=True
            ),
            Output("web_stiffness", "Web distortional stiffness, per radian.", "kN*m", "β_sec", intermediate=True),
        ),
        formulas=(
            "M_br = 0.02·M_r",
            "β_br = β_T/(1 − β_T/β_sec)",
            "β_T = (1/φ)·2.4·L/(n·E·I_yeff)·(M_r/C_b)²,   φ = 0.75",
            "β_sec = 3.3·E/h_o·(1.5·h_o·t_w³/12 + t_st·b_s³/12)",
        ),
        assumptions=(
            "The braces are spaced so that the beam segments between them can develop the required moment.",
            "The stiffnesses are moments per radian of twist, reported in kN·m.",
            "For ASD, Ω = 3.00 takes the place of 1/φ in β_T.",
        ),
        limitations=(
            "Point bracing only; continuous torsional bracing (6.3.2b) is not covered.",
            "Equations of the 2016 edition as printed on July 7, 2016. Later printings and the 2022 edition were not "
            "read: check the coefficient of β_T against the edition the design must follow.",
            "The stiffness of the brace itself (for example 6·E·I/S of a diaphragm) is an input.",
        ),
        sources=(AISC_A6,),
        related=("mechanical/G-4402", "mechanical/G-4401", "mechanical/G-3001"),
        formula=_formula,
    )
)
