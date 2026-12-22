"""mechanical/L-7110 — interstorey drift sensitivity coefficient, EN 1998-1 4.4.2.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_seismic import en1998_1

CALC_ID = "mechanical/L-7110"


def _formula(v, ctx):
    drift = v["displacement_behaviour_factor"] * v["elastic_drift"]
    theta = v["gravity_load"] * drift / (v["storey_shear"] * 1000.0 * v["storey_height"])
    out = {"sensitivity": theta, "design_drift": drift, "utilization": theta / 0.3}
    if theta <= 0.1 * (1.0 + 1e-9):
        out["amplification"] = 1.0
    elif theta <= 0.2 * (1.0 + 1e-9):
        out["amplification"] = 1.0 / (1.0 - theta)
        ctx.warn("second_order_needed", "θ is above 0.1: multiply the seismic action effects by 1/(1 − θ).")
    elif theta <= 0.3 * (1.0 + 1e-9):
        ctx.warn(
            "second_order_analysis_needed",
            "θ is between 0.2 and 0.3: the factor 1/(1 − θ) is not enough, a second-order analysis is needed.",
        )
    else:
        ctx.warn("sensitivity_too_high", "θ is above 0.3, which the code does not allow: stiffen the storey.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="P-Δ sensitivity coefficient of a storey under earthquake (EN 1998-1)",
        version="1.0.0",
        summary=(
            "Interstorey drift sensitivity coefficient θ = P_tot d_r/(V_tot h) of EN 1998-1 4.4.2.2 with the limits 0.1, "
            "0.2 and 0.3, and the amplification 1/(1 − θ) of the seismic action effects."
        ),
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "P-delta",
            "interstorey drift sensitivity",
            "second-order effects",
            "欧标二阶效应系数",
            "欧标地震 P-Δ",
            "敏感系数 θ",
        ),  # fmt: skip
        inputs=(
            Param(
                "gravity_load",
                "Total gravity load at and above the storey in the seismic design situation.",
                unit="kN",
                symbol="P_tot",
                hard_min=0.0,
            ),
            Param(
                "storey_shear",
                "Total seismic storey shear.",
                unit="kN",
                symbol="V_tot",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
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
                "storey_height", "Interstorey height.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),  # fmt: skip
        ),
        outputs=(
            Output("sensitivity", "Interstorey drift sensitivity coefficient.", "1", "θ"),
            Output("amplification", "Factor on the seismic action effects, for θ up to 0.2.", "1", "1/(1 − θ)"),
            Output("design_drift", "Design interstorey drift.", "mm", "d_r"),
            Output("utilization", "θ over its upper limit 0.3.", "1", "θ/0.3"),
        ),
        formulas=(
            "d_r = q_d d_e",
            "θ = P_tot d_r/(V_tot h) ≤ 0.3",
            "θ ≤ 0.1: no second-order effects; 0.1 < θ ≤ 0.2: factor 1/(1 − θ)",
        ),
        assumptions=("The drift is the difference of the average displacements at the top and bottom of the storey.",),
        limitations=("One storey at a time; check every storey and both directions.",),
        sources=(
            en1998_1("4.4.2.2(2) to (4), expression (4.28); 4.3.4(1), expression (4.23)", "Limits 0.10, 0.2 and 0.3."),
        ),
        related=("mechanical/L-7111", "mechanical/L-7105", "mechanical/L-8111"),
        formula=_formula,
    )
)
