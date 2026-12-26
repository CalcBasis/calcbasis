"""mechanical/N-3111 — air shower over a work place."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_50019_SPOT_COOLING

CALC_ID = "mechanical/N-3111"


def _formula(v, ctx):
    distance, spread = v["distance"], v["spread"]
    diameter = v["outlet_diameter"]
    if diameter is not None:
        width = 6.8 * (spread * distance + 0.145 * diameter)
        area = math.pi * diameter**2 / 4.0
    else:
        if v["outlet_width"] is None or v["outlet_length"] is None:
            raise CalcError(
                "out_of_scope",
                "Either the diameter of a round outlet or both sides of a rectangular one is needed.",
                hint="Give outlet_diameter, or both outlet_width and outlet_length.",
            )
        area = v["outlet_width"] * v["outlet_length"]
        width = 6.8 * (spread * distance + 0.164 * math.sqrt(area))
        diameter = math.sqrt(4.0 * area / math.pi)
    factor = spread * distance / diameter + 0.145
    velocity = v["work_velocity"] / v["velocity_decay"] * factor
    out = {
        "jet_width": width,
        "outlet_velocity": velocity,
        "outlet_area": area,
        "outlet_flow": 3600.0 * area * velocity,
        "equivalent_diameter": diameter,
        "spread_ratio": width / diameter,
    }
    if diameter < 0.2 * distance or diameter > 0.3 * distance:
        ctx.warn(
            "diameter_outside_range",
            "The annex wants the outlet to be 20 % to 30 % of the distance to the work place across, which this "
            "outlet is not.",
        )
    room, work = v["indoor_temperature"], v["work_temperature"]
    if room is not None and work is not None:
        out["outlet_temperature"] = room - (room - work) / v["temperature_decay"] * factor
        if room <= work:
            ctx.warn(
                "no_cooling_needed",
                "The work place is to be no colder than the room, so the stream does not have to be cooled.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Air shower over a work place: the width of the stream, the velocity and the temperature at the "
            "outlet (GB 50019 annex J)"
        ),
        version="1.0.0",
        summary=(
            "Air shower over a work place, after annex J of GB 50019: the stream widens as it travels, so the "
            "outlet has to blow faster and, in summer, colder than the work place is meant to feel, and the annex "
            "gives the width of the stream where it arrives, the velocity and the temperature the outlet needs "
            "and the flow that goes with them."
        ),
        keywords=(
            "air shower",
            "spot cooling of a work place",
            "free jet spreading",
            "outlet velocity of a spot cooler",
            "jet temperature",
            "空气淋浴",
            "岗位送风",
            "射流扩散",
            "送风口风速",
            "局部送风",
        ),
        inputs=(
            Param(
                "distance",
                "Distance from the outlet to the work place.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
            Param(
                "spread",
                "Spreading coefficient a of the outlet. The annex gives 0.076 for a round outlet and 0.087 for a swirl one.",
                unit="1",
                symbol="a",
                hard_min=0.01,
                hard_max=0.3,
                default=0.076,
                default_reason="a round outlet",
            ),
            Param(
                "outlet_diameter",
                "Diameter of a round outlet. Leave it out and give the two sides below for a rectangular one.",
                unit="m",
                symbol="d_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
                required=False,
            ),
            Param(
                "outlet_width",
                "One side of a rectangular outlet.",
                unit="m",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
                required=False,
            ),
            Param(
                "outlet_length",
                "The other side of it.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
                required=False,
            ),
            Param(
                "work_velocity",
                "Velocity the air is to have at the work place.",
                unit="m/s",
                symbol="v_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param(
                "velocity_decay",
                "Coefficient b of figure J.0.2, read off against the width of the work place divided by the width of the stream. The figure runs from about 0.485 where the work place is narrow to about 0.10 where it fills the stream.",
                unit="1",
                symbol="b",
                hard_min=0.05,
                hard_max=0.6,
                default=0.485,
                default_reason="the left end of figure J.0.2, a narrow work place",
            ),
            Param(
                "indoor_temperature",
                "Temperature of the air of the room away from the stream.",
                unit="degC",
                symbol="t_n",
                hard_min=0.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "work_temperature",
                "Temperature the air is to have at the work place.",
                unit="degC",
                symbol="t_g",
                hard_min=-10.0,
                hard_max=45.0,
                required=False,
            ),
            Param(
                "temperature_decay",
                "Coefficient c of figure J.0.2 for the temperature, read off the same way. The figure runs from about 0.35 to about 0.23.",
                unit="1",
                symbol="c",
                hard_min=0.1,
                hard_max=0.6,
                default=0.35,
                default_reason="the left end of figure J.0.2",
            ),
        ),
        outputs=(
            Output("jet_width", "Width the stream has where it reaches the work place.", "m", "d_s"),
            Output("outlet_velocity", "Velocity the outlet has to blow with.", "m/s", "v_0"),
            Output("outlet_flow", "Air the outlet has to send.", "m**3/h", "L"),
            Output("outlet_area", "Free area of the outlet.", "m**2", "F_0"),
            Output("outlet_temperature", "Temperature the air has to leave the outlet with.", "degC", "t_0"),
            Output("equivalent_diameter", "Diameter the calculation worked with for the outlet.", "m", "d_e"),
            Output("spread_ratio", "Width of the stream divided by the diameter of the outlet.", "1", "r"),
        ),
        formulas=(
            "d_s = 6.8·(a·s + 0.145·d_0) for a round outlet",
            "d_s = 6.8·(a·s + 0.164·√(A·B)) for a rectangular one",
            "v_0 = (v_g/b)·(a·s/d_0 + 0.145)",
            "t_0 = t_n − ((t_n − t_g)/c)·(a·s/d_0 + 0.145)",
            "L = 3600·F_0·v_0",
        ),
        assumptions=(
            "The stream is free, with nothing in its way between the outlet and the work place.",
            (
                "The room around the stream is at the temperature given, so the stream mixes with air of that "
                "temperature all along."
            ),
            (
                "The coefficients b and c are read off figure J.0.2 against the width of the work place over the "
                "width of the stream."
            ),
        ),
        limitations=(
            (
                "Annex J is for an air shower blown straight at a work place in a hot workshop. A stream that has to "
                "turn, or that meets a draught, does not follow it."
            ),
            (
                "The annex wants the diameter of the outlet to be 20 % to 30 % of the distance to the work place. "
                "Outside that the formulas are being pushed beyond what they were fitted to."
            ),
            (
                "Figure J.0.2 is a curve, so the two coefficients have to be read off it and handed in. The standard "
                "prints no formula for them."
            ),
            (
                "The temperature at the outlet can come out below what the plant can reach or below what the people "
                "at the work place can bear, which the annex does not check."
            ),
        ),
        sources=(GB_50019_SPOT_COOLING,),
        related=(
            "mechanical/N-3007",
            "mechanical/N-3008",
            "mechanical/N-6102",
            "mechanical/N-6001",
        ),
        formula=_formula,
    )
)
