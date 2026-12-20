"""mechanical/G-6501 — classification of joints and column bases by stiffness, EN 1993-1-8 5.2.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6501"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-8:2005, Eurocode 3: Design of steel structures, part 1-8: Design of joints",
    publisher="CEN",
    license_status="method_cited",
    section="5.2.2.1 to 5.2.2.5, figure 5.4, expressions (5.2a) to (5.2d)",
    note="Beam-to-column joints: rigid if S_j,ini ≥ k_b·E·I_b/L_b, with k_b = 8 where the bracing system reduces "
    "the horizontal displacement by at least 80 % and k_b = 25 for other frames provided K_b/K_c ≥ 0.1 in every "
    "storey (otherwise semi-rigid); nominally pinned if S_j,ini ≤ 0.5·E·I_b/L_b; semi-rigid in between. Column "
    "bases in such braced frames, where the effects of deformation may be neglected: rigid if λ̄0 ≤ 0.5, or "
    "S_j,ini ≥ 7(2λ̄0 − 1)E·I_c/L_c for 0.5 < λ̄0 < 3.93, or S_j,ini ≥ 48E·I_c/L_c for λ̄0 ≥ 3.93; otherwise rigid "
    "if S_j,ini ≥ 30E·I_c/L_c. Method cited; text not reproduced. Checked against the text of EN 1993-1-8:2005 "
    "(BS EN copy with the corrigenda) on 2026-12-20; clause numbers differ in the 2024 edition.",
)

EN_1993_1 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="3.2.6(1)",
    note="Modulus of elasticity E = 210000 N/mm². Checked against the text of EN 1993-1-1:2005.",
)


def _formula(v, ctx):
    s = v["initial_stiffness"] * 1.0e6  # N*mm per radian
    e = v["elastic_modulus"]
    braced = v["frame"] == "braced"
    if v["joint_type"] == "beam_to_column":
        ib, lb = v.get("beam_inertia"), v.get("beam_span")
        if ib is None or lb is None:
            raise CalcError(
                "missing_input",
                "A beam-to-column joint needs the beam's second moment of area and span.",
                hint="Enter beam_inertia (I_b) and beam_span (L_b, centre to centre of columns).",
            )
        ref = e * ib / (lb * 1000.0)  # N*mm per radian
        kb = 8.0 if braced else 25.0
        rigid = kb * ref
        pinned = 0.5 * ref
        ratio = v.get("beam_column_ratio")
        if not braced:
            if ratio is None:
                raise CalcError(
                    "missing_input",
                    "For a frame without such bracing, k_b = 25 applies only if K_b/K_c ≥ 0.1 in every storey.",
                    hint="Enter beam_column_ratio, the mean I_b/L_b of the beams over the mean I_c/L_c of the columns.",
                )
        can_be_rigid = braced or ratio >= 0.1
        if s >= rigid and can_be_rigid:
            cls = 1
        elif s <= pinned:
            cls = 3
        else:
            cls = 2
        if not can_be_rigid and s >= rigid:
            ctx.warn(
                "low_beam_column_ratio",
                "K_b/K_c < 0.1 in an unbraced frame: the joint is semi-rigid however stiff it is (figure 5.4 note).",
            )
        if cls == 3:
            ctx.warn(
                "check_rotation",
                "A nominally pinned joint must also accept the rotations under the design loads (5.2.2.2(2)).",
            )
        return {
            "stiffness_class": cls,
            "rigid_limit": rigid / 1.0e6,
            "pinned_limit": pinned / 1.0e6,
            "stiffness_factor": s / ref,
        }
    ic, lc = v.get("column_inertia"), v.get("column_height")
    if ic is None or lc is None:
        raise CalcError(
            "missing_input",
            "A column base needs the column's second moment of area and storey height.",
            hint="Enter column_inertia (I_c) and column_height (L_c).",
        )
    ref = e * ic / (lc * 1000.0)
    if braced:
        lam = v.get("column_slenderness")
        if lam is None:
            raise CalcError(
                "missing_input",
                "For a braced frame the limit depends on the column slenderness λ̄0 with both ends pinned.",
                hint="Enter column_slenderness (λ̄0, the non-dimensional slenderness of the column as pin-ended).",
            )
        if lam <= 0.5:
            factor = 0.0
        elif lam < 3.93:
            factor = 7.0 * (2.0 * lam - 1.0)
        else:
            factor = 48.0
    else:
        factor = 30.0
    rigid = factor * ref
    cls = 1 if s >= rigid else 2
    return {
        "stiffness_class": cls,
        "rigid_limit": rigid / 1.0e6,
        "pinned_limit": 0.0,
        "stiffness_factor": s / ref,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Classification of joints and column bases by stiffness: rigid, semi-rigid, nominally pinned (EN 1993-1-8 5.2.2)",
        version="1.0.0",
        summary=(
            "Classifies a beam-to-column joint or a column base by its initial rotational stiffness S_j,ini to "
            "EN 1993-1-8 5.2.2 and figure 5.4. A joint is rigid above k_b·E·I_b/L_b (k_b = 8 in braced frames, 25 "
            "in other frames with K_b/K_c ≥ 0.1), nominally pinned below 0.5·E·I_b/L_b and semi-rigid in between. A "
            "column base is rigid above the limits of expressions (5.2a) to (5.2d), which depend on the bracing and "
            "on the column slenderness."
        ),
        keywords=(
            "EN 1993-1-8 5.2.2",
            "joint classification by stiffness",
            "rigid joint",
            "semi-rigid joint",
            "nominally pinned",
            "Sj,ini",
            "column base stiffness",
            "欧标",
            "节点刚度分类",
            "刚接",
            "半刚接",
            "铰接界限",
            "柱脚刚度",
        ),
        inputs=(
            Param(
                "joint_type",
                "beam_to_column (figure 5.4) or column_base (5.2.2.5(2)).",
                kind="choice",
                choices=("beam_to_column", "column_base"),
            ),
            Param(
                "frame",
                "braced: the bracing system reduces the horizontal displacement by at least 80 % (and, for a column "
                "base, the effects of deformation may be neglected); unbraced: any other frame.",
                kind="choice",
                choices=("braced", "unbraced"),
            ),
            Param(
                "initial_stiffness",
                "Initial rotational stiffness S_j,ini of the joint, moment per radian (6.3.1 or 6.3.4).",
                unit="kN*m",
                symbol="S_j,ini",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the steel.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="EN 1993-1-1 3.2.6(1).",
                **_POS,
            ),
            Param(
                "beam_inertia",
                "Second moment of area I_b of the beam (beam-to-column joints).",
                unit="mm**4",
                symbol="I_b",
                required=False,
                **_POS,
            ),
            Param(
                "beam_span",
                "Span L_b of the beam, centre to centre of columns (beam-to-column joints).",
                unit="m",
                symbol="L_b",
                required=False,
                **_POS,
            ),
            Param(
                "beam_column_ratio",
                "K_b/K_c: mean I_b/L_b of the beams at the top of the storey over mean I_c/L_c of its columns "
                "(unbraced frames, beam-to-column joints).",
                unit="1",
                symbol="K_b/K_c",
                required=False,
                **_POS,
            ),
            Param(
                "column_inertia",
                "Second moment of area I_c of the column (column bases).",
                unit="mm**4",
                symbol="I_c",
                required=False,
                **_POS,
            ),
            Param(
                "column_height",
                "Storey height L_c of the column (column bases).",
                unit="m",
                symbol="L_c",
                required=False,
                **_POS,
            ),
            Param(
                "column_slenderness",
                "Non-dimensional slenderness λ̄0 of the column with both ends pinned (column bases in braced frames).",
                unit="1",
                symbol="λ̄0",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("stiffness_class", "1 = rigid, 2 = semi-rigid, 3 = nominally pinned.", "1"),
            Output("rigid_limit", "Least S_j,ini for a rigid joint or column base.", "kN*m", "S_rigid"),
            Output(
                "pinned_limit",
                "Largest S_j,ini for a nominally pinned joint, 0.5·E·I_b/L_b (0 for column bases, which have no "
                "such boundary in 5.2.2.5).",
                "kN*m",
                "S_pin",
            ),
            Output(
                "stiffness_factor",
                "S_j,ini over E·I_b/L_b (joints) or E·I_c/L_c (column bases).",
                "1",
                "k",
            ),
        ),
        formulas=(
            "joint rigid: S_j,ini ≥ k_b·E·I_b/L_b",
            "k_b = 8 (braced), 25 (unbraced, K_b/K_c ≥ 0.1)",
            "joint nominally pinned: S_j,ini ≤ 0.5·E·I_b/L_b",
            "braced base: λ̄0 ≤ 0.5 rigid",
            "0.5 < λ̄0 < 3.93: S_j,ini ≥ 7(2λ̄0 − 1)·E·I_c/L_c",
            "λ̄0 ≥ 3.93: S_j,ini ≥ 48·E·I_c/L_c",
            "unbraced base: S_j,ini ≥ 30·E·I_c/L_c",
        ),
        assumptions=(
            "S_j,ini is found separately, for example by 6.3.1 for joints of H or I sections or 6.3.4 (G-6308) for "
            "column bases; rules for hollow section joints are not given in EN 1993-1-8.",
            "Joints in zones 1 or 3 may optionally also be treated as semi-rigid (figure 5.4).",
        ),
        limitations=(
            "Classification by strength (5.2.3) is a separate check (G-6502).",
            "The National Annex may give more information on classification (5.2.1(2) NOTE).",
            "A joint may also be classified from tests or experience (5.2.2.1(2)); that route is not covered.",
        ),
        sources=(EN_1993, EN_1993_1),
        related=("mechanical/G-6502", "mechanical/G-6505", "mechanical/G-6506", "mechanical/G-6308"),
        formula=_formula,
    )
)
