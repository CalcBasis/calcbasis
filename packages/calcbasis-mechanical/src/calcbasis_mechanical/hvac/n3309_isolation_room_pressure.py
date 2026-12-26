"""mechanical/N-3309 — air of a negative pressure isolation room."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-3309"


def _formula(v, ctx):
    density = 353.0 / (v["indoor_temperature"] + 273.15)
    exhaust = v["air_changes"] * v["volume"]
    offset = (
        3600.0
        * v["discharge_coefficient"]
        * v["leakage_area"]
        / 10000.0
        * math.sqrt(2.0 * v["pressure_difference"] / density)
    )
    supply = exhaust - offset
    if supply <= 0.0:
        ctx.warn(
            "all_leakage",
            "The air that leaks in at this pressure is as large as the whole exhaust, so the room needs no mechanical supply at all. The envelope is too leaky for the pressure that is asked for.",
        )
        supply = 0.0
        offset = exhaust
    effective = v["air_changes"] / v["mixing_factor"]
    return {
        "exhaust": exhaust,
        "supply": supply,
        "offset": offset,
        "offset_share": offset / exhaust,
        "leakage_velocity": offset / 3600.0 / (v["discharge_coefficient"] * v["leakage_area"] / 10000.0),
        "clearing_time": -math.log(1.0 - v["removal_target"]) / effective * 60.0,
        "time_99": math.log(100.0) / effective * 60.0,
        "time_999": math.log(1000.0) / effective * 60.0,
        "effective_changes": effective,
    }


register(
    Calculation(
        id=CALC_ID,
        name=("Negative pressure isolation room: the offset of the exhaust, the leakage and the time to clear the air"),
        version="1.0.0",
        summary=(
            "Air a negative pressure isolation room needs: the exhaust has to be larger than the supply by the "
            "air that leaks in through the envelope at the pressure that is asked for, and the air changes that "
            "come out of it give the time the room needs to clear itself after someone has been in it."
        ),
        keywords=(
            "negative pressure isolation room",
            "airborne infection isolation",
            "pressure offset of a room",
            "anteroom leakage",
            "clearing time of a room",
            "负压隔离病房",
            "压差控制",
            "排风余量",
            "缓冲间渗透",
            "净化时间",
        ),
        inputs=(
            Param("volume", "Volume of the room.", unit="m**3", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "air_changes",
                "Air changes the room is designed for.",
                unit="1/h",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                default=12.0,
                default_reason="what is usually asked of a new isolation room",
            ),
            Param(
                "pressure_difference",
                "Pressure the room has to stay below the places around it.",
                unit="Pa",
                symbol="ΔP",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
                default=5.0,
                default_reason="a usual figure for an isolation room",
            ),
            Param(
                "leakage_area",
                "Effective leakage area of the envelope of the room, the gaps around the door included.",
                unit="cm**2",
                symbol="A_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100000.0,
                default=150.0,
                default_reason="a reasonably tight room with a closed door",
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the leaks.",
                unit="1",
                symbol="C_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=0.61,
                default_reason="a sharp edged gap",
            ),
            Param(
                "removal_target",
                "Part of what is in the air that has to be gone before the room is entered again.",
                symbol="x",
                hard_max=1.0,
                hard_min=0.5,
                default=0.99,
                default_reason="ninety-nine per cent, which is what guidance usually asks for",
            ),
            Param(
                "mixing_factor",
                "Mixing factor of the room: 1 where the air is well mixed, 2 to 3 where it short circuits.",
                unit="1",
                symbol="k",
                hard_min=1.0,
                hard_max=10.0,
                default=1.0,
                default_reason="air that is well mixed",
            ),
            Param(
                "indoor_temperature",
                "Temperature in the room.",
                unit="degC",
                symbol="t_n",
                hard_min=-10.0,
                hard_max=40.0,
                default=22.0,
                default_reason="a hospital room",
            ),
        ),
        outputs=(
            Output("exhaust", "Air the exhaust has to take out.", "m**3/h", "L_p"),
            Output("supply", "Air the supply brings in.", "m**3/h", "L_s"),
            Output("offset", "How much larger the exhaust is than the supply.", "m**3/h", "ΔL"),
            Output("offset_share", "The offset as a part of the exhaust.", "1", "x_o"),
            Output("leakage_velocity", "Velocity of the air in the gaps of the envelope.", "m/s", "v_L"),
            Output("clearing_time", "Time the room needs to clear the part of the air that is asked for.", "min", "τ"),
            Output("time_99", "Time for ninety-nine per cent.", "min", "τ_99"),
            Output("time_999", "Time for ninety-nine point nine per cent.", "min", "τ_999"),
            Output(
                "effective_changes", "Air changes the clearing actually goes at, after the mixing factor.", "1/h", "n_e"
            ),
        ),
        formulas=(
            "L_p = n·V, ΔL = 3600·C_d·A_L·√(2·ΔP/ρ)",
            "L_s = L_p − ΔL",
            "n_e = n/k",
            "τ = −ln(1 − x)/n_e",
        ),
        assumptions=(
            (
                "The air that keeps the room below the places around it comes in through the leakage area that is "
                "given, under the orifice law."
            ),
            (
                "The air of the room is well mixed where the mixing factor is one; a larger factor stands for air "
                "that short circuits from the supply to the exhaust."
            ),
            (
                "The clearing follows the first order decay of a well stirred room: nothing is made inside it while "
                "it clears."
            ),
            (
                "The room has its own exhaust that goes outside or through a filter, and the door stays shut while it "
                "clears."
            ),
        ),
        limitations=(
            (
                "The offset depends on the leakage area, which is hard to know before the room is built and is often "
                "measured afterwards. A door that opens undoes it for as long as it is open."
            ),
            (
                "The time to clear is for a particle or a gas that only leaves with the air. Something that settles "
                "or decays clears faster; use mechanical/N-1212 with the removal of the room for that."
            ),
            (
                "Whether the pressure that is asked for is five pascal or another figure is a matter for the guidance "
                "of the place. This calculation works out what the air has to be, not what the figure should be."
            ),
            (
                "An anteroom, the pressure of the corridor and the rest of the floor are not in this. For those use "
                "the network of mechanical/N-3406."
            ),
        ),
        sources=(
            own(
                "Air of a negative pressure isolation room",
                "The exhaust carries the air changes of the room and, on top of them, the air that the pressure draws in through the leaks. The time to clear comes from the first order decay of a well stirred room.",
            ),
        ),
        related=(
            "mechanical/N-3112",
            "mechanical/N-3406",
            "mechanical/N-1212",
            "mechanical/N-1205",
        ),
        formula=_formula,
    )
)
