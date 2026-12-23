"""mechanical/G-7639 — thermal movement and guide direction of a bridge bearing, by geometry after the FHWA superstructure manual 6.3.3.3.7."""

from __future__ import annotations

from math import atan2, degrees, hypot

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7639"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    along, across = v["distance_along"], v["distance_across"]
    ray = hypot(along, across)
    if ray == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bearing lies at the fixed point. No result is returned.",
            hint="Enter its distance from the fixed point.",
        )
    strain = v["expansion_coefficient"] * 1.0e-6
    rise = strain * v["temperature_rise"] * ray * 1000.0
    fall = strain * v["temperature_fall"] * ray * 1000.0
    larger = max(rise, fall)
    out = {
        "expansion": rise,
        "contraction": fall,
        "total_movement": rise + fall,
        "guide_angle": degrees(atan2(abs(across), abs(along))),
        "movement_along": larger * abs(along) / ray,
        "movement_across": larger * abs(across) / ray,
        "distance": ray,
    }
    if v["clearance"] is not None and out["movement_across"] > v["clearance"]:
        ctx.warn(
            "binding",
            "The movement across the girders is above the play of a guide along the girders: it would bind.",
        )
    if v["vertical_load"] is not None:
        out["friction_force"] = v["friction_coefficient"] * v["vertical_load"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal movement and guide direction of a bridge bearing (wide, skewed or curved bridge)",
        version="1.0.0",
        summary="Movement of a bridge bearing when the structure warms up or cools down, its parts along and across the girders, the direction of a guide that does not bind, and the friction force on the pier.",
        keywords=(
            "bridge bearing thermal movement direction",
            "guided bearing orientation toward fixed point",
            "skewed curved bridge thermal expansion bearing",
            "sliding bearing friction force on pier",
            "桥梁支座 温度位移 方向",
            "斜桥 弯桥 支座 导向 固定点",
            "活动支座 摩擦力 桥墩",
        ),
        inputs=(
            Param("distance_along", "Distance from the fixed point along the girders.", unit="m", symbol="x"),
            Param("distance_across", "Distance from the fixed point across the girders.", unit="m", symbol="y"),
            Param(
                "temperature_rise",
                "Rise of the temperature above the setting temperature.",
                unit="delta_degC",
                symbol="ΔT_1",
                hard_min=0.0,
            ),
            Param(
                "temperature_fall",
                "Fall of the temperature below the setting temperature.",
                unit="delta_degC",
                symbol="ΔT_2",
                hard_min=0.0,
            ),
            Param(
                "expansion_coefficient",
                "Coefficient of thermal expansion in millionths for each kelvin.",
                unit="1",
                symbol="α_6",
                default=11.7,
                default_reason="Steel, 6.5 millionths for each °F.",
                **_POS,
            ),
            Param(
                "clearance",
                "Play of a guide that runs along the girders.",
                unit="mm",
                symbol="c_g",
                required=False,
                hard_min=0.0,
            ),
            Param("vertical_load", "Vertical load on the bearing.", unit="kN", symbol="N", required=False, **_POS),
            Param(
                "friction_coefficient",
                "Coefficient of friction of the sliding surface.",
                unit="1",
                symbol="μ",
                default=0.1,
                default_reason="Value that the manual uses as an example.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("expansion", "Movement away from the fixed point when it warms up.", "mm", "Δ_1"),
            Output("contraction", "Movement toward the fixed point when it cools down.", "mm", "Δ_2"),
            Output("total_movement", "Full travel of the bearing.", "mm", "Δ_t"),
            Output("guide_angle", "Angle between the girders and a guide that points to the fixed point.", "deg", "β"),
            Output("movement_along", "Larger movement, part along the girders.", "mm", "Δ_x"),
            Output("movement_across", "Larger movement, part across the girders.", "mm", "Δ_y"),
            Output("friction_force", "Friction force on the pier.", "kN", "H_μ"),
            Output("distance", "Distance from the fixed point.", "m", "L_r", intermediate=True),
        ),
        formulas=(
            "L_r = √(x² + y²), β = arctan(|y|/|x|)",
            "Δ_1 = α·ΔT_1·L_r, Δ_2 = α·ΔT_2·L_r",
            "Δ_t = Δ_1 + Δ_2",
            "Δ_x = max(Δ_1, Δ_2)·|x|/L_r, Δ_y = max(Δ_1, Δ_2)·|y|/L_r",
            "H_μ = μ·N",
        ),
        assumptions=(
            "The whole superstructure has one temperature and one coefficient of expansion.",
            "Nothing but the fixed point holds the structure.",
        ),
        limitations=(
            "The temperature range comes from the bridge code or the site.",
            "Fixed bearings that do not lie on one point, or guides in other directions, give thermal forces. These need a model.",
            "Shrinkage, creep, the give of the piers and load factors are not included.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "6.3.3.3.7 (pages 6.137 to 6.146)",
                "The example gives 0.74 in for 136 ft and 0.56 in for 102 ft at 70 °F.",
            ),
        ),
        related=(
            "mechanical/G-7628",
            "mechanical/G-7633",
        ),
        formula=_formula,
    )
)
