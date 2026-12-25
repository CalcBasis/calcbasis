"""mechanical/G-7780 — capacity forces in existing braced frames, AISC 342-22 chapter E."""

from __future__ import annotations

from math import cos, pi, sin

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7780"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _need(v, names, what):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {what} needs {', '.join(missing)}. No result is returned.",
            hint="Enter the values.",
        )


def _beam_factor(v, ctx):
    if v["performance_level"] == "immediate_occupancy":
        return 1.0
    names = (
        "beam_slenderness",
        "compact_limit",
        "slender_limit",
        "unbraced_length",
        "plastic_length",
        "inelastic_length",
    )
    if any(v[n] is None for n in names):
        return None
    share = 0.0
    for value, low, high in (names[:3], names[3:]):
        if v[high] <= v[low]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {high} must be above {low}. No result is returned.",
                hint="Check the limits.",
            )
        share = max(share, min(max((v[value] - v[low]) / (v[high] - v[low]), 0.0), 1.0))
    if share > 0.0:
        ctx.warn(
            "factor_reduced",
            "The beam is not compact, or its top flange is not braced closely enough. The factor m is reduced.",
        )
    return 2.5 - 1.5 * share


def _formula(v, ctx):
    trust, kind = v["knowledge_factor"], v["frame"]
    if kind == "v_braced":
        _need(v, ("tension_strength", "compression_strength", "brace_angle", "beam_span"), "a V-braced frame")
        pull, push, angle = v["tension_strength"], v["compression_strength"], v["brace_angle"] * pi / 180.0
        if push > pull:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the brace is stronger in compression than in tension. No result is returned.",
                hint="Check the two strengths.",
            )
        lift = {"after": (pull - 0.3 * push) * sin(angle), "at": (pull - push) * sin(angle)}
        out = {
            "vertical_after_buckling": lift["after"],
            "vertical_at_buckling": lift["at"],
            "horizontal_after_buckling": (pull + 0.3 * push) * cos(angle),
            "horizontal_at_buckling": (pull + push) * cos(angle),
        }
        span, load = v["beam_span"], v["gravity_load"]
        sign = 1.0 if v["braces_meet"] == "below_beam" else -1.0
        moments = [load * span**2 / 8.0 + sign * f * span / 4.0 for f in lift.values()]
        out["beam_moment"] = max(moments, key=abs)
        factor = _beam_factor(v, ctx)
        if factor is not None:
            out["beam_factor"] = factor
        if v["beam_strength"] is not None:
            used = 1.0 if factor is None else factor
            out["beam_use"] = abs(out["beam_moment"]) / (used * trust * v["beam_strength"])
            if out["beam_use"] > 1.0:
                ctx.warn(
                    "beam_too_weak",
                    "The beam cannot carry the unbalanced force. The brace in tension will not reach its yield strength.",
                )
    elif kind == "eccentric":
        _need(v, ("link_length", "link_shear_strength", "link_moment_strength"), "an eccentrically braced frame")
        by_moment = 2.0 * v["link_moment_strength"] / v["link_length"]
        least = min(v["link_shear_strength"], by_moment)
        out = {
            "link_shear": least,
            "capacity_shear": 1.25 * least,
            "capacity_moment": 1.25 * least * v["link_length"] / 2.0,
        }
        out["link_length_ratio"] = v["link_length"] * v["link_shear_strength"] / v["link_moment_strength"]
        if v["link_axial_ratio"] is not None and v["link_axial_ratio"] > 0.6:
            ctx.warn(
                "link_stays_elastic",
                "The axial force in the link is above 0.6 of its yield strength. The link must stay elastic, m = 1.",
            )
    else:
        _need(v, ("core_area", "core_yield_strength"), "a buckling-restrained brace")
        expected = v["core_area"] * 1e2 * v["core_yield_strength"] / 1e3
        out = {
            "brace_strength": expected,
            "largest_tension": v["hardening_factor"] * expected,
            "largest_compression": v["compression_factor"] * v["hardening_factor"] * expected,
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Existing braced frame: capacity forces from V-braces, links and restrained braces (AISC 342-22)",
        version="1.0.0",
        summary="Forces that the beams, columns and joints of an existing braced frame must carry when the braces or links yield: the unbalanced force of V-braces, 1.25 times the link strength, or the largest forces of buckling-restrained braces.",
        keywords=(
            "AISC 342",
            "existing building seismic evaluation",
            "既有结构 抗震评估 AISC 342",
            "chevron brace unbalanced load existing beam",
            "inverted V braced frame beam evaluation",
            "EBF link 1.25 expected strength",
            "BRB maximum force beta omega",
            "braced frame retrofit capacity forces",
            "人字形支撑 不平衡力 横梁",
            "既有支撑框架 评估",
            "偏心支撑 消能梁段 1.25",
            "防屈曲支撑 最大内力",
            "V 形支撑 梁 m 系数",
        ),
        inputs=(
            Param(
                "frame",
                "v_braced: V-braces or inverted V-braces. eccentric: eccentrically braced frame with a link. restrained: buckling-restrained braces.",
                kind="choice",
                choices=("v_braced", "eccentric", "restrained"),
            ),
            Param(
                "tension_strength",
                "Expected yield strength of one brace in tension.",
                unit="kN",
                symbol="T_CE",
                required=False,
                **_POS,
            ),
            Param(
                "compression_strength",
                "Expected buckling strength of the other brace.",
                unit="kN",
                symbol="P_CE",
                required=False,
                **_POS,
            ),
            Param(
                "brace_angle",
                "Angle of the braces to the horizontal.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_max=89.0,
                **_POS,
            ),
            Param(
                "beam_span",
                "Span of the beam that the braces meet in the middle.",
                unit="m",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param(
                "braces_meet",
                "below_beam: inverted V, the braces are below the beam and pull it down. above_beam: V, the braces are above the beam and pull it up.",
                kind="choice",
                choices=("below_beam", "above_beam"),
                default="below_beam",
                default_reason="Inverted V-braces are more common.",
            ),
            Param(
                "gravity_load",
                "Gravity load on the beam for the seismic case, without help from the braces.",
                unit="kN/m",
                symbol="w",
                hard_min=0.0,
                default=0.0,
                default_reason="Seismic part only.",
            ),
            Param(
                "beam_strength",
                "Moment strength of the beam at its axial force, expected value if m is above 1.",
                unit="kN*m",
                symbol="M_C",
                required=False,
                **_POS,
            ),
            Param(
                "performance_level",
                "Performance level for the factor m of the beam.",
                kind="choice",
                choices=("collapse_prevention", "life_safety", "immediate_occupancy"),
                default="life_safety",
                default_reason="Common goal.",
            ),
            Param(
                "beam_slenderness",
                "Largest width-to-thickness ratio of the beam over its limits. Enter it together with the next five values to get the factor m of the beam.",
                unit="1",
                symbol="λ",
                required=False,
                **_POS,
            ),
            Param(
                "compact_limit",
                "Limit of a compact element for the same part.",
                unit="1",
                symbol="λ_p",
                required=False,
                **_POS,
            ),
            Param(
                "slender_limit",
                "Limit of a noncompact element for the same part.",
                unit="1",
                symbol="λ_r",
                required=False,
                **_POS,
            ),
            Param(
                "unbraced_length",
                "Distance between the braces of the top flange.",
                unit="m",
                symbol="L_b",
                required=False,
                **_POS,
            ),
            Param("plastic_length", "Limit L_p of AISC 360 chapter F.", unit="m", symbol="L_p", required=False, **_POS),
            Param(
                "inelastic_length", "Limit L_r of AISC 360 chapter F.", unit="m", symbol="L_r", required=False, **_POS
            ),
            Param("link_length", "Length of the link.", unit="m", symbol="e", required=False, **_POS),
            Param(
                "link_shear_strength",
                "Expected shear strength of the link.",
                unit="kN",
                symbol="V_CE",
                required=False,
                **_POS,
            ),
            Param(
                "link_moment_strength",
                "Expected moment strength of the link.",
                unit="kN*m",
                symbol="M_CE",
                required=False,
                **_POS,
            ),
            Param(
                "link_axial_ratio",
                "Axial force in the link over its yield strength.",
                unit="1",
                symbol="P_UF/P_ye",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "core_area", "Area of the yielding steel core.", unit="cm^2", symbol="A_core", required=False, **_POS
            ),
            Param(
                "core_yield_strength",
                "Expected yield stress of the core.",
                unit="MPa",
                symbol="F_ye",
                required=False,
                **_POS,
            ),
            Param(
                "hardening_factor",
                "Factor for strain hardening, from tests.",
                unit="1",
                symbol="ω",
                default=1.3,
                default_reason="Value of AISC 342 without tests.",
                hard_min=1.0,
                hard_max=2.5,
            ),
            Param(
                "compression_factor",
                "Factor for more strength in compression, from tests.",
                unit="1",
                symbol="β",
                default=1.1,
                default_reason="Value of AISC 342 without tests.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "knowledge_factor",
                "Knowledge factor from section 6.2.4 of ASCE/SEI 41. It is 0.75 for cast and wrought iron.",
                unit="1",
                symbol="κ",
                default=1.0,
                default_reason="Comprehensive data on the building.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("vertical_after_buckling", "Unbalanced vertical force on the beam after buckling.", "kN", "Q_1"),
            Output("vertical_at_buckling", "The same with the full buckling strength.", "kN", "Q_2"),
            Output("horizontal_after_buckling", "Horizontal force from both braces after buckling.", "kN", "H_1"),
            Output("horizontal_at_buckling", "The same with the full buckling strength.", "kN", "H_2"),
            Output("beam_moment", "Governing moment in the middle of the beam. Positive sags.", "kN*m", "M_beam"),
            Output("beam_factor", "Factor m of the beam.", "1", "m"),
            Output(
                "beam_use",
                "Moment over strength of the beam. Without a factor m the beam counts as force-controlled.",
                "1",
                "U",
            ),
            Output("link_shear", "Expected shear in the link when it yields.", "kN", "V_link"),
            Output("capacity_shear", "Link shear for the design of all other parts.", "kN", "V_cap"),
            Output("capacity_moment", "Link end moment for the design of all other parts.", "kN*m", "M_cap"),
            Output(
                "link_length_ratio",
                "Length of the link over M_CE/V_CE. Up to 1.6 shear governs, from 2.6 bending governs.",
                "1",
                "ρ_e",
                intermediate=True,
            ),
            Output("brace_strength", "Expected strength of the restrained brace.", "kN", "P_ysc"),
            Output("largest_tension", "Largest tension for beams, columns and joints.", "kN", "T_max"),
            Output("largest_compression", "Largest compression for beams, columns and joints.", "kN", "P_max"),
        ),
        formulas=(
            "Q_1 = (T_CE − 0.3·P_CE)·sin θ, H_1 = (T_CE + 0.3·P_CE)·cos θ",
            "Q_2 = (T_CE − P_CE)·sin θ, H_2 = (T_CE + P_CE)·cos θ",
            "M_beam = w·L²/8 ± Q·L/4 (+ inverted V, − V)",
            "m = 2.5 − 1.5·s, m = 1 for immediate occupancy",
            "s = max((λ − λ_p)/(λ_r − λ_p), (L_b − L_p)/(L_r − L_p)), 0 ≤ s ≤ 1",
            "U = M_beam/(m·κ·M_C)",
            "V_link = min(V_CE, 2·M_CE/e), V_cap = 1.25·V_link, M_cap = V_cap·e/2",
            "ρ_e = e·V_CE/M_CE",
            "P_ysc = A_core·F_ye, T_max = ω·P_ysc, P_max = β·ω·P_ysc",
        ),
        assumptions=(
            "The beam is simply supported and both braces have the same angle and section.",
            "Between the two cases of the standard the factor m follows the worse of slenderness and bracing distance.",
        ),
        limitations=(
            "AISC 342 works together with ASCE/SEI 41, which sets the seismic hazard, the analysis and the demands. These are inputs.",
            "The horizontal forces also bring axial force into the beam. Check the beam with G-7776.",
            "Restrained braces need tests to AISC 341 section K3 at the larger of the BSE-1N deformation and 65 % of the BSE-2N deformation.",
            "The connections must be checked for the same forces.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 342-22, Seismic Provisions for Evaluation and Retrofit of Existing Structural Steel Buildings, August 1, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections E1.4b, E2.4b, E3.3 and C3.3a",
                note="Unbalanced force of V-braces and factor m of the beam, 1.25 times the link strength, largest forces of restrained braces. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Equilibrium at the point where the braces meet and the moment of a simple beam.",
            ),
        ),
        related=(
            "mechanical/G-7773",
            "mechanical/G-7776",
            "mechanical/G-8503",
        ),
        formula=_formula,
    )
)
