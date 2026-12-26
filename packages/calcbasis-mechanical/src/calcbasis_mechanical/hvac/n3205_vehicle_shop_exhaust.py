"""mechanical/N-3205 — exhaust of a vehicle maintenance shop."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import UFC_3_410_01

CALC_ID = "mechanical/N-3205"


def _formula(v, ctx):
    area = v["shop_area"]
    standby = 13.716 * area
    alarm = 27.432 * area
    vehicle = v["exhaust_inlets"] * v["inlet_flow"]
    volume = area * 4.5
    out = {
        "standby_exhaust": standby,
        "alarm_exhaust": alarm,
        "vehicle_exhaust": vehicle,
        "standby_total": standby + vehicle,
        "alarm_total": alarm + vehicle,
        "standby_changes": standby / volume,
        "alarm_changes": alarm / volume,
    }
    bays = v["repair_bays"]
    if bays is not None:
        out["detectors"] = float(math.ceil(bays / 8.0))
    if vehicle > 0.0:
        duct = vehicle / (3600.0 * v["transport_velocity"])
        out["duct_area"] = duct
        out["duct_diameter"] = 2000.0 * math.sqrt(duct / math.pi)
    hood = v["kitchen_hood_exhaust"]
    if hood is not None:
        out["kitchen_make_up"] = hood
    supply = v["kitchen_supply"]
    if supply is not None:
        out["recirculation_limit"] = 0.75 * supply
    dishwashing = v["dishwashing_exhaust"]
    if dishwashing is not None:
        out["ceiling_exhaust"] = 0.25 * dishwashing
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Exhaust of a vehicle maintenance area and make up air of a kitchen (UFC 3-410-01)",
        version="1.0.0",
        summary=(
            "Exhaust of a vehicle maintenance area after clause 2-5.13 of UFC 3-410-01: the standby stage of 0.75 "
            "cfm for every square foot while the building is in use and the alarm stage of 1.50 that carbon "
            "monoxide or nitrogen dioxide switches on, the air each vehicle exhaust inlet takes beside that, the "
            "detectors that are needed, and the duct that carries the vehicle exhaust at the velocity the code "
            "sets; with the make up air of a kitchen hood and the share of the kitchen air that may be "
            "recirculated under clause 2-5.12."
        ),
        keywords=(
            "vehicle maintenance shop exhaust",
            "two stage exhaust",
            "carbon monoxide detector",
            "vehicle exhaust inlet",
            "kitchen make up air",
            "车辆维修车间排风",
            "两级排风",
            "一氧化碳探测器",
            "汽车尾气排风",
            "厨房补风",
        ),
        inputs=(
            Param(
                "shop_area",
                "Floor area of the vehicle maintenance area.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "repair_bays",
                "Repair bays in that area, for the detectors. Leave it out not to work them out.",
                symbol="n_b",
                hard_min=0.0,
                hard_max=500.0,
                whole=True,
                required=False,
            ),
            Param(
                "exhaust_inlets",
                "Vehicle exhaust inlets that run at the same time.",
                symbol="n_e",
                hard_min=0.0,
                hard_max=100.0,
                whole=True,
                default=0.0,
                default_reason="no vehicle exhaust inlet",
            ),
            Param(
                "inlet_flow",
                "Air one vehicle exhaust inlet takes. The code sets 1400 cfm, which is 2378 m³/h, unless the owner asks for another figure.",
                unit="m**3/h",
                symbol="q_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20000.0,
                default=2378.0,
                default_reason="the 1400 cfm of the code",
            ),
            Param(
                "transport_velocity",
                "Velocity the vehicle exhaust duct is sized for. The code sets 3000 to 4500 fpm, which is 15 to 23 m/s.",
                unit="m/s",
                symbol="v_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=40.0,
                default=15.0,
                default_reason="the lower end of the range of the code",
            ),
            Param(
                "kitchen_hood_exhaust",
                "Air the kitchen hoods take. Leave it out to work the shop out alone.",
                unit="m**3/h",
                symbol="q_h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
                required=False,
            ),
            Param(
                "kitchen_supply",
                "Air the kitchen air conditioning handles, apart from the hoods, to report how much of it may be recirculated.",
                unit="m**3/h",
                symbol="q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
                required=False,
            ),
            Param(
                "dishwashing_exhaust",
                "Air the dishwashing area takes, to report the part of it that comes from ceiling level.",
                unit="m**3/h",
                symbol="q_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
                required=False,
            ),
        ),
        outputs=(
            Output("standby_exhaust", "Exhaust of the first stage, while the building is in use.", "m**3/h", "Q_1"),
            Output("alarm_exhaust", "Exhaust of the second stage, which the detectors switch on.", "m**3/h", "Q_2"),
            Output("vehicle_exhaust", "Air the vehicle exhaust inlets take.", "m**3/h", "Q_v"),
            Output("standby_total", "Air the shop takes in the first stage in all.", "m**3/h", "Q_t1"),
            Output("alarm_total", "Air the shop takes in the second stage in all.", "m**3/h", "Q_t2"),
            Output(
                "standby_changes",
                "The first stage in air changes an hour, with the shop read as 4.5 m high.",
                "1/h",
                "N_1",
            ),
            Output("alarm_changes", "The second stage in air changes an hour.", "1/h", "N_2"),
            Output(
                "detectors",
                (
                    "Pairs of carbon monoxide and nitrogen dioxide detectors that are needed: one for every eight repair "
                    "bays."
                ),
                "1",
                "n_d",
            ),
            Output("duct_area", "Area of the duct that carries the vehicle exhaust.", "m**2", "A_d"),
            Output("duct_diameter", "Diameter of one round duct of that area.", "mm", "d"),
            Output("kitchen_make_up", "Make up air of the kitchen hoods.", "m**3/h", "Q_m"),
            Output("recirculation_limit", "The most of the kitchen air that may go round again.", "m**3/h", "Q_r"),
            Output(
                "ceiling_exhaust", "The part of the dishwashing air that is taken at ceiling level.", "m**3/h", "Q_c"
            ),
        ),
        formulas=(
            "Q_1 = 0.75 cfm/ft²·A = 13.72 m³/(h·m²)·A",
            "Q_2 = 1.50 cfm/ft²·A = 27.43 m³/(h·m²)·A",
            "Q_v = n_e·q_e, n_d = ⌈n_b/8⌉",
            "A_d = Q_v/(3600·v_t), Q_r = 0.75·q_s, Q_c = 0.25·q_d",
        ),
        assumptions=(
            (
                "The two stages of exhaust are for the whole maintenance area and do not count the air the vehicle "
                "exhaust inlets take, as the code says."
            ),
            ("The make up air of a kitchen hood equals the air the hood takes, tempered to within 5.5 K of the room."),
            "All the vehicle exhaust inlets that are counted run at the same time.",
        ),
        limitations=(
            (
                "The code is for buildings of the United States Department of Defense. A civil garage follows its own "
                "code, and the rates there are usually set as air changes or by the carbon monoxide that is allowed."
            ),
            (
                "The owner or the using service may set another figure than 1400 cfm for a vehicle exhaust inlet, and "
                "the code allows two lines to be joined for a vehicle that needs more."
            ),
            (
                "The vehicle exhaust is hot, up to 480 °C, and may carry fuel vapour. Its duct must not join any "
                "other exhaust, and the fan has to be non sparking. This works the size out, not the material."
            ),
            (
                "The kitchen rules of clause 2-5.12 are mostly rules, not numbers. Only the three that carry a number "
                "are worked out here."
            ),
        ),
        sources=(UFC_3_410_01,),
        related=(
            "mechanical/N-3010",
            "mechanical/N-3201",
            "mechanical/N-3206",
            "mechanical/N-3208",
        ),
        formula=_formula,
    )
)
