"""mechanical/K-6310 — support loads of a bridge girder erecting machine."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6310"


def _formula(v, ctx):
    span, width = v["support_distance"], v["foot_width"]
    own = v["machine_mass"] * GRAVITY
    loads = [(r["mass"] * GRAVITY * v["load_factor"], r["place"]) for r in v["trolleys"]]
    lifted = sum(f for f, _ in loads)
    load_rear = sum(f * (span - x) for f, x in loads) / span
    load_front = lifted - load_rear
    front = load_front + own * v["machine_center"] / span
    rear = lifted + own - front
    if min(front, rear) <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the machine tips over one of its supports.",
            hint="Move the trolleys or the machine so that both supports carry load.",
        )
    wind = v["wind_force"] * v["wind_height"]
    offset = v["side_offset"]
    turn = lifted * offset + wind
    front_turn = (load_front * offset + wind / 2.0) / width
    rear_turn = (load_rear * offset + wind / 2.0) / width
    result = {
        "front_support": front,
        "rear_support": rear,
        "front_foot": front / 2.0 + front_turn,
        "front_other": front / 2.0 - front_turn,
        "rear_foot": rear / 2.0 + rear_turn,
        "rear_other": rear / 2.0 - rear_turn,
    }
    if turn > 0.0:
        result["side_safety"] = (own + lifted) * width / 2.0 / turn
    if min(result["front_other"], result["rear_other"]) < 0.0:
        ctx.warn("foot_lifts", "One foot lifts off. The machine needs an anchor there, or a wider stand.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bridge girder erecting machine: support loads",
        version="1.0.0",
        summary="Loads on the front and rear support and on each foot of a bridge erecting machine or girder lifter while its trolleys carry a girder, also with the girder set to one side and wind.",
        keywords=(
            "bridge girder erecting machine support reaction",
            "launching gantry placing girder leg load",
            "beam lifter foot load side offset",
            "架桥机 支腿反力 落梁",
            "提梁机 支腿 稳定",
            "架桥机 横移 边梁 倾覆",
        ),
        inputs=(
            positive("support_distance", "Distance between rear and front support.", "m", "L"),
            positive("foot_width", "Distance between the two feet of a support, across the bridge.", "m", "B"),
            positive("machine_mass", "Mass of the machine without trolleys.", "t", "m_m"),
            Param(
                "machine_center",
                "Place of its center of mass, from the rear support to the front.",
                unit="m",
                symbol="x_m",
            ),
            Param(
                "trolleys",
                "Trolleys, each with its own mass and its share of the girder.",
                kind="table",
                min_rows=1,
                max_rows=4,
                fields=(
                    Param("mass", "Mass of trolley and load.", unit="t", symbol="m_i", hard_min=0.0),
                    Param("place", "Place from the rear support to the front.", unit="m", symbol="x_i"),
                ),
            ),
            Param(
                "load_factor",
                "Dynamic factor on the trolleys and the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            optional_zero(
                "side_offset", "Distance of the trolleys from the middle, across the bridge.", "m", "e", "in the middle"
            ),
            optional_zero("wind_force", "Wind force across the bridge on machine and girder.", "kN", "F_w", "no wind"),
            optional_zero("wind_height", "Height of this force above the feet.", "m", "h", "no wind"),
        ),
        outputs=(
            Output("front_support", "Load on the front support.", "kN", "R_f"),
            Output("rear_support", "Load on the rear support.", "kN", "R_r"),
            Output("front_foot", "Load on the more loaded foot in front.", "kN", "R_1"),
            Output("front_other", "Load on the other foot in front.", "kN", "R_2"),
            Output("rear_foot", "Load on the more loaded foot at the rear.", "kN", "R_3"),
            Output("rear_other", "Load on the other foot at the rear.", "kN", "R_4"),
            Output("side_safety", "Safety against tipping to the side.", "1", "ν"),
        ),
        formulas=(
            "P_i = φ·m_i·g, G = m_m·g",
            "R_f = (Σ P_i·x_i + G·x_m)/L, R_r = Σ P_i + G − R_f",
            "T_f = [e·Σ P_i·x_i/L + F_w·h/2]/B, T_r = [e·Σ P_i·(L − x_i)/L + F_w·h/2]/B",
            "R_1 = R_f/2 + T_f, R_2 = R_f/2 − T_f, R_3 = R_r/2 + T_r, R_4 = R_r/2 − T_r",
            "ν = (G + Σ P_i)·B/[2·(e·Σ P_i + F_w·h)]",
        ),
        assumptions=(
            "Only two supports carry load, and the mass of the machine lies in the middle across the bridge.",
            "Each support takes half of the moment from wind.",
            "The wind blows toward the side to which the girder is moved.",
        ),
        limitations=(
            "A machine on three supports needs a check as a continuous beam.",
            "While the machine moves to the next span, use the page for bridge launching girders.",
            "A bridge with a slope across or along moves load to the lower feet.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6309", "mechanical/K-7001", "mechanical/K-6012"),
        formula=_formula,
    )
)
