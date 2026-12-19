"""mechanical/G-2402 — uniform battened built-up compression member, EN 1993-1-1 clauses 6.4.1 and 6.4.3."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g2401_en_laced_column import check_modules, chord_forces

CALC_ID = "mechanical/G-2402"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_BATTENED = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1, 6.4 (Uniform built-up compression "
    "members)",
    publisher="CEN",
    license_status="method_cited",
    section="6.4.1(6), (7), equations 6.69 and 6.70; 6.4.3.1, equations 6.73 and 6.74, Table 6.8, Figure 6.11",
    note="Battened members: S_v = 24·E·I_ch/(a²·[1 + 2·I_ch·h0/(n·I_b·a)]) ≤ 2π²·E·I_ch/a²; I_eff = 0.5·h0²·A_ch + "
    "2·μ·I_ch, μ = 0 for λ ≥ 150, 2 − λ/75 for 75 < λ < 150, 1.0 for λ ≤ 75, with λ = L/i0, i0 = √(I1/(2A_ch)), "
    "I1 = 0.5·h0²·A_ch + 2·I_ch; n = number of planes of battens (AC2). Chord force and end-panel shear as 6.69, "
    "6.70; Figure 6.11 end panel: chord moment V_Ed·a/4, batten shear V_Ed·a/h0, batten end moment V_Ed·a/2. "
    "Method cited; text not reproduced. Checked against the text of EN 1993-1-1:2005 (BS EN copy with the "
    "corrigenda) on 2026-12-19; clause numbers differ in the 2022 edition.",
)


def efficiency(slenderness: float) -> float:
    """μ from Table 6.8."""
    if slenderness >= 150.0:
        return 0.0
    if slenderness > 75.0:
        return 2.0 - slenderness / 75.0
    return 1.0


def _formula(v, ctx):
    e, h0, a = v["elastic_modulus"], v["chord_distance"], v["module_length"]
    a_ch, i_ch, i_b, n = v["chord_area"], v["chord_inertia"], v["batten_inertia"], v["batten_planes"]
    length = v["length"] * 1000.0
    check_modules(CALC_ID, length, a)
    sv_frame = 24.0 * e * i_ch / (a**2 * (1.0 + 2.0 * i_ch * h0 / (n * i_b * a)))
    sv_cap = 2.0 * math.pi**2 * e * i_ch / a**2
    sv = min(sv_frame, sv_cap)
    i1 = 0.5 * h0**2 * a_ch + 2.0 * i_ch
    i0 = math.sqrt(i1 / (2.0 * a_ch))
    lam = length / i0
    mu = efficiency(lam)
    i_eff = 0.5 * h0**2 * a_ch + 2.0 * mu * i_ch
    ncr, e0, m_ed, n_ch, v_ed = chord_forces(
        v["axial_force"] * 1000.0, v["first_order_moment"] * 1.0e6, length, h0, a_ch, i_eff, sv, e
    )
    if sv_frame > sv_cap:
        ctx.warn("stiffness_capped", "S_v is limited to 2π²·E·I_ch/a² (6.73).")
    return {
        "shear_stiffness": sv / 1000.0,
        "slenderness": lam,
        "efficiency_factor": mu,
        "effective_inertia": i_eff,
        "critical_force": ncr / 1000.0,
        "bow_imperfection": e0,
        "mid_moment": m_ed / 1.0e6,
        "chord_force": n_ch / 1000.0,
        "panel_shear": v_ed / 1000.0,
        "chord_moment": v_ed * a / 4.0 / 1.0e6,
        "batten_shear": v_ed * a / h0 / 1000.0,
        "batten_moment": v_ed * a / 2.0 / 1.0e6,
        "radius_of_gyration": i0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Battened built-up column: chord and batten forces (EN 1993-1-1 6.4.1, 6.4.3)",
        version="1.0.0",
        summary=(
            "Two-chord battened compression member by EN 1993-1-1 6.4: shear stiffness of the battened panels "
            "(6.73), efficiency factor μ (Table 6.8), effective second moment of area (6.74), mid-length moment "
            "with the L/500 bow and second-order amplification, design chord force (6.69), end-panel shear (6.70) "
            "and the end-panel moments and forces of Figure 6.11."
        ),
        keywords=(
            "EN 1993-1-1 6.4.3",
            "battened column",
            "batten plate",
            "built-up compression member",
            "efficiency factor mu",
            "chord force",
            "Vierendeel column",
            "欧标",
            "缀板柱",
            "缀板",
            "格构柱",
            "分肢轴力",
            "缀板内力",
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
            Param("chord_inertia", "In-plane second moment of area of one chord.", unit="mm**4", symbol="I_ch", **_POS),
            Param(
                "batten_inertia", "In-plane second moment of area of one batten.", unit="mm**4", symbol="I_b", **_POS
            ),
            Param("module_length", "Distance between battens, a.", unit="mm", symbol="a", **_POS),
            Param(
                "batten_planes",
                "Number of planes of battens.",
                unit="1",
                symbol="n",
                default=2,
                default_reason="battens on both faces, the usual two-chord column",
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
        ),
        outputs=(
            Output("chord_force", "Design chord force at mid-length (6.69).", "kN", "N_ch,Ed"),
            Output("panel_shear", "Shear in the end panel, π·M_Ed/L (6.70).", "kN", "V_Ed"),
            Output("chord_moment", "Chord moment in the end panel, V_Ed·a/4.", "kN*m", "M_ch"),
            Output("batten_shear", "Shear in the battens of the end panel, V_Ed·a/h0.", "kN", "V_b"),
            Output("batten_moment", "Moment at the batten ends, V_Ed·a/2.", "kN*m", "M_b"),
            Output("shear_stiffness", "Shear stiffness of the battened panels (6.73).", "kN", "S_v"),
            Output("effective_inertia", "0.5·h0²·A_ch + 2·μ·I_ch (6.74).", "mm**4", "I_eff"),
            Output("efficiency_factor", "μ from Table 6.8.", "1", "μ"),
            Output("critical_force", "π²·E·I_eff/L².", "kN", "N_cr"),
            Output("mid_moment", "Mid-length moment with second-order effects.", "kN*m", "M_Ed"),
            Output("slenderness", "λ = L/i0 for Table 6.8.", "1", "λ", intermediate=True),
            Output("radius_of_gyration", "i0 = √(I1/(2A_ch)).", "mm", "i_0", intermediate=True),
            Output("bow_imperfection", "e0 = L/500.", "mm", "e_0", intermediate=True),
        ),
        formulas=(
            "S_v = 24·E·I_ch/(a²·(1 + 2·I_ch·h0/(n·I_b·a))) ≤ 2π²·E·I_ch/a²",
            "I1 = 0.5·h0²·A_ch + 2·I_ch,   i0 = √(I1/(2A_ch)),   λ = L/i0",
            "μ = 1.0 (λ ≤ 75),   2 − λ/75 (75 < λ < 150),   0 (λ ≥ 150)",
            "I_eff = 0.5·h0²·A_ch + 2·μ·I_ch",
            "M_Ed = (N_Ed·e0 + M_Ed^I)/(1 − N_Ed/N_cr − N_Ed/S_v),   e0 = L/500",
            "N_ch,Ed = 0.5·N_Ed + M_Ed·h0·A_ch/(2·I_eff),   V_Ed = π·M_Ed/L",
            "end panel: M_ch = V_Ed·a/4,   V_b = V_Ed·a/h0,   M_b = V_Ed·a/2",
        ),
        assumptions=(
            "Two identical chords, hinged ends, laterally supported, with equal modules and battens at each end "
            "(6.4.1, 6.4.3.2).",
            "The end-panel values are those of Figure 6.11 for the member as a whole; with n planes of battens "
            "each plane carries its share.",
        ),
        limitations=(
            "The chord check under N_ch,Ed with the end-panel moment, and the batten and connection checks, are "
            "left to the user.",
            "Follows EN 1993-1-1:2005; clause numbers and some rules differ in the 2022 edition.",
        ),
        sources=(EN_BATTENED,),
        related=("mechanical/G-2401", "mechanical/G-2403", "mechanical/G-2406"),
        formula=_formula,
    )
)
