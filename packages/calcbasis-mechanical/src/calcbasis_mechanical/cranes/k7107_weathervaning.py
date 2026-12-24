"""mechanical/K-7107 — free slewing of a tower crane in the wind."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, positive

CALC_ID = "mechanical/K-7107"


def _formula(v, ctx):
    front = sum(r["wind_area"] * r["distance"] for r in v["parts"] if r["distance"] > 0.0)
    back = -sum(r["wind_area"] * r["distance"] for r in v["parts"] if r["distance"] < 0.0)
    if front <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there is no wind area on the jib side.",
            hint="Distances on the jib side are positive, those on the counter jib side negative.",
        )
    rest = front - back
    result = {"jib_side": front, "counter_side": back, "surplus": rest}
    if back > 0.0:
        result["ratio"] = front / back
    full = v["wind_pressure"] * rest / 1000.0  # kN·m
    result["turning_moment"] = full
    drag = v["friction_torque"]
    if rest <= 0.0:
        ctx.warn("turns_wrong_way", "The counter jib side catches more wind. The jib would turn into the wind.")
    elif drag >= full:
        ctx.warn("does_not_turn", "The friction is larger than the wind moment. The crane stays across the wind.")
    else:
        result["start_angle"] = math.degrees(math.asin(math.sqrt(drag / full)))
    if rest > 0.0:
        result["start_pressure"] = drag * 1000.0 / rest
        need = v["check_angle"]
        result["check_pressure"] = drag * 1000.0 / rest / math.sin(math.radians(need)) ** 2
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane turning with the wind",
        version="1.0.0",
        summary="Checks if a tower crane that is out of service turns its jib away from the wind by itself, from the wind areas on both sides and the friction of the slewing ring.",
        keywords=(
            "tower crane weathervane",
            "crane out of service free slewing",
            "slewing brake release wind",
            "jib turns with the wind",
            "塔吊 非工作状态 回转 顺风",
            "塔式起重机 风标效应",
            "起重臂 随风转动 回转制动 松开",
        ),
        inputs=(
            Param(
                "parts",
                "Parts of the rotating top with their wind areas, seen from the side.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param(
                        "wind_area",
                        "Area times wind force coefficient. Signs on the jib count too.",
                        unit="m**2",
                        symbol="A_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "distance",
                        "Its center from the slewing axis. Negative on the counter jib side.",
                        unit="m",
                        symbol="x_i",
                    ),
                ),
            ),
            positive("wind_pressure", "Wind pressure.", "Pa", "q"),
            positive("friction_torque", "Friction torque of the slewing ring and the released drive.", "kN*m", "T_r"),
            Param(
                "check_angle",
                "Angle between jib and wind for the needed pressure below.",
                unit="deg",
                symbol="θ_c",
                default=15.0,
                default_reason="own choice, a small angle",
                hard_min=1.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("jib_side", "Wind area moment of the jib side.", "m**3", "S_j"),
            Output("counter_side", "Wind area moment of the counter jib side.", "m**3", "S_c"),
            Output("surplus", "Surplus of the jib side.", "m**3", "ΔS"),
            Output("ratio", "Jib side over counter jib side.", "1", "k"),
            Output("turning_moment", "Turning moment with the wind across the jib.", "kN*m", "M_q"),
            Output("start_angle", "Smallest angle between jib and wind at which the crane still turns.", "deg", "θ_0"),
            Output("start_pressure", "Pressure that starts to turn the crane from across the wind.", "Pa", "q_0"),
            Output("check_pressure", "Pressure that still turns it at the chosen angle.", "Pa", "q_c"),
        ),
        formulas=(
            "S_j = Σ A_i·x_i for x_i > 0, S_c = −Σ A_i·x_i for x_i < 0",
            "ΔS = S_j − S_c, k = S_j/S_c",
            "M_q = q·ΔS, M(θ) = M_q·sin² θ",
            "sin θ_0 = √(T_r/M_q)",
            "q_0 = T_r/ΔS, q_c = T_r/(ΔS·sin² θ_c)",
        ),
        assumptions=(
            "The wind force across the jib grows with the square of the sine of the angle between jib and wind.",
            "The wind is even over the whole jib, and the slewing brake is released.",
        ),
        limitations=(
            "Buildings, slopes and other cranes nearby change the wind. The jib can then turn round and round or stay across the wind.",
            "Signs and banners on the counter jib are dangerous, because they lower the surplus. Ask the maker first.",
            "Codes and the manual of the maker give their own rules for wind areas and for the release of the brake.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-1401",
            "mechanical/K-1402",
            "mechanical/K-5001",
            "mechanical/K-7002",
            "mechanical/K-5108",
        ),
        formula=_formula,
    )
)
