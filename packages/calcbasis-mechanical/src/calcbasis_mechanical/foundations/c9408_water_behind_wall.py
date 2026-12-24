"""mechanical/C-9408 — Earth and water pressure on a wall with ground water behind it (FHWA)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, not_negative, positive, statics, zero

CALC_ID = "mechanical/C-9408"
SCOPE = "Effective earth pressure plus full water pressure, as in the FHWA manual NHI-06-089, 10.3."
WATER = 9.80665  # kN/m3


def _thrust(points: list[tuple[float, float]]) -> tuple[float, float]:
    """Force and moment about the base of a pressure that is linear between points (height, pressure)."""
    force = moment = 0.0
    for (z1, p1), (z2, p2) in zip(points, points[1:], strict=False):
        tall = z1 - z2
        force += tall * (p1 + p2) / 2.0
        moment += tall * (p1 + p2) / 2.0 * z2 + tall**2 * (2.0 * p1 + p2) / 6.0
    return force, moment


def _formula(v, ctx):
    height, level, front, k = v["wall_height"], v["water_height"], v["front_water_height"], v["earth_factor"]
    if level > height * (1.0 + 1e-9) or front > level * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the water behind the wall must stand between the water in front and the top of the wall.",
            hint="All heights count from the underside of the base.",
        )
    wet, dry = v["saturated_unit_weight"], v["unit_weight"]
    if wet <= WATER:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: saturated soil must weigh more than water.",
            hint="saturated_unit_weight is the total unit weight.",
        )
    slope = 0.0
    if v["seepage"] == "yes":
        slope = (level - front) / (level + v["base_width"] + front)
    top = k * v["surcharge"]
    at_water = top + k * dry * (height - level)
    at_base = at_water + k * (wet - WATER * (1.0 - slope)) * level
    soil, soil_turn = _thrust([(height, top), (level, at_water), (0.0, at_base)])
    heel, toe = WATER * level * (1.0 - slope), WATER * front * (1.0 + slope)
    water, water_turn = heel * level / 2.0, heel * level**2 / 6.0
    total = soil + water
    drained, drained_turn = _thrust([(height, top), (0.0, top + k * dry * height)])
    if total <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing presses on the wall.",
            hint="Give an earth_factor above zero or a water level.",
        )
    return {
        "total_thrust": total,
        "thrust_height": (soil_turn + water_turn) / total,
        "earth_thrust": soil,
        "water_thrust": water,
        "front_thrust": toe * front / 2.0,
        "base_uplift": v["base_width"] * (heel + toe) / 2.0,
        "heel_pressure": heel,
        "toe_pressure": toe,
        "earth_pressure_at_water": at_water,
        "earth_pressure_at_base": at_base,
        "head_loss": slope,
        "drained_thrust": drained,
        **(
            {"thrust_ratio": total / drained, "moment_ratio": (soil_turn + water_turn) / drained_turn}
            if drained > 0.0
            else {}
        ),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Earth and water pressure on a wall with ground water behind it (FHWA)",
        version="1.0.0",
        summary="Lateral thrust of soil and water on a retaining wall when the drains fail, with still water or with water that seeps below the wall, the uplift below the base, and the thrust with working drains for comparison.",
        keywords=(
            "undrained backfill water pressure",
            "retaining wall water pressure",
            "挡墙排水孔堵了",
            "drain is blocked behind the wall",
            "墙后水压力",
            "retaining wall",
            "water pressure",
            "hydrostatic pressure",
            "drainage",
            "weep holes",
            "blocked drain",
            "seepage",
            "uplift below base",
            "submerged soil",
            "挡土墙",
            "墙后排水",
            "水压力",
            "泄水孔",
            "排水失效",
            "渗流",
            "水土分算",
            "扬压力",
            "FHWA",
        ),
        inputs=(
            positive(
                "wall_height", "Height of the wall from the underside of the base to the ground behind it.", "m", "H"
            ),
            not_negative(
                "water_height", "Height of the water behind the wall above the underside of the base.", "m", "h_w"
            ),
            zero(
                "front_water_height",
                "Height of the water in front of the wall above the underside of the base.",
                "m",
                "h_f",
                "dry in front",
            ),
            Param(
                "earth_factor",
                "Earth pressure factor, active or at rest (C-9401, C-9404).",
                unit="1",
                symbol="K",
                hard_min=0.0,
                hard_max=2.0,
            ),
            positive("unit_weight", "Unit weight of the soil above the water.", "kN/m**3", "γ"),
            positive("saturated_unit_weight", "Total unit weight of the soil below the water.", "kN/m**3", "γ_s"),
            zero("surcharge", "Even load on the ground behind the wall.", "kPa", "q", "no load on the ground"),
            positive("base_width", "Width of the base of the wall.", "m", "B"),
            Param(
                "seepage",
                "Does the water seep below the wall to the front? The loss of head is then taken as even along the wall and the base.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="still water gives the larger thrust",
            ),
        ),
        outputs=(
            Output("total_thrust", "Thrust of soil and water on one metre of wall.", "kN/m", "E"),
            Output("thrust_height", "Height of this thrust above the base.", "m", "z_E"),
            Output("earth_thrust", "Thrust of the soil.", "kN/m", "E_a"),
            Output("water_thrust", "Thrust of the water behind the wall.", "kN/m", "E_w"),
            Output("front_thrust", "Thrust of the water in front.", "kN/m", "E_f"),
            Output("base_uplift", "Uplift of the water below the base.", "kN/m", "U"),
            Output("heel_pressure", "Water pressure at the heel.", "kPa", "u_1"),
            Output("toe_pressure", "Water pressure at the toe.", "kPa", "u_2"),
            Output("earth_pressure_at_water", "Earth pressure at the water level.", "kPa", "p_1"),
            Output("earth_pressure_at_base", "Earth pressure at the base.", "kPa", "p_2"),
            Output("head_loss", "Loss of head per metre of the path of the water.", "1", "i"),
            Output("drained_thrust", "Thrust with working drains.", "kN/m", "E_d"),
            Output("thrust_ratio", "Thrust over the drained thrust.", "1", "r_E"),
            Output("moment_ratio", "Moment about the base over the drained one.", "1", "r_M"),
        ),
        formulas=(
            "p_1 = K·(q + γ·(H − h_w)), p_2 = p_1 + K·(γ_s − γ_w·(1 − i))·h_w",
            "u_1 = γ_w·h_w·(1 − i), u_2 = γ_w·h_f·(1 + i)",
            "i = (h_w − h_f)/(h_w + B + h_f) with seepage, otherwise 0",
            "E = E_a + E_w, E_w = u_1·h_w/2",
            "U = B·(u_1 + u_2)/2",
            "E_d = K·(q·H + γ·H²/2)",
        ),
        assumptions=(
            "The factor for water is 1, for soil K on the effective stress.",
            "With seepage the head falls evenly along the back of the wall, the base and the front.",
            "The back of the wall is upright and the thrust is level.",
        ),
        limitations=(
            SCOPE,
            "The manual wants the largest difference in water level that can occur. Drains need care for the whole life of the wall.",
            "A flow net gives a better picture of the seepage than the even loss of head.",
            "Weep holes are 40 to 75 mm wide and mostly less than 3 m apart; a filter must keep the soil back (10.5.8.2).",
            "Rain that seeps into a clayey backfill can press on the wall above the ground water. Frost can add ice pressure.",
        ),
        sources=(
            fhwa_soils("10.3, Figure 10-12 and Example 10-1", "Water pressure added to the effective earth pressure."),
            fhwa_soils("10.5.8", "Drains behind walls."),
            statics,
        ),
        related=(
            "mechanical/C-9401",
            "mechanical/C-9404",
            "mechanical/C-9406",
            "mechanical/C-2412",
        ),
        formula=_formula,
    )
)
