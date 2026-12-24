"""mechanical/C-4511 — Shear friction at a column base or joint (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import aci318
from ._gb import not_negative, positive, zero

CALC_ID = "mechanical/C-4511"
SCOPE = "Follows ACI 318-95 with its strength reduction factor of 0.85. Later editions have changed limits and factors."
_FRICTION = {"monolithic": 1.4, "roughened": 1.0, "not_roughened": 0.6, "steel": 0.7}
_WEIGHT = {"normal": 1.0, "sand_lightweight": 0.85, "all_lightweight": 0.75}
_PSI = 0.006894757293168361
_PHI = 0.85


def _formula(v, ctx):
    mu = _FRICTION[v["surface"]] * _WEIGHT[v["concrete_type"]]
    area, load = v["contact_area"], v["shear_force"]
    yielding = v["yield_strength"]
    if yielding > 60000.0 * _PSI:
        yielding = 60000.0 * _PSI
        ctx.warn("yield_strength_cut", "The code counts at most 60 000 psi (414 MPa) for these bars.")
    angle = math.radians(v["bar_angle"])
    slope = mu * math.sin(angle) + math.cos(angle)
    top = min(0.2 * v["concrete_strength"], 800.0 * _PSI) * area / 1000.0
    pull = v["net_tension"] * 1000.0 / (_PHI * yielding * math.sin(angle))
    if v["compression"] > 0.0 and v["net_tension"] > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the joint is either pressed or pulled.",
            hint="Give compression or net_tension, not both.",
        )
    needed = max(load / _PHI - mu * v["compression"], 0.0) * 1000.0 / (yielding * slope) + pull
    result = {
        "friction": mu,
        "upper_limit": _PHI * top,
        "needed_steel": needed,
        "limit_utilization": 100.0 * load / (_PHI * top),
    }
    use = result["limit_utilization"]
    if v["bar_area"] is not None:
        bars = v["bar_area"] - pull
        if bars < 0.0:
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: the net tension alone needs {pull:.4g} mm2 of bars.", hint="Add bars."
            )
        strength = min(bars * yielding * slope / 1000.0 + mu * v["compression"], top)
        if strength > 0.0:
            result["design_strength"] = _PHI * strength
            use = 100.0 * load / (_PHI * strength)
        else:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: without bars and without compression the joint carries nothing.",
                hint="Add bars across the joint.",
            )
    result["utilization"] = use
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The shear is {use:.4g} % of the strength.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear friction at a column base or joint (ACI 318-95)",
        version="1.0.0",
        summary="Shear that a joint between a column and its footing, a construction joint or a steel plate with bars carries by friction, and the bars it needs, to ACI 318-95, 11.7.",
        keywords=(
            "column slides on its footing",
            "will the column slide on the top of the footing",
            "柱子在基础顶面滑动",
            "柱子会不会滑动",
            "shear friction",
            "column base shear",
            "construction joint",
            "dowels",
            "shear transfer",
            "roughened joint",
            "interface shear",
            "剪摩擦",
            "柱脚抗剪",
            "施工缝抗剪",
            "插筋",
            "界面抗剪",
            "ACI 318",
            "ACI 318-95",
        ),
        inputs=(
            Param(
                "surface",
                "Joint: monolithic concrete, a hardened surface roughened to about 6 mm (1/4 in), a surface that is not roughened, or rolled steel with studs or bars.",
                kind="choice",
                choices=("monolithic", "roughened", "not_roughened", "steel"),
            ),
            positive("shear_force", "Shear across the joint with load factors.", "kN", "V_u"),
            positive("contact_area", "Area of concrete that carries the shear.", "mm**2", "A_c"),
            positive("concrete_strength", "Specified cylinder strength of the weaker concrete.", "MPa", "f_c'"),
            positive("yield_strength", "Yield strength of the bars; at most 414 MPa counts.", "MPa", "f_y"),
            not_negative(
                "bar_area",
                "Area of the bars that cross the joint. Without it, only the needed area and the upper limit are checked.",
                "mm**2",
                "A_vf",
                False,
            ),
            Param(
                "bar_angle",
                "Angle between bars and joint. Below 90 degrees the shear must pull the bars.",
                unit="deg",
                symbol="α_f",
                default=90.0,
                default_reason="bars square to the joint",
                hard_min=30.0,
                hard_max=90.0,
            ),
            zero(
                "compression",
                "Permanent compression across the joint, without load factors above 1.",
                "kN",
                "N_c",
                "compression left out, on the safe side",
            ),
            zero(
                "net_tension", "Tension across the joint with load factors.", "kN", "N_t", "no tension across the joint"
            ),
            Param(
                "concrete_type",
                "Weight of the concrete.",
                kind="choice",
                choices=("normal", "sand_lightweight", "all_lightweight"),
                default="normal",
                default_reason="footings are made of normal concrete",
            ),
        ),
        outputs=(
            Output("friction", "Coefficient of friction.", "1", "μ"),
            Output("upper_limit", "Largest design strength that the concrete allows.", "kN", "φV_max"),
            Output("needed_steel", "Bars that the shear and the tension need.", "mm**2", "A_req"),
            Output("limit_utilization", "Shear over the upper limit.", "percent", "η_c"),
            Output("design_strength", "Design strength of the joint with the given bars.", "kN", "φV_n"),
            Output("utilization", "Shear over the design strength.", "percent", "η"),
        ),
        formulas=(
            "μ = 1.4, 1.0, 0.6 or 0.7 for the surface, times λ for the concrete",
            "V_n = A_vf·f_y·(μ·sin α_f + cos α_f) + μ·N_c",
            "V_n ≤ 0.2·f_c'·A_c and ≤ 5.52 MPa·A_c (800 psi)",
            "A_req = (V_u/φ − μ·N_c)/(f_y·(μ·sin α_f + cos α_f)) + A_t, φ = 0.85",
            "A_t = N_t/(φ·f_y·sin α_f)",
        ),
        assumptions=(
            "The bars are anchored on both sides so that they can yield.",
            "The surface is clean and free of laitance; steel is clean and free of paint.",
            "The factor 0.85 also serves the bars for the net tension. This is on the safe side of 0.9.",
        ),
        limitations=(
            SCOPE,
            "The code gives no friction value of its own for grout. Take the surface below or above the grout with the smaller value.",
            "A shear key needs its own check of the bearing and of the concrete that it can break out.",
            "Moments across the joint need their own bars, unless they balance.",
        ),
        sources=(aci318("9.3.2.3 and 11.7", "Friction, upper limits, tension and compression across the joint."),),
        related=(
            "mechanical/C-4204",
            "mechanical/C-4507",
            "mechanical/C-8705",
        ),
        formula=_formula,
    )
)
