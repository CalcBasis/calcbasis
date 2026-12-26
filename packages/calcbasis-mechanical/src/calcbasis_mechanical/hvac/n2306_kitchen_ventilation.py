"""mechanical/N-2306 — exhaust and make-up air of a kitchen."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MEASURES_KITCHEN, missing

CALC_ID = "mechanical/N-2306"


def _formula(v, ctx):
    rise = v["exhaust_temperature"] - v["supply_temperature"]
    heat = v["equipment_heat"] + v["people_heat"] + v["lighting_heat"] + v["envelope_heat"]
    out = {"heat": heat, "rise": rise}
    ways = []
    if rise > 0.0 and heat > 0.0:
        out["balance_exhaust"] = 3600.0 * heat / (v["air_density"] * v["air_heat"] * rise)
        ways.append(out["balance_exhaust"])
    elif heat > 0.0:
        ctx.warn(
            "no_rise", "The air does not warm up, so the heat balance gives no exhaust. Only the other ways count."
        )
    if v["hood_perimeter"] is not None or v["hood_height"] is not None:
        if v["hood_perimeter"] is None or v["hood_height"] is None:
            raise missing(CALC_ID, "the hood is not described.", "Give hood_perimeter and hood_height together.")
        out["hood_formula"] = 1000.0 * v["hood_perimeter"] * v["hood_height"]
        if v["hood_height"] > 1.0:
            ctx.warn("hood_high", "The hood stands more than 1.0 m over the range, which clause 4.2.3 does not allow.")
    if v["hood_opening"] is not None:
        out["hood_velocity"] = 3600.0 * v["hood_opening"] * v["face_velocity"]
    hood = [out[k] for k in ("hood_formula", "hood_velocity") if k in out]
    if hood:
        out["hood_exhaust"] = max(hood)
        ways.append(out["hood_exhaust"])
    if v["volume"] is not None and v["air_change_rate"] is not None:
        out["estimate"] = v["air_change_rate"] * v["volume"]
        ways.append(out["estimate"])
    if not ways:
        raise missing(
            CALC_ID,
            "no way of working out the exhaust was given.",
            "Give the heat with a rise, a hood, or the volume with the air changes.",
        )
    exhaust = max(ways)
    out["exhaust"] = exhaust
    out["makeup"] = v["makeup_share"] * exhaust
    out["shortfall"] = exhaust - out["makeup"]
    if v["volume"] is not None:
        out["air_changes"] = exhaust / v["volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Kitchen: heat of the equipment, exhaust of the hoods and make-up air",
        version="1.0.0",
        summary=(
            "Exhaust a commercial kitchen needs, by the heat balance with the exhaust temperature of the "
            "technical measures, by the hoods over the ranges and by air changes, with the make-up air and the "
            "balance of the room."
        ),
        keywords=(
            "kitchen exhaust air",
            "kitchen hood air flow",
            "make-up air of a kitchen",
            "kitchen heat balance",
            "air changes of a kitchen",
            "commercial kitchen ventilation",
            "厨房排风量",
            "排风罩",
            "厨房补风",
            "厨房热平衡",
            "厨房换气次数",
            "油烟罩",
        ),
        inputs=(
            Param(
                "equipment_heat",
                "Sensible heat the cooking equipment gives off, from the kitchen trade.",
                unit="kW",
                symbol="Q_1",
                hard_min=0.0,
            ),
            Param(
                "people_heat",
                "Sensible heat of the people at work.",
                unit="kW",
                symbol="Q_2",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "lighting_heat",
                "Heat of the lights.",
                unit="kW",
                symbol="Q_3",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "envelope_heat",
                "Heat that comes in through the envelope.",
                unit="kW",
                symbol="Q_4",
                hard_min=0.0,
                default=0.0,
                default_reason="an inner kitchen",
            ),
            Param(
                "exhaust_temperature",
                "Temperature of the air that leaves. Clause 4.2.5 takes 15 °C in winter and 35 °C in summer.",
                unit="degC",
                symbol="t_p",
                hard_min=5.0,
                hard_max=60.0,
                default=35.0,
                default_reason="the summer value of clause 4.2.5",
            ),
            Param(
                "supply_temperature",
                "Temperature of the air that comes in.",
                unit="degC",
                symbol="t_s",
                hard_min=-20.0,
                hard_max=45.0,
            ),
            Param(
                "air_density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ_a",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "air_heat",
                "Specific heat of the moist air.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.3,
                default=1.02,
                default_reason="moist air at the usual indoor humidity",
            ),
            Param(
                "hood_perimeter",
                "Free perimeter of the hoods over the ranges, without the sides that stand against a wall.",
                unit="m",
                symbol="P",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "hood_height",
                "Height of the lower edge of the hood over the surface of the range. Clause 4.2.3 keeps it at 1.0 m at most.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "hood_opening",
                "Area of the opening of the hoods, for the face velocity.",
                unit="m**2",
                symbol="A_h",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "face_velocity",
                "Face velocity at the opening of the hood. Clause 4.2.3 asks for 0.5 m/s at least.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=0.5,
                default_reason="the least value of clause 4.2.3",
            ),
            Param(
                "volume",
                "Volume of the kitchen, for the estimate by air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "air_change_rate",
                "Air changes an hour for the estimate: 40 to 60 for a Chinese kitchen, 30 to 40 for a western one, 25 to 35 for a staff canteen.",
                unit="1/h",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "makeup_share",
                "Make-up air over the exhaust. Clause 4.2.7 asks for 0.8 to 0.9, so that the kitchen stays a little below the rooms around it.",
                symbol="f",
                hard_min=0.5,
                hard_max=1.0,
                default=0.85,
                default_reason="the middle of the 80 to 90 % of clause 4.2.7",
            ),
        ),
        outputs=(
            Output("heat", "Sensible heat of the kitchen in all.", "kW", "Q"),
            Output("balance_exhaust", "Exhaust from the heat balance.", "m**3/h", "L_b"),
            Output("hood_formula", "Exhaust of the hoods by the formula of clause 4.2.3.", "m**3/h", "L_h"),
            Output("hood_velocity", "Exhaust of the hoods by the face velocity.", "m**3/h", "L_v"),
            Output("hood_exhaust", "Exhaust of the hoods: the larger of the two.", "m**3/h", "L_c"),
            Output("estimate", "Exhaust from the air changes.", "m**3/h", "L_n"),
            Output("exhaust", "Exhaust to design for: the largest of the ways that were given.", "m**3/h", "L"),
            Output("makeup", "Make-up air that is blown in.", "m**3/h", "L_m"),
            Output(
                "shortfall",
                "Air that comes in from the rooms around, the exhaust less the make-up air.",
                "m**3/h",
                "L_r",
            ),
            Output("air_changes", "Air changes an hour that the exhaust makes.", "1/h", "n_r"),
            Output("rise", "Temperature rise of the air through the kitchen.", "delta_degC", "Δt"),
        ),
        formulas=(
            "Q = Q_1 + Q_2 + Q_3 + Q_4",
            "L_b = 3600·Q/(ρ·c_p·(t_p − t_s))",
            "L_h = 1000·P·H",
            "L_v = 3600·A_h·v",
            "L_n = n·V",
            "L = max(L_b, L_c, L_n), L_m = f·L",
        ),
        assumptions=(
            (
                "The whole heat of the kitchen is sensible and is carried off by the air. The steam of the cooking is "
                "not in the balance."
            ),
            "The air that leaves is at the exhaust temperature of the clause, evenly over the kitchen.",
            "The make-up air comes in at the supply temperature.",
        ),
        limitations=(
            (
                "The heat of the equipment should come from the kitchen trade. A nameplate is far above what a range "
                "really gives off while it cooks."
            ),
            (
                "The exhaust of the hood is the least that it needs. A range that smokes heavily, a draught across "
                "the kitchen or a hood that is too high needs more."
            ),
            (
                "The air changes are only an estimate for when the heat is not known, and they hold for the kitchens "
                "of larger hotels and restaurants."
            ),
            (
                "The latent part is not worked out. Where much steam is made, the equipment belongs in a room of its "
                "own with a hood over it, as clause 4.2.2 says."
            ),
        ),
        sources=(MEASURES_KITCHEN,),
        related=(
            "mechanical/N-3001",
            "mechanical/N-3004",
            "mechanical/N-2110",
            "mechanical/N-1201",
            "mechanical/N-3112",
        ),
        formula=_formula,
    )
)
