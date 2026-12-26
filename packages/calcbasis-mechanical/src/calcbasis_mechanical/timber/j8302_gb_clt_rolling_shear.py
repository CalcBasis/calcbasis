"""mechanical/J-8302 — rolling shear in cross-laminated timber (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, LAYERS, PANEL_WIDTH, cross_laminated, gb50005, scope_error

CALC_ID = "mechanical/J-8302"


def _formula(v, ctx):
    _, stiffness, along = cross_laminated(CALC_ID, v)
    if len(along) == len(v["layers"]):
        raise scope_error(
            CALC_ID, "there is no cross layer.", "Check glued laminated timber for shear along the grain."
        )
    if v["glue_pressure"] <= 0.07:
        raise scope_error(
            CALC_ID, "the glue pressure must be above 0.07 MPa.", "The standard gives no strength below it."
        )
    good = v["glue_pressure"] >= 0.3 - 1e-9 and v["grooved"] == "no" and v["narrow"] == "no"
    strength = (0.38 if good else 0.22) * v["shear_strength"]
    width = v["width"]
    mean = sum(modulus * thick for modulus, thick, _ in along) / sum(thick for _, thick, _ in along)
    static = width * sum(modulus * thick * arm for modulus, thick, arm in along if arm > 0.0) / mean
    inertia = width * stiffness / mean
    stress = 1000.0 * v["shear_force"] * static / (inertia * width)
    if stress > strength * (1.0 + 1e-9):
        ctx.warn("overloaded", "The cross layers shear off.")
    return {
        "utilization": stress / strength,
        "shear_stress": stress,
        "rolling_strength": strength,
        "capacity": strength * inertia * width / static / 1000.0,
        "mean_modulus": mean,
        "effective_inertia": inertia,
        "static_moment": static,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rolling shear in cross-laminated timber (GB 50005)",
        version="1.0.0",
        summary="Rolling shear stress in the cross layers of a cross-laminated panel in bending against its strength.",
        keywords=(
            "rolling shear",
            "shear",
            "panel",
            "滚剪",
            "受剪",
            "胶合压力",
            "GB 50005",
            "cross-laminated timber",
            "CLT",
            "timber",
            "正交胶合木",
            "木结构",
        ),
        inputs=(
            LAYERS,
            PANEL_WIDTH,
            Param("shear_force", "Design shear force on this width.", unit="kN", symbol="V", hard_min=0.0),
            Param(
                "shear_strength",
                "Design shear strength along the grain of the outer layer.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "glue_pressure",
                "Pressure at which the panel was glued.",
                unit="MPa",
                symbol="p",
                required=False,
                default=0.3,
                default_reason="a press",
                hard_min=0.0,
            ),
            Param(
                "grooved",
                "yes: the boards have grooves against warping.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="plain boards",
            ),
            Param(
                "narrow",
                "yes: the panel is narrower than 4 times its depth.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a wide panel",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("shear_stress", "Rolling shear stress.", "MPa", "τ_r"),
            Output("rolling_strength", "Design rolling shear strength.", "MPa", "f_r"),
            Output("capacity", "Design shear capacity of this width.", "kN", "V_u"),
            Output("mean_modulus", "Mean modulus of the layers along the span.", "MPa", "E_0"),
            Output("effective_inertia", "Effective moment of inertia.", "mm**4", "I_ef"),
            Output("static_moment", "Effective static moment.", "mm**3", "ΔS"),
        ),
        formulas=(
            "τ_r = V·ΔS/(I_ef·b) ≤ f_r",
            "ΔS = Σ(E_i·b·t_i·e_i)/E_0, layers on one side of the axis",
            "I_ef = EI/E_0, E_0 = Σ(b·t_i·E_i)/A",
            "f_r = 0.38·f_v, or 0.22·f_v with grooves, a narrow panel or p < 0.3 MPa",
        ),
        assumptions=("The layup is symmetrical and the cross layers carry no stress along the span.",),
        limitations=(
            GB_SCOPE,
            "The shear along the grain in the layers along the span is not checked here; it is seldom decisive.",
        ),
        sources=(gb50005("G.0.5, G.0.6", "Equations G.0.5-1 to G.0.5-4 and the strengths."),),
        related=(
            "mechanical/J-8301",
            "mechanical/J-8303",
            "mechanical/J-6102",
        ),
        formula=_formula,
    )
)
