"""mechanical/G-7737 — stainless steel member with bending and axial force, AISC 370-25 chapter H."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}


CALC_ID = "mechanical/G-7737"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    tension, force, axial = v["axial_type"] == "tension", v["axial_force"], v["axial_strength"]
    strong, weak = v["moment_x"] / v["strength_x"], 0.0
    if v["moment_y"] > 0.0:
        if v["strength_y"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the available strength about the second axis is missing. No result is returned.",
                hint="Enter strength_y, or set moment_y to 0.",
            )
        weak = v["moment_y"] / v["strength_y"]
    ratio = force / axial
    out = {"axial_ratio": ratio, "bending_ratio": strong + weak}
    if v["section"] == "symmetric":
        total = ratio + 8.0 / 9.0 * (strong + weak) if ratio >= 0.2 else ratio / 2.0 + strong + weak
    elif not tension:
        total = ratio + strong + weak
    else:
        if v["tension_strength_x"] is None or (v["moment_y"] > 0.0 and v["tension_strength_y"] is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the bending strength for yielding of the tension edge is missing. No result is returned.",
                hint="Enter tension_strength_x, and tension_strength_y with a second moment.",
            )
        edge = (
            v["moment_x"] / v["tension_strength_x"]
            + (v["moment_y"] / v["tension_strength_y"] if v["moment_y"] > 0.0 else 0.0)
            + ratio
        )
        total = max(edge, strong + weak - ratio)
        out["tension_edge_use"] = edge
    out["interaction"] = total
    if v["weak_inertia"] is not None and v["unbraced_length"] is not None:
        if not tension or v["section"] != "symmetric":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the increase of C_b is only for doubly symmetric members in tension. No result is returned.",
                hint="Leave out weak_inertia and unbraced_length.",
            )
        if v["alloy_family"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the alloy family is missing. No result is returned.",
                hint="Enter alloy_family.",
            )
        euler = pi**2 * MODULUS[v["alloy_family"]] * v["weak_inertia"] * 1e4 / v["unbraced_length"] ** 2 / 1e3
        out["euler_force"] = euler
        out["moment_factor_increase"] = sqrt(1.0 + (1.0 if v["design_method"] == "LRFD" else 1.6) * force / euler)
    holes = [
        v[n]
        for n in (
            "flange_gross_area",
            "flange_net_area",
            "yield_strength",
            "tensile_strength",
            "section_modulus",
            "plastic_modulus",
            "rupture_strength",
        )
    ]
    if any(x is not None for x in holes):
        if any(x is None for x in holes):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the check at the bolt holes needs all seven values. No result is returned.",
                hint="Enter the flange areas, both strengths, both section moduli and the rupture strength of the net section.",
            )
        gross, net, fy, fu, elastic, plastic, rupture = holes
        if net > gross:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the net flange area is above the gross one. No result is returned.",
                hint="Check the two areas.",
            )
        nominal = (fu * net / gross * elastic if fu * net < fy * gross else fy * plastic) / 1e3
        available = 0.90 * nominal if v["design_method"] == "LRFD" else nominal / 1.67
        out["hole_moment_strength"] = available
        out["hole_interaction"] = (force if tension else -force) / rupture + v["moment_x"] / available
    if max(out["interaction"], out.get("hole_interaction", 0.0)) > 1.0:
        ctx.warn("strength_exceeded", "The interaction is above 1.0. The member is not strong enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stainless steel member with bending and axial force (AISC 370-25)",
        version="1.0.0",
        summary="Interaction of bending about one or two axes with compression or tension for a stainless steel member, the higher C_b under tension, and the check of the flange at bolt holes, ANSI/AISC 370-25 sections H1, H2 and H4.",
        keywords=(
            "AISC 370",
            "stainless steel member",
            "不锈钢结构 美标",
            "stainless beam-column",
            "stainless combined bending and compression",
            "stainless interaction equation",
            "AISC 370 H1",
            "stainless bending and tension",
            "stainless flange bolt holes rupture",
            "不锈钢压弯构件",
            "不锈钢拉弯构件",
            "不锈钢 双向受弯",
        ),
        inputs=(
            Param(
                "section",
                "symmetric: doubly or singly symmetric, bent about a geometric axis (section H1). unsymmetric: any other shape, with moments about the principal axes (section H2).",
                kind="choice",
                choices=("symmetric", "unsymmetric"),
                default="symmetric",
                default_reason="Most members.",
            ),
            Param("axial_type", "Direction of the axial force.", kind="choice", choices=("compression", "tension")),
            Param(
                "design_method",
                "LRFD or ASD. All forces and strengths must be of this method.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Common in new designs.",
            ),
            Param("axial_force", "Required axial strength, without a sign.", unit="kN", symbol="P_r", hard_min=0.0),
            Param(
                "axial_strength",
                "Available axial strength: φ·P_n or P_n/Ω of the column or tension member.",
                unit="kN",
                symbol="P_c",
                **_POS,
            ),
            Param(
                "moment_x",
                "Required moment about the major axis, with second-order effects.",
                unit="kN*m",
                symbol="M_rx",
                hard_min=0.0,
            ),
            Param(
                "strength_x", "Available flexural strength about the major axis.", unit="kN*m", symbol="M_cx", **_POS
            ),
            Param(
                "moment_y",
                "Required moment about the minor axis, with second-order effects.",
                unit="kN*m",
                symbol="M_ry",
                hard_min=0.0,
                default=0.0,
                default_reason="Bending about one axis.",
            ),
            Param(
                "strength_y",
                "Available flexural strength about the minor axis.",
                unit="kN*m",
                symbol="M_cy",
                required=False,
                **_POS,
            ),
            Param(
                "tension_strength_x",
                "Unsymmetric shapes in tension: available strength for yielding of the tension edge, major axis.",
                unit="kN*m",
                symbol="M_ctx",
                required=False,
                **_POS,
            ),
            Param(
                "tension_strength_y",
                "The same for the minor axis.",
                unit="kN*m",
                symbol="M_cty",
                required=False,
                **_POS,
            ),
            Param(
                "alloy_family",
                "Family of the stainless steel, for the increase of C_b.",
                kind="choice",
                choices=("austenitic", "duplex"),
                required=False,
            ),
            Param(
                "weak_inertia",
                "Moment of inertia about the minor axis. Only for the increase of C_b under tension.",
                unit="cm^4",
                symbol="I_y",
                required=False,
                **_POS,
            ),
            Param(
                "unbraced_length",
                "Unbraced length for the increase of C_b under tension.",
                unit="mm",
                symbol="L_b",
                required=False,
                **_POS,
            ),
            Param(
                "flange_gross_area",
                "Check at bolt holes: gross area of the tension flange.",
                unit="cm^2",
                symbol="A_fg",
                required=False,
                **_POS,
            ),
            Param(
                "flange_net_area",
                "Check at bolt holes: net area of the tension flange.",
                unit="cm^2",
                symbol="A_fn",
                required=False,
                **_POS,
            ),
            Param(
                "yield_strength",
                "Check at bolt holes: minimum yield stress.",
                unit="MPa",
                symbol="F_y",
                required=False,
                **_POS,
            ),
            Param(
                "tensile_strength",
                "Check at bolt holes: minimum tensile strength.",
                unit="MPa",
                symbol="F_u",
                required=False,
                **_POS,
            ),
            Param(
                "section_modulus",
                "Check at bolt holes: least elastic section modulus about the major axis.",
                unit="cm^3",
                symbol="S_x",
                required=False,
                **_POS,
            ),
            Param(
                "plastic_modulus",
                "Check at bolt holes: plastic section modulus about the major axis.",
                unit="cm^3",
                symbol="Z_x",
                required=False,
                **_POS,
            ),
            Param(
                "rupture_strength",
                "Check at bolt holes: available strength for rupture of the net section, from mechanical/G-7732.",
                unit="kN",
                symbol="P_cr",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("interaction", "Result of the interaction equation. At most 1.0.", "1", "U"),
            Output("axial_ratio", "Axial force over strength.", "1", "u_a"),
            Output("bending_ratio", "Sum of the moments over their strengths.", "1", "u_b"),
            Output("tension_edge_use", "Unsymmetric shapes in tension: use at the tension edge.", "1", "U_t"),
            Output(
                "euler_force",
                "Elastic buckling force about the minor axis, for the increase of C_b.",
                "kN",
                "P_ey",
                intermediate=True,
            ),
            Output(
                "moment_factor_increase",
                "Factor on C_b under tension. Use the higher C_b to find the strength about the major axis again.",
                "1",
                "k_b",
            ),
            Output("hole_moment_strength", "Available flexural strength at the bolt holes.", "kN*m", "M_ch"),
            Output("hole_interaction", "Interaction at the bolt holes of the tension flange. At most 1.0.", "1", "U_h"),
        ),
        formulas=(
            "u_a = P_r/P_c, u_b = M_rx/M_cx + M_ry/M_cy",
            "symmetric, u_a ≥ 0.2: U = u_a + 8/9·u_b",
            "symmetric, u_a < 0.2: U = u_a/2 + u_b",
            "unsymmetric in compression: U = u_a + u_b",
            "unsymmetric in tension: U = max(U_t, u_b − u_a)",
            "U_t = M_rx/M_ctx + M_ry/M_cty + u_a",
            "tension: k_b = √(1 + α·P_r/P_ey), P_ey = π²·E·I_y/L_b², α = 1.0 (LRFD), 1.6 (ASD)",
            "bolt holes, F_u·A_fn < F_y·A_fg: M_n = F_u·A_fn/A_fg·S_x; otherwise M_n = F_y·Z_x",
            "M_ch = 0.90·M_n (LRFD), M_n/1.67 (ASD)",
            "U_h = ±P_r/P_cr + M_rx/M_ch, + in tension, − in compression",
        ),
        assumptions=(
            "Forces and strengths belong to the same method, LRFD or ASD.",
            "The increase k_b is only reported. It is not used in the interaction.",
        ),
        limitations=(
            "C_b with the increase is still limited to 1.67 in the beam strength.",
            "Tubes with much torsion need mechanical/G-7738 instead.",
            "An alternative with strain hardening for braced members, Appendix 2, is not used.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections F11.1, H1, H2 and H4, equations F11-1, H1-1a, H1-1b, H1-2, H2-1 to H2-3 and H4-1",
                note="Interaction equations and the flange with bolt holes. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7405",
            "mechanical/G-7721",
            "mechanical/G-7732",
            "mechanical/G-7738",
        ),
        formula=_formula,
    )
)
