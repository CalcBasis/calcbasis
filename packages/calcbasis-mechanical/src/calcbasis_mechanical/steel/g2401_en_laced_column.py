"""mechanical/G-2401 — uniform laced built-up compression member, EN 1993-1-1 clauses 6.4.1 and 6.4.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2401"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_BUILT_UP = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1, 6.4 (Uniform built-up compression "
    "members)",
    publisher="CEN",
    license_status="method_cited",
    section="6.4.1(1), (2), (6), (7), equations 6.69 and 6.70; 6.4.2.1, equations 6.71 and 6.72, Figure 6.9",
    note="Hinged member with bow imperfection e0 = L/500 and at least three equal modules. N_ch,Ed = 0.5·N_Ed + "
    "M_Ed·h0·A_ch/(2·I_eff), M_Ed = (N_Ed·e0 + M_Ed^I)/(1 − N_Ed/N_cr − N_Ed/S_v), N_cr = π²·E·I_eff/L²; end-panel "
    "shear V_Ed = π·M_Ed/L. Laced members: I_eff = 0.5·h0²·A_ch; S_v from Figure 6.9: n·E·A_d·a·h0²/(2d³) for "
    "alternating diagonals, n·E·A_d·a·h0²/d³ for diagonals with horizontals, n·E·A_d·a·h0²/(d³·[1 + "
    "A_d·h0³/(A_v·d³)]) for parallel diagonals with posts; chord check N_ch,Ed/N_b,Rd ≤ 1.0. Method cited; text not "
    "reproduced. Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-19; "
    "clause numbers differ in the 2022 edition.",
)

SYSTEMS = ("alternating", "alternating_with_horizontals", "parallel_with_posts")


def critical_force(e: float, i_eff: float, length_mm: float) -> float:
    """N_cr = π²·E·I_eff/L² in N."""
    return math.pi**2 * e * i_eff / length_mm**2


def chord_forces(n_ed, m1, length_mm, h0, a_ch, i_eff, sv, e):
    """(N_cr, e0, M_Ed, N_ch,Ed, V_Ed) in N and N·mm by 6.69 and 6.70; inputs in N, N·mm, mm, MPa."""
    ncr = critical_force(e, i_eff, length_mm)
    e0 = length_mm / 500.0
    denom = 1.0 - n_ed / ncr - n_ed / sv
    if denom <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"N_Ed/N_cr + N_Ed/S_v = {1 - denom:.3f} ≥ 1: the built-up member is unstable under N_Ed. "
            "No result is returned.",
            hint="Increase the chord spacing, the lacing or batten stiffness, or reduce the length.",
        )
    m_ed = (n_ed * e0 + m1) / denom
    n_ch = 0.5 * n_ed + m_ed * h0 * a_ch / (2.0 * i_eff)
    return ncr, e0, m_ed, n_ch, math.pi * m_ed / length_mm


def check_modules(calc_id: str, length_mm: float, a: float) -> None:
    if length_mm / a < 3.0 - 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: L/a = {length_mm / a:.2f} gives fewer than three modules; 6.4.1(2) needs at least three. "
            "No result is returned.",
            hint="Use a shorter module length a, or design the member by a frame analysis.",
        )


def shear_stiffness(system, n, e, a_d, a_v, a, h0):
    """(S_v in N, diagonal length d in mm) from Figure 6.9."""
    run = a / 2.0 if system == "alternating" else a
    d = math.hypot(h0, run)
    base = n * e * a_d * a * h0**2 / d**3
    if system == "alternating":
        return base / 2.0, d
    if system == "alternating_with_horizontals":
        return base, d
    return base / (1.0 + a_d * h0**3 / (a_v * d**3)), d


def _formula(v, ctx):
    system = v["lacing_system"]
    if system not in SYSTEMS:
        raise CalcError("invalid_value", "lacing_system is not recognised.", hint="Use " + ", ".join(SYSTEMS) + ".")
    if system == "parallel_with_posts" and v["post_area"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: post_area (A_v) is needed for parallel diagonals with posts. No result is returned.",
            hint="Give the area of one post (horizontal).",
        )
    e, h0, a, a_ch = v["elastic_modulus"], v["chord_distance"], v["module_length"], v["chord_area"]
    length = v["length"] * 1000.0
    check_modules(CALC_ID, length, a)
    sv, d = shear_stiffness(system, v["lacing_planes"], e, v["diagonal_area"], v["post_area"], a, h0)
    i_eff = 0.5 * h0**2 * a_ch
    ncr, e0, m_ed, n_ch, v_ed = chord_forces(
        v["axial_force"] * 1000.0, v["first_order_moment"] * 1.0e6, length, h0, a_ch, i_eff, sv, e
    )
    out = {
        "shear_stiffness": sv / 1000.0,
        "effective_inertia": i_eff,
        "critical_force": ncr / 1000.0,
        "bow_imperfection": e0,
        "mid_moment": m_ed / 1.0e6,
        "chord_force": n_ch / 1000.0,
        "panel_shear": v_ed / 1000.0,
        "diagonal_length": d,
        "diagonal_force": v_ed * d / (v["lacing_planes"] * h0) / 1000.0,
    }
    if v["chord_buckling_resistance"] is not None:
        out["chord_utilization"] = out["chord_force"] / v["chord_buckling_resistance"]
        if out["chord_utilization"] > 1.0 + 1e-9:
            ctx.warn(
                "chord_buckling_exceeded",
                f"N_ch,Ed = {out['chord_force']:.1f} kN exceeds N_b,Rd = {v['chord_buckling_resistance']:.1f} kN "
                "(6.71).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Laced built-up column: chord and lacing forces (EN 1993-1-1 6.4.1, 6.4.2)",
        version="1.0.0",
        summary=(
            "Two-chord laced compression member by EN 1993-1-1 6.4: shear stiffness of the lacing (Figure 6.9), "
            "effective second moment of area, critical force, mid-length moment with the L/500 bow and second-"
            "order amplification, design chord force (6.69), end-panel shear (6.70) and the force in one diagonal."
        ),
        keywords=(
            "EN 1993-1-1 6.4",
            "laced column",
            "built-up compression member",
            "lacing shear stiffness",
            "chord force",
            "Sv",
            "Ieff",
            "lattice column",
            "欧标",
            "格构柱",
            "缀条柱",
            "缀条剪切刚度",
            "分肢轴力",
            "组合压杆",
        ),
        inputs=(
            Param("axial_force", "Design compression N_Ed on the built-up member.", unit="kN", symbol="N_Ed", **_POS),
            Param(
                "first_order_moment",
                "First-order design moment at mid-length, M_Ed^I (0 for pure compression).",
                unit="kN*m",
                symbol="M_Ed^I",
                default=0.0,
                default_reason="concentric compression",
                hard_min=0.0,
            ),
            Param("length", "Member length between the hinged ends.", unit="m", symbol="L", **_POS),
            Param("chord_distance", "Distance between chord centroids.", unit="mm", symbol="h_0", **_POS),
            Param("chord_area", "Area of one chord.", unit="mm**2", symbol="A_ch", **_POS),
            Param(
                "lacing_system",
                "Figure 6.9 system: alternating diagonals, alternating diagonals with horizontals, or parallel "
                "diagonals with posts.",
                kind="choice",
                choices=SYSTEMS,
            ),
            Param("module_length", "Module length a as drawn in Figure 6.9.", unit="mm", symbol="a", **_POS),
            Param("diagonal_area", "Area of one diagonal.", unit="mm**2", symbol="A_d", **_POS),
            Param(
                "post_area",
                "Area of one post (parallel_with_posts only).",
                unit="mm**2",
                symbol="A_v",
                required=False,
                **_POS,
            ),
            Param(
                "lacing_planes",
                "Number of planes of lacing.",
                unit="1",
                symbol="n",
                default=2,
                default_reason="two parallel laced planes, the usual two-chord column",
                whole=True,
                hard_min=1,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="design value for steel in EN 1993-1-1 clause 3.2.6",
                **_POS,
            ),
            Param(
                "chord_buckling_resistance",
                "Buckling resistance N_b,Rd of one chord over L_ch (Figure 6.8). Optional.",
                unit="kN",
                symbol="N_b,Rd",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("chord_force", "Design chord force at mid-length (6.69).", "kN", "N_ch,Ed"),
            Output("chord_utilization", "N_ch,Ed/N_b,Rd (6.71), when N_b,Rd is given.", "1"),
            Output("panel_shear", "Shear in the end panel, π·M_Ed/L (6.70).", "kN", "V_Ed"),
            Output("diagonal_force", "Axial force in one diagonal of the end panel, V_Ed·d/(n·h0).", "kN", "N_d"),
            Output("shear_stiffness", "Shear stiffness of the lacing (Figure 6.9).", "kN", "S_v"),
            Output("effective_inertia", "0.5·h0²·A_ch (6.72).", "mm**4", "I_eff"),
            Output("critical_force", "π²·E·I_eff/L².", "kN", "N_cr"),
            Output("mid_moment", "Mid-length moment with second-order effects.", "kN*m", "M_Ed"),
            Output("bow_imperfection", "e0 = L/500.", "mm", "e_0", intermediate=True),
            Output("diagonal_length", "Length of a diagonal between chord centroids.", "mm", "d", intermediate=True),
        ),
        formulas=(
            "I_eff = 0.5·h0²·A_ch,   N_cr = π²·E·I_eff/L²,   e0 = L/500",
            "S_v = n·E·A_d·a·h0²/(2d³), n·E·A_d·a·h0²/d³, or n·E·A_d·a·h0²/(d³·(1 + A_d·h0³/(A_v·d³)))",
            "M_Ed = (N_Ed·e0 + M_Ed^I)/(1 − N_Ed/N_cr − N_Ed/S_v)",
            "N_ch,Ed = 0.5·N_Ed + M_Ed·h0·A_ch/(2·I_eff),   V_Ed = π·M_Ed/L",
            "N_d = V_Ed·d/(n·h0);   N_ch,Ed/N_b,Rd ≤ 1.0",
        ),
        assumptions=(
            "Two identical chords, hinged ends, laterally supported, with equal modules (6.4.1).",
            "d is taken between chord centroids from h0 and the module geometry of Figure 6.9; the diagonal force "
            "is statics of the end panel with V_Ed shared equally by the n planes.",
        ),
        limitations=(
            "The chord buckling resistance N_b,Rd (with L_ch from Figure 6.8) and the diagonal buckling check are "
            "left to the user.",
            "Follows EN 1993-1-1:2005; clause numbers and some rules differ in the 2022 edition.",
        ),
        sources=(EN_BUILT_UP,),
        related=("mechanical/G-2402", "mechanical/G-2403", "mechanical/G-2202", "mechanical/G-2405"),
        formula=_formula,
    )
)
