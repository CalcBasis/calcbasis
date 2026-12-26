"""mechanical/Z-5203 — deflection of a sprocket shaft and engagement of the teeth."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BEAM, MODULAR_SHAFT

CALC_ID = "mechanical/Z-5203"


def _formula(v, ctx):
    size, bore, span, load = v["size"], v["bore"], v["span"], v["shaft_load"]
    if (bore is not None) != (v["section"] == "tube"):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: a tube, and only a tube, needs a bore.", hint="Check the section."
        )
    if v["section"] == "square":
        inertia = size**4 / 12.0
    else:
        if bore is not None and bore >= size:
            raise CalcError("invalid_value", f"{CALC_ID}: the bore is not smaller than the tube.", hint="Check both.")
        inertia = math.pi * (size**4 - (bore or 0.0) ** 4) / 64.0
    per_square = 10.0 * load / (384.0 * 1000.0 * v["modulus"] * inertia)  # 2·y/l over l²
    limit = math.tan(math.radians(v["angle_limit"]))
    angle = math.degrees(math.atan(per_square * span**2))
    if angle > v["angle_limit"] * (1.0 + 1e-12):
        ctx.warn("teeth_skip", "The shaft bends too far for the teeth: add a bearing or take a stiffer shaft.")
    return {
        "deflection": per_square * span**3 / 2.0,
        "engagement_angle": angle,
        "utilization": angle / v["angle_limit"],
        "bending_stress": load * span * size / (16.0 * inertia),
        "longest_span": math.sqrt(limit / per_square),
        "largest_load": load * limit / (per_square * span**2),
        "inertia": inertia,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of a sprocket shaft and engagement of the teeth",
        version="1.0.0",
        summary="Deflection and stress of a square, round or tubular shaft under the even pull of a modular belt, the engagement angle of the outer teeth against its limit, and the longest span between bearings.",
        keywords=(
            "sprocket shaft",
            "square shaft deflection",
            "tooth engagement angle",
            "modular belt shaft",
            "intermediate bearing",
            "方轴",
            "链轮轴",
            "轴挠度",
            "啮合角",
            "中间轴承",
        ),
        inputs=(
            Param("section", "Shape of the shaft.", kind="choice", choices=("square", "round", "tube")),
            Param(
                "size",
                "Side of the square or outer diameter.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bore",
                "Inner diameter of a tube.",
                unit="mm",
                symbol="d_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span", "Distance between the bearings.", unit="mm", symbol="l", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "shaft_load",
                "Load on the shaft, spread evenly over the span, for example from mechanical/Z-5201.",
                unit="N",
                symbol="F_W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                required=False,
                default=210.0,
                default_reason="steel, as in the guide",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle_limit",
                "Greatest engagement angle.",
                unit="deg",
                symbol="α_lim",
                required=False,
                default=1.2,
                default_reason="straight Siegling Prolink belts",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
            ),
        ),
        outputs=(
            Output("deflection", "Deflection at mid span.", "mm", "y_W"),
            Output("engagement_angle", "Engagement angle of the teeth.", "deg", "α_z"),
            Output("utilization", "Angle over its limit.", "1", "u"),
            Output("bending_stress", "Greatest bending stress.", "MPa", "σ_b"),
            Output("longest_span", "Span at which this load reaches the limit.", "mm", "l_max"),
            Output("largest_load", "Load that reaches the limit at this span.", "N", "F_max"),
            Output("inertia", "Second moment of area.", "mm**4", "I"),
        ),
        formulas=(
            "y_W = 5·F_W·l³/(384·E·I)",
            "α_z = arctan(2·y_W/l) ≤ α_lim",
            "σ_b = F_W·l·d/(16·I)",
        ),
        assumptions=(
            "The shaft rests freely in two bearings.",
            "The belt pulls evenly over the whole span.",
        ),
        limitations=(
            "Torque and keyways are not counted in the stress.",
            "With a bearing in the middle the shaft is a continuous beam: this relation then no longer holds.",
        ),
        sources=(
            MODULAR_SHAFT,
            BEAM,
        ),
        related=(
            "mechanical/Z-5201",
            "mechanical/M-2006",
            "mechanical/M-2101",
        ),
        formula=_formula,
    )
)
