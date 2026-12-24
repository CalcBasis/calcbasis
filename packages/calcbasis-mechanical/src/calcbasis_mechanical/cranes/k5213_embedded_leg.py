"""mechanical/K-5213 — anchor leg of a tower crane cast into its foundation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5213"


def _formula(v, ctx):
    pull, push, side = v["pull"], v["push"], v["shear"]
    leg, plate, thick = v["leg_width"], v["plate_width"], v["plate_thickness"]
    deep, slab = v["embedment"], v["slab_depth"]
    if plate <= leg:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plate is not wider than the leg.",
            hint="plate_width must be larger than leg_width.",
        )
    if slab <= deep:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the leg reaches through the foundation.",
            hint="embedment is the depth of the plate below the top of the slab and must be less than slab_depth.",
        )
    face = plate**2 - leg**2
    above = pull * 1000.0 / face
    below = push * 1000.0 / plate**2
    reach = (plate - leg) / 2.0
    bend = 3.0 * max(above, below) * reach**2 / thick**2
    under = slab - deep
    up = pull * 1000.0 / (4.0 * (plate + deep) * deep)
    down = push * 1000.0 / (4.0 * (plate + under) * under)
    middle = side * (v["shear_height"] + deep / 2.0)  # kN*mm
    grip = side * 1000.0 / (leg * deep) + 6.0 * middle * 1000.0 / (leg * deep**2)
    lift = (
        v["concrete_weight"]
        * (deep / 3.0)
        * (plate**2 + (plate + 2.0 * deep) ** 2 + plate * (plate + 2.0 * deep))
        / 1e9
    )
    out = {
        "leg_stress": max(pull, push) * 10.0 / v["leg_area"],
        "plate_pressure_up": above,
        "plate_pressure_down": below,
        "plate_stress": bend,
        "shear_stress_up": up,
        "shear_stress_down": down,
        "side_pressure": grip,
        "cone_weight": lift,
        "cone_width": plate + 2.0 * deep,
    }
    if v["concrete_shear"] is not None:
        tau = v["concrete_shear"]
        out["shear_use"] = 100.0 * max(up, down) / tau
        root = pull * 1000.0 / (4.0 * tau)
        out["needed_embedment"] = (math.sqrt(plate**2 + 4.0 * root) - plate) / 2.0
        if out["shear_use"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("punching", "The shear stress in the concrete around the plate is above the value you allow.")
    if v["concrete_pressure"] is not None:
        out["pressure_use"] = 100.0 * max(above, below, grip) / v["concrete_pressure"]
        if out["pressure_use"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("crushing", "The pressure on the concrete is above the value you allow.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cast-in anchor leg of a tower crane",
        version="1.0.0",
        summary="Stresses around one cast-in leg of a tower crane foundation: pressure and bending of the anchor plate, shear in the concrete against pull-out and push-through, and side pressure on the leg.",
        keywords=(
            "tower crane anchor leg pull out",
            "cast-in fixing angle tower crane foundation",
            "embedded mast leg anchor plate",
            "塔机 预埋支腿 抗拔",
            "塔吊 预埋节 基础节 锚固",
            "固定支腿 混凝土 冲切",
        ),
        inputs=(
            optional_zero("pull", "Largest pull in the leg.", "kN", "T", "no pull"),
            optional_zero("push", "Largest push in the leg.", "kN", "C", "no push"),
            optional_zero("shear", "Horizontal force on this leg.", "kN", "V", "none given"),
            optional_zero("shear_height", "Height of this force above the slab.", "mm", "e", "at the top of the slab"),
            positive("leg_width", "Outer width of the square leg.", "mm", "b"),
            positive("leg_area", "Steel area of the leg.", "cm**2", "A"),
            positive("plate_width", "Width of the square anchor plate at its foot.", "mm", "c"),
            positive("plate_thickness", "Thickness of the plate.", "mm", "t"),
            positive("embedment", "Top of the slab to the plate.", "mm", "d"),
            positive("slab_depth", "Depth of the foundation slab.", "mm", "H"),
            positive("concrete_shear", "Shear stress that you allow in the concrete.", "MPa", "τ_a", required=False),
            positive("concrete_pressure", "Pressure that you allow on the concrete.", "MPa", "p_a", required=False),
            positive(
                "concrete_weight",
                "Weight of the concrete.",
                "kN/m**3",
                "γ",
                default=24.0,
                default_reason="usual for reinforced concrete, set your own value",
            ),
        ),
        outputs=(
            Output("leg_stress", "Stress in the leg from pull or push.", "MPa", "σ"),
            Output("plate_pressure_up", "Pressure of the plate on the concrete above it.", "MPa", "p_T"),
            Output("plate_pressure_down", "Pressure of the plate on the concrete below it.", "MPa", "p_C"),
            Output("plate_stress", "Bending stress in the plate at the face of the leg.", "MPa", "σ_b"),
            Output("shear_stress_up", "Shear stress in the concrete against pull-out.", "MPa", "τ_T"),
            Output("shear_stress_down", "Shear stress in the concrete below the plate.", "MPa", "τ_C"),
            Output("side_pressure", "Pressure of the leg on the concrete at the top of the slab.", "MPa", "p_V"),
            Output("cone_width", "Width of the concrete body at the top of the slab that a pull lifts.", "mm", "c_1"),
            Output("cone_weight", "Weight of this body.", "kN", "G_c"),
            Output("shear_use", "Shear stress over the value you allow.", "percent", "η_τ"),
            Output("needed_embedment", "Embedment that this shear stress asks for against the pull.", "mm", "d_min"),
            Output("pressure_use", "Largest pressure over the value you allow.", "percent", "η_p"),
        ),
        formulas=(
            "σ = max(T, C)/A, p_T = T/(c² − b²), p_C = C/c²",
            "σ_b = 3·max(p_T, p_C)·[(c − b)/2]²/t²",
            "τ_T = T/[4·(c + d)·d], τ_C = C/[4·(c + d_u)·d_u], d_u = H − d",
            "p_V = V/(b·d) + 6·V·(e + d/2)/(b·d²)",
            "c_1 = c + 2·d, G_c = γ·d·(c² + c_1² + c·c_1)/3",
            "η_τ = max(τ_T, τ_C)/τ_a, d_min = {√[c² + T/τ_a] − c}/2",
            "η_p = max(p_T, p_C, p_V)/p_a",
        ),
        assumptions=(
            "The plate takes the whole force. The grip of the concrete on the leg is left out.",
            "The concrete breaks along planes at 45 degrees. The shear stress counts halfway along them.",
            "The leg stays straight in the concrete, so the side pressure changes evenly with depth.",
        ),
        limitations=(
            "This is a stress check from statics, not a check by a concrete code. Take the final design from the code of your country and the manual of the crane.",
            "The breaking bodies of two legs overlap if they are closer than the width at the top. Edges of the slab cut them too.",
            "Bars that cross the breaking planes and hold the pull are not counted.",
            "The foundation as a whole must also not tip or slide.",
            "The plate edge farthest from the leg counts for bending as a strip. Ribs lower this stress.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-5001", "mechanical/K-5011", "mechanical/C-4508", "mechanical/K-4302"),
        formula=_formula,
    )
)
