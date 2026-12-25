"""mechanical/G-7776 — beam-column of an existing building in the linear procedure, AISC 342-22 section C3.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7776"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _interaction(ratio, turn, slope, high):
    return 1.0 - ratio / slope if ratio < turn else high * (1.0 - ratio)


def _lowered(factor, plastic, strength, first, axis):
    # equation C2-1: a member that buckles before its plastic moment keeps less ductility
    if factor <= 1.0 or strength >= plastic:
        return factor
    if first is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: buckling governs about the {axis} axis, so the first-yield moment is needed. No result is returned.",
            hint=f"Enter yield_moment_{axis}, the expected yield stress times the elastic section modulus.",
        )
    if 0.7 * first >= plastic:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the first-yield moment about the {axis} axis does not fit the plastic moment. No result is returned.",
            hint="The first-yield moment is below the plastic moment.",
        )
    return max(factor - (factor - 1.0) * (plastic - strength) / (plastic - 0.7 * first), 1.0)


def _formula(v, ctx):
    trust, force = v["knowledge_factor"], v["axial_force"]
    yielding = force / v["axial_yield_strength"]
    pull = v["axial_type"] == "tension"
    member = force / v["axial_strength"]
    if v["axial_strength"] > v["axial_yield_strength"] * (1.0 + 1e-9) and not pull:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the compressive strength is above the yield strength of the section. No result is returned.",
            hint="Check axial_strength and axial_yield_strength.",
        )
    if yielding >= 1.0 or member >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force alone uses the full strength. No result is returned.",
            hint="The member fails in the axial check. Strengthen it, or reduce the axial force.",
        )
    px, py = v["plastic_moment_x"], v["plastic_moment_y"]
    section_x = _interaction(yielding, 0.2 * trust, 2.0, 1.125) * px
    if v["section"] == "wide_flange":
        section_y = _interaction(yielding, 0.4 * trust, 4.0, 1.5) * py
    else:
        section_y = _interaction(yielding, 0.2 * trust, 2.0, 1.125) * py
    side = _interaction(member, 0.2 * trust, 2.0, 1.125)
    given = [v[n] for n in ("ltb_moment_x", "local_buckling_moment_x") if v[n] is not None]
    free_x = min(given) if given else px
    member_x = side * free_x
    free_y = v["local_buckling_moment_y"]
    member_y = section_y if free_y is None or free_y >= py else side * free_y
    mx, my = v["m_factor_x"], v["m_factor_y"]
    if yielding > 0.6 and max(mx, my) > 1.0:
        mx = my = 1.0
        ctx.warn(
            "stays_elastic",
            "The axial force is above 0.6 of the yield strength. The member must stay elastic in bending, so m = 1 is used.",
        )
    lower_x = _lowered(mx, px, free_x, v["yield_moment_x"], "x")
    lower_y = _lowered(my, py, py if free_y is None else free_y, v["yield_moment_y"], "y")
    bend_x, bend_y = v["moment_x"], v["moment_y"]
    keep = v["small_minor_moment"] == "count" or bend_y >= 0.15 * section_y
    keep_member = v["small_minor_moment"] == "count" or bend_y >= 0.15 * member_y
    out = {
        "section_use": (bend_x / (mx * section_x) + (bend_y / (my * section_y) if keep else 0.0)) / trust,
        "member_use": (bend_x / (lower_x * member_x) + (bend_y / (lower_y * member_y) if keep_member else 0.0)) / trust,
        "section_moment_x": section_x,
        "section_moment_y": section_y,
        "member_moment_x": member_x,
        "member_moment_y": member_y,
        "member_factor_x": lower_x,
        "member_factor_y": lower_y,
        "yield_ratio": yielding,
    }
    if pull:
        if v["yielding_tension"] is not None:
            out["tension_use"] = v["yielding_tension"] / (v["m_factor_tension"] * v["axial_strength"] * trust)
    else:
        out["yield_use"] = yielding / (0.75 * trust)
        out["buckling_use"] = member / trust
    out["use"] = max(
        out[n] for n in ("section_use", "member_use", "yield_use", "buckling_use", "tension_use") if n in out
    )
    if out["use"] > 1.0:
        ctx.warn("strength_exceeded", "At least one check is above 1. The member does not meet this performance level.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column with axial force and bending in an existing building: linear seismic check with m-factors (AISC 342-22)",
        version="1.0.0",
        summary="Checks a steel column, brace or beam with axial force and bending against the linear procedure for existing buildings: strength of the section, strength of the member and axial limits, with m-factors as inputs.",
        keywords=(
            "AISC 342",
            "existing building seismic evaluation",
            "既有结构 抗震评估 AISC 342",
            "existing steel column evaluation",
            "m-factor linear procedure column",
            "deformation-controlled moment force-controlled axial",
            "column P-M interaction ASCE 41 steel",
            "retrofit steel column check",
            "既有钢柱 抗震鉴定",
            "钢柱 压弯 m 系数",
            "线性方法 延性系数 钢柱",
            "ASCE 41 钢柱 验算",
        ),
        inputs=(
            Param("axial_type", "compression or tension.", kind="choice", choices=("compression", "tension")),
            Param("axial_force", "Axial force as a force-controlled action.", unit="kN", symbol="P_UF", hard_min=0.0),
            Param(
                "axial_yield_strength",
                "Expected yield strength of the section, F_ye·A_g.",
                unit="kN",
                symbol="P_ye",
                **_POS,
            ),
            Param(
                "axial_strength",
                "In compression: lower-bound compressive strength of the member. In tension: tensile strength, expected if tension yields, otherwise lower-bound.",
                unit="kN",
                symbol="P_C",
                **_POS,
            ),
            Param(
                "section",
                "wide_flange: I-shape, with its own rule about the weak axis. other: tubes, boxes and all other sections.",
                kind="choice",
                choices=("wide_flange", "other"),
            ),
            Param(
                "plastic_moment_x",
                "Expected plastic moment about the strong axis without axial force.",
                unit="kN*m",
                symbol="M_pex",
                **_POS,
            ),
            Param(
                "plastic_moment_y",
                "Expected plastic moment about the weak axis without axial force.",
                unit="kN*m",
                symbol="M_pey",
                **_POS,
            ),
            Param(
                "moment_x",
                "Moment about the strong axis from the linear analysis.",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
            ),
            Param(
                "moment_y",
                "Moment about the weak axis from the linear analysis.",
                unit="kN*m",
                symbol="M_y",
                hard_min=0.0,
                default=0.0,
                default_reason="Bending in one plane.",
            ),
            Param(
                "m_factor_x",
                "Factor m for bending about the strong axis at this axial force and performance level, from G-7769. Enter 1 if bending is force-controlled.",
                unit="1",
                symbol="m_x",
                hard_min=1.0,
                hard_max=30.0,
            ),
            Param(
                "m_factor_y",
                "The same about the weak axis.",
                unit="1",
                symbol="m_y",
                default=1.0,
                default_reason="Force-controlled.",
                hard_min=1.0,
                hard_max=30.0,
            ),
            Param(
                "ltb_moment_x",
                "Lateral-torsional buckling moment without axial force and without the cap at the plastic moment. Leave out for sections that do not buckle sideways.",
                unit="kN*m",
                symbol="M_LTB",
                required=False,
                **_POS,
            ),
            Param(
                "local_buckling_moment_x",
                "Local buckling moment about the strong axis, if local buckling governs.",
                unit="kN*m",
                symbol="M_LBx",
                required=False,
                **_POS,
            ),
            Param(
                "local_buckling_moment_y",
                "Local buckling moment about the weak axis, if local buckling governs.",
                unit="kN*m",
                symbol="M_LBy",
                required=False,
                **_POS,
            ),
            Param(
                "yield_moment_x",
                "Expected first-yield moment F_ye·S about the strong axis. Needed when buckling governs and m is above 1.",
                unit="kN*m",
                symbol="M_yx",
                required=False,
                **_POS,
            ),
            Param(
                "yield_moment_y", "The same about the weak axis.", unit="kN*m", symbol="M_yy", required=False, **_POS
            ),
            Param(
                "yielding_tension",
                "Tension as a deformation-controlled action, for members that yield in tension.",
                unit="kN",
                symbol="P_UD",
                required=False,
                **_POS,
            ),
            Param(
                "m_factor_tension",
                "Factor m for axial tension, from G-7773.",
                unit="1",
                symbol="m_t",
                default=1.0,
                default_reason="No yielding in tension.",
                hard_min=1.0,
                hard_max=30.0,
            ),
            Param(
                "small_minor_moment",
                "count: always count the weak-axis moment. neglect: leave it out when it is below 0.15 of its strength, which the standard permits.",
                kind="choice",
                choices=("count", "neglect"),
                default="count",
                default_reason="Safe side.",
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
            Output("use", "Largest of all checks. At most 1.", "1", "U"),
            Output("section_use", "Section strength check.", "1", "U_s"),
            Output("member_use", "Member strength check.", "1", "U_m"),
            Output("yield_use", "Axial force against 0.75 of the yield strength, compression only.", "1", "U_y"),
            Output("buckling_use", "Axial force against the compressive strength.", "1", "U_b"),
            Output("tension_use", "Yielding in tension.", "1", "U_t"),
            Output("section_moment_x", "Plastic moment of the section with axial force, strong axis.", "kN*m", "M_pcx"),
            Output("section_moment_y", "The same, weak axis.", "kN*m", "M_pcy"),
            Output("member_moment_x", "Moment strength of the member with axial force, strong axis.", "kN*m", "M_Cx"),
            Output("member_moment_y", "The same, weak axis.", "kN*m", "M_Cy"),
            Output("member_factor_x", "Factor m in the member check, strong axis.", "1", "m_ex", intermediate=True),
            Output("member_factor_y", "The same, weak axis.", "1", "m_ey", intermediate=True),
            Output("yield_ratio", "Axial force over yield strength.", "1", "p", intermediate=True),
        ),
        formulas=(
            "p = P_UF/P_ye, c = P_UF/P_C",
            "f(r) = 1 − r/2 for r < 0.2·κ, 9/8·(1 − r) above",
            "M_pcx = f(p)·M_pex, M_pcy = f(p)·M_pey",
            "wide flange: M_pcy = (1 − p/4)·M_pey for p < 0.4·κ, 3/2·(1 − p)·M_pey above",
            "U_s = (M_x/(m_x·M_pcx) + M_y/(m_y·M_pcy))/κ",
            "M_Cx = f(c)·min(M_LTB, M_LBx), M_Cy = M_pcy, or f(c)·M_LBy",
            "m_e = m − (m − 1)·(M_pe − M_CE)/(M_pe − 0.7·M_y1) ≥ 1",
            "U_m = (M_x/(m_ex·M_Cx) + M_y/(m_ey·M_Cy))/κ",
            "compression: U_y = P_UF/(0.75·κ·P_ye), U_b = P_UF/(κ·P_C)",
            "tension yielding: U_t = P_UD/(m_t·κ·P_C)",
            "U = max(U_s, U_m, U_y, U_b, U_t)",
        ),
        assumptions=(
            "The moments about both axes are at the same place and time.",
            "Without a buckling moment the member moment starts from the plastic moment.",
            "M_CE is the governing buckling moment, M_y1 the first-yield moment.",
        ),
        limitations=(
            "AISC 342 works together with ASCE/SEI 41, which sets the seismic hazard, the analysis and the demands. These are inputs.",
            "If shear yields before bending, use the shear check of section C3.4a.3 instead.",
            "For the P-delta effect include it in the moments.",
            "Members with an axial force below 10 % of their strength may be checked as beams with G-7768.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 342-22, Seismic Provisions for Evaluation and Retrofit of Existing Structural Steel Buildings, August 1, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section C3.4a.2 and C3.4a.1, equations C3-4 to C3-14; equation C2-1",
                note="Section and member interaction, axial limits and the reduced factor m_e. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7769",
            "mechanical/G-7768",
            "mechanical/G-7775",
        ),
        formula=_formula,
    )
)
