"""mechanical/L-8111 — need for gravity second-order effects, GB/T 50011 3.6.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_seismic_sources import gb50011

CALC_ID = "mechanical/L-8111"
THRESHOLD = 0.10


def _formula(v, ctx):
    ma = v["gravity_above"] * v["storey_drift"] / 1000.0  # kN·mm → kN·m
    m0 = v["storey_shear"] * v["storey_height"] / 1000.0
    theta = ma / m0
    if theta > THRESHOLD:
        ctx.warn("second_order_required", f"θ = {theta:.3f} > 0.1: include gravity second-order effects.")
    return {"stability_coefficient": theta, "additional_moment": ma, "initial_moment": m0,
            "threshold_ratio": theta / THRESHOLD}  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Gravity second-order effect check θ (GB 50011)",
        version="1.0.0",
        summary=(
            "Stability coefficient θ = ΣG·Δu/(V·h), the gravity additional moment over the initial moment of a "
            "storey; second-order effects must be included when it exceeds 0.1 (GB/T 50011-2010 (2024 edition) "
            "3.6.3 and its commentary)."
        ),
        keywords=(
            "GB 50011",
            "P-delta",
            "second order",
            "stability coefficient",
            "重力二阶效应",
            "稳定系数",
            "重力附加弯矩",
            "抗震",
        ),  # fmt: skip
        inputs=(
            Param(
                "gravity_above",
                "Total gravity load above the storey (design value).",
                unit="kN",
                symbol="ΣG_i",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "storey_drift",
                "Mean storey drift under the earthquake (elastic or elasto-plastic).",
                unit="mm",
                symbol="Δu_i",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "storey_shear",
                "Storey seismic shear (design value).",
                unit="kN",
                symbol="V_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "storey_height", "Storey height.", unit="mm", symbol="h_i", hard_min=0.0, hard_min_exclusive=True
            ),  # fmt: skip
        ),
        outputs=(
            Output("stability_coefficient", "Stability coefficient θ = Ma/M0.", "1", "θ_i"),
            Output("threshold_ratio", "θ over the limit 0.1.", "1", "θ_i/0.1"),
            Output("additional_moment", "Gravity additional moment ΣG·Δu.", "kN·m", "M_a", intermediate=True),
            Output("initial_moment", "Initial moment V·h.", "kN·m", "M_0", intermediate=True),
        ),
        formulas=("θ_i = M_a/M_0 = ΣG_i Δu_i/(V_i h_i) > 0.1 → include second-order effects",),
        assumptions=("Δu is the mean drift of the storey (at its centre of mass).",),
        limitations=("The second-order analysis itself is not done here.",),
        sources=(
            gb50011(
                "3.6.3 and its commentary, expression (1)",
                "Include gravity second-order effects when the gravity additional moment (gravity above the "
                "storey × mean storey drift) exceeds 10 % of the initial moment (storey shear × storey "
                "height); commentary θi = ΣGi·Δui/(Vi·hi) > 0.1.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-8109",),
        formula=_formula,
    )
)
