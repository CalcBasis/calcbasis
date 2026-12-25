"""mechanical/G-2505 — alignment chart K with the AISC Commentary adjustments to G (appendix 7.2)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2502_alignment_chart_k_factor import k_factor

CALC_ID = "mechanical/G-2505"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
E_AISC = 199947.96

AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, Commentary",
    publisher="AISC",
    license_status="method_cited",
    section="Commentary appendix 7.2 (C-A-7-1) to (C-A-7-4) and the adjustments that follow; section C2.3 (C2-2)",
    note="G = Σ(EI/L)col/Σ(EI/L)g. Footing not rigidly connected: G = 10; rigidly attached footing: G = 1.0. "
    "Girder far end, sidesway inhibited: fixed ×2, pinned ×1.5; sidesway uninhibited: fixed ×2/3, "
    "pinned ×1/2, otherwise L_g′ = L_g(2 − M_F/M_N). Girder axial load: ×(1 − Q/Q_cr). Column "
    "inelasticity: τ_b·EI with τ_b = 1 for αP_r/P_ns ≤ 0.5, 4(αP_r/P_ns)[1 − αP_r/P_ns] above (C2-2). "
    "Shear-only connections are left out of Σ(EI/L)g. K from the chart equations (C-A-7-1) and "
    "(C-A-7-2). Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 (August "
    "1, 2022, as revised in January 2025) on 2026-12-25.",
)


def tau_b(ratio):
    """Stiffness reduction τ_b of (C2-2) for αP_r/P_ns."""
    return 1.0 if ratio <= 0.5 else 4.0 * ratio * (1.0 - ratio)


def _joint_sums(rows, frame, joint, ctx):
    cols, girders = 0.0, 0.0
    for k, row in enumerate(rows, start=1):
        if round(row["joint"]) != joint:
            continue
        ei_l = row["elastic_modulus"] * row["inertia"] / (row["length"] * 1000.0)
        kind = round(row["kind"])
        if kind == 1:
            if row["axial_ratio"] >= 1.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: row {k}: αP_r/P_ns = {row['axial_ratio']:g} ≥ 1. No result is returned.",
                    hint="The column cannot carry more than its cross-section strength.",
                )
            cols += tau_b(row["axial_ratio"]) * ei_l
        elif kind == 2:
            far = round(row["far_end"])
            if far == 1:
                ei_l *= 2.0 if frame == "sway_inhibited" else 2.0 / 3.0
            elif far == 2:
                ei_l *= 1.5 if frame == "sway_inhibited" else 0.5
            elif frame == "sway_uninhibited":
                factor = 2.0 - row["moment_ratio"]
                if factor <= 0.0:
                    raise CalcError(
                        "out_of_scope",
                        f"{CALC_ID}: row {k}: M_F/M_N = {row['moment_ratio']:g} ≥ 2 makes L_g′ zero or negative. "
                        "No result is returned.",
                        hint="The Commentary sends this case to the alignment chart equation with a negative G.",
                    )
                ei_l /= factor
            if row["axial_ratio"] >= 1.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: row {k}: Q/Q_cr = {row['axial_ratio']:g} ≥ 1 leaves the girder no stiffness. "
                    "No result is returned.",
                    hint="Q_cr is the in-plane buckling load of the girder with K = 1.",
                )
            girders += ei_l * (1.0 - row["axial_ratio"])
        else:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: row {k}: kind must be 1 (column) or 2 (girder).",
                hint="kind = 1 for a column, 2 for a girder.",
            )
    return cols, girders


def _g(rows, frame, joint, support, ctx, name):
    if support == "pinned_footing":
        return 10.0
    if support == "fixed_footing":
        return 1.0
    cols, girders = _joint_sums(rows, frame, joint, ctx)
    if cols <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: no column is entered at joint {name}. No result is returned.",
            hint="Enter the column under consideration at both joints (joint 1 = A, top; joint 2 = B, bottom).",
        )
    if girders <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no girder restrains joint {name}, so G is infinite. No result is returned.",
            hint="Use the pinned_footing support (G = 10) or enter the restraining girders.",
        )
    return cols / girders


def _formula(v, ctx):
    frame, rows = v["frame"], v["members"]
    ga = _g(rows, frame, 1, v["top_support"], ctx, "A")
    gb = _g(rows, frame, 2, v["bottom_support"], ctx, "B")
    k = k_factor(frame, ga, gb)
    out = {"k_factor": k, "g_top": ga, "g_bottom": gb}
    if v["column_length"] is not None:
        out["effective_length"] = k * v["column_length"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Alignment chart K with Commentary adjustments: τ_b, girder far ends, L_g′, girder axial load (AISC 360 appendix 7)",
        version="1.1.0",
        summary=(
            "Effective length factor K from the alignment chart equations with the AISC 360-22 Commentary "
            "adjustments to G: column inelasticity through τ_b, girders with fixed or pinned far ends, the "
            "modified girder length L_g′ = L_g(2 − M_F/M_N) in sway frames, girder axial load and footing "
            "values G = 10 or 1."
        ),
        keywords=(
            "AISC 360 appendix 7 commentary",
            "alignment chart adjustment",
            "tau b inelastic stiffness reduction",
            "modified girder length Lg'",
            "girder far end pinned fixed",
            "G factor",
            "美标",
            "诺模图修正",
            "非弹性刚度折减",
            "梁远端约束",
        ),
        inputs=(
            Param(
                "frame",
                "sway_inhibited or sway_uninhibited.",
                kind="choice",
                choices=("sway_inhibited", "sway_uninhibited"),
            ),
            Param(
                "members",
                "Columns and girders rigidly connected at the two joints, one per row.",
                kind="table",
                min_rows=2,
                fields=(
                    Param("joint", "1 = joint A (top), 2 = joint B (bottom).", whole=True, hard_min=1.0, hard_max=2.0),
                    Param("kind", "1 = column, 2 = girder.", whole=True, hard_min=1.0, hard_max=2.0),
                    Param("inertia", "Second moment of area in the plane of buckling.", unit="mm**4", **_POS),
                    Param("length", "Unsupported length of the member.", unit="m", **_POS),
                    Param(
                        "elastic_modulus",
                        "E of the member.",
                        unit="MPa",
                        default=E_AISC,
                        default_reason="29,000 ksi, the value AISC 360 states for steel",
                        **_POS,
                    ),
                    Param(
                        "axial_ratio",
                        "Columns: αP_r/P_ns for τ_b. Girders: Q/Q_cr.",
                        default=0.0,
                        default_reason="no axial force unless entered",
                        hard_min=0.0,
                    ),
                    Param(
                        "far_end",
                        "Girders: 0 = rigidly framed as the chart assumes, 1 = far end fixed, 2 = far end pinned.",
                        whole=True,
                        default=0.0,
                        default_reason="far end framed as the chart assumes",
                        hard_min=0.0,
                        hard_max=2.0,
                    ),
                    Param(
                        "moment_ratio",
                        "Girders in sway frames with far_end 0: M_F/M_N, positive for reverse curvature.",
                        default=1.0,
                        default_reason="equal end moments in reverse curvature, as the chart assumes",
                    ),
                ),
            ),
            Param(
                "top_support",
                "framed (use the table), pinned_footing (G = 10) or fixed_footing (G = 1).",
                kind="choice",
                choices=("framed", "pinned_footing", "fixed_footing"),
                default="framed",
                default_reason="joint A is framed by the members in the table",
            ),
            Param(
                "bottom_support",
                "framed (use the table), pinned_footing (G = 10) or fixed_footing (G = 1).",
                kind="choice",
                choices=("framed", "pinned_footing", "fixed_footing"),
                default="framed",
                default_reason="joint B is framed by the members in the table",
            ),
            Param(
                "column_length", "Length L of the column, for L_c = KL.", unit="m", symbol="L", required=False, **_POS
            ),
        ),
        outputs=(
            Output("k_factor", "Effective length factor K.", "1", "K"),
            Output("effective_length", "L_c = KL.", "m", "L_c"),
            Output("g_top", "G_A with the adjustments.", "1", "G_A"),
            Output("g_bottom", "G_B with the adjustments.", "1", "G_B"),
        ),
        formulas=(
            "G = Σ(τ_b·EI/L)col / Σ(EI/L)g′",
            "τ_b = 1 (αP_r/P_ns ≤ 0.5),   τ_b = 4(αP_r/P_ns)(1 − αP_r/P_ns)",
            "braced: far end fixed ×2, pinned ×1.5",
            "sway: far end fixed ×2/3, pinned ×1/2, otherwise L_g′ = L_g(2 − M_F/M_N)",
            "girder axial load: (EI/L)g × (1 − Q/Q_cr)",
            "footing: G = 10 (not rigidly connected),   G = 1.0 (rigid)",
        ),
        assumptions=(
            "Only girders with fully restrained connections enter the table; shear-only connections give no restraint.",
            "K is solved from the chart equations (C-A-7-1) and (C-A-7-2), as in G-2502.",
        ),
        limitations=(
            "Partially restrained connections need their own adjustment of (EI/L)g (ASCE 1997), not made here.",
            "M_F/M_N ≥ 2 (negative L_g′) is not handled.",
            "For leaning columns in the story use the story methods of G-2506.",
        ),
        sources=(AISC,),
        related=("mechanical/G-2502", "mechanical/G-2506", "mechanical/G-2501"),
        formula=_formula,
    )
)
