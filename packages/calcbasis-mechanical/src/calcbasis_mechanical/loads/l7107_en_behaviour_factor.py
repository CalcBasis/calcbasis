"""mechanical/L-7107 — behaviour factor of concrete and steel buildings, EN 1998-1 5.2.2.2 and 6.3.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_seismic import en1998_1

CALC_ID = "mechanical/L-7107"

# system -> (DCM base, DCM uses α_u/α_1, DCH base, DCH uses α_u/α_1)
CONCRETE = {
    "concrete_frame_or_frame_dual": (3.0, True, 4.5, True),
    "concrete_wall_dual_or_coupled_wall": (3.0, True, 4.5, True),
    "concrete_uncoupled_wall": (3.0, False, 4.0, True),
    "concrete_torsionally_flexible": (2.0, False, 3.0, False),
    "concrete_inverted_pendulum": (1.5, False, 2.0, False),
}
STEEL = {
    "steel_moment_frame": (4.0, False, 5.0, True),
    "steel_diagonal_bracing": (4.0, False, 4.0, False),
    "steel_v_bracing": (2.0, False, 2.5, False),
    "steel_eccentric_bracing": (4.0, False, 5.0, True),
    "steel_inverted_pendulum": (2.0, False, 2.0, True),
    "steel_moment_frame_with_concentric_bracing": (4.0, False, 4.0, True),
}
WALLS = ("concrete_wall_dual_or_coupled_wall", "concrete_uncoupled_wall", "concrete_torsionally_flexible")


def _formula(v, ctx):
    system, concrete = v["system"], v["system"] in CONCRETE
    if v["ductility_class"] == "DCL":
        ctx.warn("low_ductility", "Class DCL is recommended only for low seismicity.")
        return {"behaviour_factor": 1.5, "reference_value": 1.5}
    base_m, use_m, base_h, use_h = (CONCRETE if concrete else STEEL)[system]
    base, uses = (base_m, use_m) if v["ductility_class"] == "DCM" else (base_h, use_h)
    ratio, limit = v["overstrength_ratio"], 1.5 if concrete else 1.6
    if ratio > limit * (1 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: α_u/α_1 may not be taken above {limit:g}.",
            hint="EN 1998-1 5.2.2.2(8) and 6.3.2(6).",
        )
    if uses and v["regular_in_plan"] == "no" and v["ratio_source"] == "default_value":
        ratio = 0.5 * (1.0 + ratio)
    reference = base * ratio if uses else base
    q = reference * (1.0 if v["regular_in_elevation"] == "yes" else 0.8)
    out = {"reference_value": reference}
    if uses:
        out["overstrength_ratio_used"] = ratio
    if concrete:
        k_w = 1.0
        if system in WALLS:
            if v["wall_aspect_ratio"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: systems with walls need wall_aspect_ratio.",
                    hint="Sum of the wall heights over the sum of the wall lengths.",
                )
            k_w = min(max((1.0 + v["wall_aspect_ratio"]) / 3.0, 0.5), 1.0)
        out["wall_factor"] = k_w
        q = max(q * k_w, 1.5)
    return {"behaviour_factor": q, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Behaviour factor q of concrete and steel buildings (EN 1998-1)",
        version="1.0.0",
        summary="Upper limit of the behaviour factor q for horizontal seismic action from the structural system, the ductility class DCL, DCM or DCH, the ratio α_u/α_1, the wall factor k_w and the regularity, by EN 1998-1 5.2.2.2 and 6.3.2.",
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "behaviour factor",
            "q factor",
            "ductility class",
            "DCM",
            "DCH",
            "response modification",
            "欧标性能系数 q",
            "延性等级",
            "结构性能系数",
            "超强系数 αu/α1",
        ),
        inputs=(
            Param(
                "system",
                "Structural system. Concrete frame or frame-equivalent dual; wall-equivalent dual or coupled walls; uncoupled walls; torsionally flexible; inverted pendulum. Steel moment frame, concentric diagonal or V bracing, eccentric bracing, inverted pendulum, moment frame with concentric bracing.",
                kind="choice",
                choices=(*CONCRETE, *STEEL),
            ),
            Param("ductility_class", "DCL low, DCM medium, DCH high.", kind="choice", choices=("DCL", "DCM", "DCH")),
            Param(
                "overstrength_ratio",
                "Ratio α_u/α_1. Concrete, regular in plan: one-storey frame 1.1, one-bay frame 1.2, multi-storey multi-bay frame 1.3; two uncoupled walls in each direction 1.0, other uncoupled walls 1.1, coupled walls 1.2. Steel: Figures 6.1 to 6.8.",
                symbol="α_u/α_1",
                hard_min=1.0,
                hard_max=3.0,
                default=1.0,
                default_reason="On the safe side.",
            ),
            Param(
                "ratio_source",
                "default_value of the code, halved towards 1.0 for buildings not regular in plan; or pushover analysis.",
                kind="choice",
                choices=("default_value", "pushover"),
                default="default_value",
                default_reason="No pushover analysis.",
            ),
            Param(
                "regular_in_plan",
                "Regular in plan (mechanical/L-7101).",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="Check with L-7101.",
            ),
            Param(
                "regular_in_elevation",
                "Regular in elevation (mechanical/L-7101).",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="Check with L-7101.",
            ),
            Param(
                "wall_aspect_ratio",
                "Prevailing aspect ratio of the walls, Σh_w/Σl_w.",
                symbol="α_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("behaviour_factor", "Upper limit of the behaviour factor.", "1", "q"),
            Output("reference_value", "Value for a building regular in elevation, before the wall factor.", "1", "q_o"),
            Output("overstrength_ratio_used", "Ratio used.", "1", "(α_u/α_1)_used"),
            Output("wall_factor", "Factor for the failure mode of walls.", "1", "k_w"),
        ),
        formulas=(
            "concrete: q = q_o k_w ≥ 1.5, steel: q = q_o",
            "q_o = table value, times α_u/α_1 where the table says so",
            "not regular in elevation: q_o → 0.8 q_o",
            "not regular in plan, default ratio: α_u/α_1 → (1 + α_u/α_1)/2",
            "k_w = (1 + α_o)/3, 0.5 to 1, for wall, wall-equivalent and torsionally flexible systems; 1.0 for others",
            "DCL: q = 1.5",
        ),
        assumptions=("The detailing rules of the ductility class are met.",),
        limitations=(
            "Composite, timber, masonry, precast and infilled frames have other values.",
            "For steel class DCL the National Annex may allow up to 2.",
            "Large lightly reinforced walls belong to class DCM.",
        ),
        sources=(
            en1998_1(
                "5.2.2.2, Table 5.1, expressions (5.1) to (5.3); 5.3.3; 6.1.2, Table 6.1; 6.3.2, Table 6.2; 4.2.3.1(7)",
                "Basic values of the behaviour factor, limits 1.5 and 1.6 of the ratio, factor 0.8.",
            ),
        ),
        related=(
            "mechanical/L-7101",
            "mechanical/L-7006",
            "mechanical/L-7104",
        ),
        formula=_formula,
    )
)
