"""mechanical/L-2305 — wind force on rooftop equipment, ASCE 7-16, as given in a manufacturer's guide."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-2305"


def _formula(v, ctx):
    qh, af, ar = v["velocity_pressure"], v["side_area"], v["plan_area"]
    lateral, uplift = qh * v["lateral_coefficient"] * af, qh * v["uplift_coefficient"] * ar
    if v["lateral_coefficient"] < 1.9 or v["uplift_coefficient"] < 1.5:
        ctx.warn(
            "reduced_coefficient",
            "A coefficient below 1.9 or 1.5 needs large equipment: check the rule in the standard.",
        )
    moment = lateral * v["load_height"]
    return {
        "lateral_force": lateral,
        "uplift_force": uplift,
        "overturning_moment": moment,
        "lateral_pressure": qh * v["lateral_coefficient"],
        "uplift_pressure": qh * v["uplift_coefficient"],
    }


def _coefficient(name, text, symbol, value):
    return Param(
        name,
        text,
        symbol=symbol,
        default=value,
        default_reason="Value for most equipment; the largest one.",
        hard_min=1.0,
        hard_max=value,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Wind force on rooftop equipment (ASCE 7-16)",
        version="1.0.0",
        summary="Lateral force and uplift on units and other equipment on a roof from the velocity pressure at the mean roof height, with the coefficients GC_r of ASCE 7-16.",
        keywords=(
            "rooftop equipment wind load",
            "GCr 1.9 lateral 1.5 uplift",
            "HVAC unit wind force on roof",
            "rooftop unit anchorage wind",
            "屋顶设备 风荷载 GCr",
            "屋面空调机组 上拔力",
            "屋顶设备 水平风力",
        ),
        inputs=(
            Param(
                "velocity_pressure",
                "Velocity pressure at the mean roof height, strength level, with K_z, K_zt, K_d and K_e.",
                unit="lbf/ft^2",
                symbol="q_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_area",
                "Vertical area of the equipment projected on a plane normal to the wind.",
                unit="ft^2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plan_area",
                "Horizontal projected area of the equipment.",
                unit="ft^2",
                symbol="A_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _coefficient("lateral_coefficient", "Coefficient of the lateral force.", "GC_r", 1.9),
            _coefficient("uplift_coefficient", "Coefficient of the uplift.", "GC_r,v", 1.5),
            Param(
                "load_height",
                "Height of the middle of the side area above the plane of the anchors.",
                unit="ft",
                symbol="e",
                default=0.0,
                default_reason="No overturning moment is asked for.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("lateral_force", "Lateral force, strength level.", "lbf", "F_h"),
            Output("uplift_force", "Uplift, strength level.", "lbf", "F_v"),
            Output("overturning_moment", "Moment of the lateral force at the anchors.", "lbf*ft", "M"),
            Output("lateral_pressure", "Lateral pressure on the side area.", "lbf/ft^2", "p_h", True),
            Output("uplift_pressure", "Uplift pressure on the plan area.", "lbf/ft^2", "p_v", True),
        ),
        formulas=(
            "F_h = q_h GC_r A_f, GC_r = 1.9",
            "F_v = q_h GC_r,v A_r, GC_r,v = 1.5",
            "M = F_h e",
        ),
        assumptions=("Lateral force and uplift act together.",),
        limitations=(
            "The standard lets the coefficients go down for equipment that is large next to the building. That rule was not found in a free source: the largest values are the default.",
            "ASCE/SEI 7-22 replaced this edition.",
        ),
        sources=(
            Source(
                title="Application Guide, Variable Air Volume for Rooftop Units: Wind and seismic, ASCE/SEI 7-16",
                publisher="Johnson Controls",
                license_status="method_cited",
                year=2020,
                section="Wind load equations for roof-mounted equipment",
                note="Quotes q_h, the two force equations, 1.9 and 1.5 for most applications, and K_e.",
            ),
            Source(
                title="Instructions for proper use of rooftop equipment wind pressure calculator (ASCE 7-16, 29.4-1)",
                publisher="Engineering Express",
                license_status="method_cited",
                section="Coefficients",
                note="Gives the same two values as the worst case.",
            ),
        ),
        related=("mechanical/L-2007", "mechanical/L-2301"),
        formula=_formula,
    )
)
