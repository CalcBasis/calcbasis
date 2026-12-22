"""mechanical/M-7110 — roller freewheel: wedge angle, roller force and contact pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._contact import HERTZ
from ._drive import positive

CALC_ID = "mechanical/M-7110"

WEDGE = Source(
    title="Roller wedged between a flat and a round race",
    license_status="own_derivation",
    note="Only the two contact forces act on a roller, so they lie on one line through both contact points. That line makes "
    "half the wedge angle with each normal. The roller holds as long as the tangent of this half angle is below the "
    "friction coefficient.",
)


def _formula(v, ctx):
    ring, roller, flat = v["race_diameter"] / 2.0, v["roller_diameter"] / 2.0, v["flat_distance"]
    if roller >= ring:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the roller does not fit into the race of {2 * ring:g} mm.",
            hint="race_diameter is the inner diameter of the outer ring.",
        )
    cosine = (flat + roller) / (ring - roller)
    if cosine >= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: between flat and race there is only room for a roller of {ring - flat:.6g} mm.",
            hint="Use a smaller roller or a smaller flat distance, so that the roller can wedge beside the middle.",
        )
    wedge = math.acos(cosine)
    half = math.tan(wedge / 2.0)
    limit = 2.0 * math.atan(v["friction_coefficient"])
    torque = 1000.0 * v["torque"] * v["service_factor"]
    rollers = v["rollers"] * v["load_share"]
    push = torque / (rollers * ring * half)
    line = push / v["roller_length"]
    modulus = v["modulus"] / (1.0 - v["poisson_ratio"] ** 2)

    def pressure(total: float) -> float:
        return math.sqrt(line * modulus * total / (2.0 * math.pi))

    inner, outer = pressure(1.0 / roller), pressure(1.0 / roller - 1.0 / ring)
    result = {
        "wedge_angle": math.degrees(wedge),
        "largest_wedge_angle": math.degrees(limit),
        "friction_needed": half,
        "normal_force": push,
        "flat_pressure": inner,
        "race_pressure": outer,
        "ring_pressure": rollers * push / (2.0 * math.pi * ring * v["roller_length"]),
    }
    if wedge > limit * (1.0 + 1e-9):
        ctx.warn(
            "does_not_grip",
            f"The wedge angle of {math.degrees(wedge):.4g}° is above {math.degrees(limit):.4g}°. The rollers slip instead of "
            "gripping, so forces and pressures are only theoretical.",
        )
    allowable = v["allowable_pressure"]
    if allowable is not None:
        result["pressure_utilization"] = 100.0 * inner / allowable
        result["torque_capacity"] = v["torque"] * (allowable / inner) ** 2
        if inner > allowable * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", f"The pressure {inner:.4g} MPa is above the allowable {allowable:g} MPa.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Roller freewheel clutch",
        version="1.0.0",
        summary=(
            "Wedge angle of a one-way clutch with rollers on flats, whether it grips, the force on each roller and the contact "
            "pressure."
        ),
        keywords=(
            "freewheel",
            "one-way clutch",
            "overrunning clutch",
            "roller clutch",
            "wedge angle",
            "超越离合器",
            "单向离合器",
            "滚柱离合器",
            "楔角",
        ),
        inputs=(
            positive("torque", "Torque in the locked direction.", "N*m", "T"),
            positive(
                "service_factor",
                "Factor for shocks.",
                None,
                "K",
                required=False,
                default=1.0,
                default_reason="torque already includes shocks",
            ),
            positive("race_diameter", "Inner diameter of the outer ring.", "mm", "D"),
            positive("roller_diameter", "Diameter of a roller.", "mm", "d"),
            positive("roller_length", "Length of a roller that touches both sides.", "mm", "l"),
            positive("flat_distance", "Distance from the axis to the flat of the inner part.", "mm", "c"),
            Param("rollers", "Number of rollers.", symbol="z", hard_min=1, hard_max=200, whole=True),
            Param(
                "load_share",
                "Part of the rollers that really carries.",
                symbol="ζ",
                default=1.0,
                default_reason="all rollers carry; use less for coarse work",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("friction_coefficient", "Lowest friction coefficient between roller and race.", None, "μ"),
            positive(
                "modulus",
                "Modulus of elasticity.",
                "MPa",
                "E",
                required=False,
                default=206000.0,
                default_reason="steel",
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive("allowable_pressure", "Allowable contact pressure.", "MPa", "p_zul", required=False),
        ),
        outputs=(
            Output("wedge_angle", "Angle between flat and race at the roller.", "deg", "α"),
            Output("largest_wedge_angle", "Largest wedge angle at which the rollers still grip.", "deg", "α_max"),
            Output("friction_needed", "Friction coefficient needed to grip.", "1", "μ_req"),
            Output("normal_force", "Force of a roller square to the race.", "N", "N"),
            Output("flat_pressure", "Hertz pressure between roller and flat, the larger one.", "MPa", "p_c"),
            Output("race_pressure", "Hertz pressure between roller and outer ring.", "MPa", "p_r"),
            Output("pressure_utilization", "Larger pressure over the allowable one.", "percent", "U"),
            Output("torque_capacity", "Torque at which the allowable pressure is reached.", "N*m", "T_zul"),
            Output("ring_pressure", "Roller forces spread over the bore, to check the outer ring.", "MPa", "p_i"),
        ),
        formulas=(
            "cos α = (2·c + d)/(D − d)",
            "α ≤ α_max = 2·arctan μ, μ_req = tan(α/2)",
            "N = 2·K·T/(ζ·z·D·tan(α/2))",
            "p_c = √(N·E/(π·l·d·(1 − ν²))), p_r = p_c·√(1 − d/D)",
            "p_i = ζ·z·N/(π·D·l), T_zul = T·(p_zul/p_c)²",
        ),
        assumptions=(
            "Roller, flat and ring of the same material, stiff ring and flat, and rollers that share the load as given.",
        ),
        limitations=(
            "Under load the ring widens and the wedge angle grows, so leave a margin below the largest angle.",
            "Fatigue from many engagements lowers the allowable pressure.",
        ),
        sources=(WEDGE, HERTZ),
        related=("mechanical/M-1402", "mechanical/M-7109"),
        formula=_formula,
    )
)
