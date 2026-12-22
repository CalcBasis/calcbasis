"""mechanical/L-7111 — interstorey drift for damage limitation, EN 1998-1 4.4.3.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_seismic import en1998_1

CALC_ID = "mechanical/L-7111"
LIMIT = {"brittle": 0.005, "ductile": 0.0075, "separated_or_none": 0.010}
REDUCTION = {"I": 0.5, "II": 0.5, "III": 0.4, "IV": 0.4}


def _formula(v, ctx):
    nu = REDUCTION[v["importance_class"]] if v["reduction_factor"] is None else v["reduction_factor"]
    drift = v["displacement_behaviour_factor"] * v["elastic_drift"]
    allowed = LIMIT[v["nonstructural_elements"]] * 1000.0 * v["storey_height"]
    use = nu * drift / allowed
    if use > 1.0 + 1e-9:
        ctx.warn("drift_exceeds_limit", "The reduced interstorey drift ν d_r is above the damage limitation limit.")
    return {
        "utilization": use,
        "reduced_drift": nu * drift,
        "allowed_drift": allowed,
        "design_drift": drift,
        "reduction_used": nu,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Interstorey drift limit for damage limitation (EN 1998-1)",
        version="1.0.0",
        summary=(
            "Damage limitation check of a storey, d_r ν ≤ 0.005 h, 0.0075 h or 0.010 h by EN 1998-1 4.4.3.2, with "
            "d_r = q_d d_e from the linear analysis and ν from the importance class."
        ),
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "interstorey drift",
            "damage limitation",
            "drift limit",
            "displacement behaviour factor",
            "欧标层间变形限值",
            "损伤限制",
            "欧标地震位移",
        ),  # fmt: skip
        inputs=(
            Param(
                "elastic_drift",
                "Storey drift from the linear analysis with the design spectrum.",
                unit="mm",
                symbol="d_e",
                hard_min=0.0,
            ),
            Param(
                "displacement_behaviour_factor",
                "Displacement behaviour factor, equal to q unless otherwise specified. Use 1 if the drift is already d_r.",
                symbol="q_d",
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param(
                "storey_height", "Storey height.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),  # fmt: skip
            Param(
                "nonstructural_elements",
                "brittle: brittle elements attached to the structure; ductile; separated_or_none: fixed so that they do "
                "not interfere, or none.",
                kind="choice",
                choices=tuple(LIMIT),
            ),
            Param(
                "importance_class",
                "Importance class of the building (Table 4.3).",
                kind="choice",
                choices=tuple(REDUCTION),
                default="II",
                default_reason="Ordinary buildings.",
            ),
            Param(
                "reduction_factor",
                "Your own reduction factor, for example from a National Annex.",
                symbol="ν",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Reduced drift over allowed drift.", "1", "ν d_r/d_lim"),
            Output("reduced_drift", "Drift under the damage limitation earthquake.", "mm", "ν d_r"),
            Output("allowed_drift", "Allowed value.", "mm", "d_lim"),
            Output("design_drift", "Design interstorey drift.", "mm", "d_r"),
            Output("reduction_used", "Reduction factor used.", "1", "ν_used"),
        ),
        formulas=(
            "d_r = q_d d_e",
            "ν = 0.5 (classes I, II), 0.4 (classes III, IV)",
            "ν d_r ≤ 0.005 h (brittle), 0.0075 h (ductile), 0.010 h (separated or none)",
        ),
        assumptions=("The damage limitation earthquake has the same spectrum shape as the design earthquake.",),
        limitations=(
            "Sections 5 to 9 of the code may set other limits.",
            "For T_1 < T_C the factor q_d is generally larger than q.",
        ),
        sources=(
            en1998_1(
                "4.4.3.2(1), (2) and Note, expressions (4.31) to (4.33); 4.3.4(1), expression (4.23)",
                "ν = 0.4 for importance classes III and IV and 0.5 for I and II.",
            ),
        ),
        related=("mechanical/L-7110", "mechanical/L-7105", "mechanical/L-8109"),
        formula=_formula,
    )
)
