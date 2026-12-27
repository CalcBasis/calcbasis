"""mechanical/N-2014 — heat balance of a workshop that is ventilated."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-2014"


def _formula(v, ctx):
    factor = v["density"] * v["specific_heat"] / 3.6
    room, outdoor, supplied = v["indoor_temperature"], v["outdoor_temperature"], v["supply_temperature"]
    exhaust, supply = v["exhaust"], v["supply"]
    infiltration = max(exhaust - supply, 0.0)
    if supply > exhaust:
        ctx.warn(
            "positive_pressure",
            "The fans blow in more air than they take out, so no outside air leaks in and the room is under a positive pressure.",
        )
    infiltration_load = factor * infiltration * (room - outdoor)
    supply_load = factor * supply * (supplied - outdoor)
    credit = factor * supply * (room - supplied)
    gains = v["internal_gains"]
    room_load = v["envelope_loss"] + infiltration_load + credit - gains
    if room_load < 0.0:
        ctx.warn("no_heating", "The gains are larger than the loss, so the room needs no heating at this condition.")
    out = {
        "infiltration": infiltration,
        "infiltration_load": infiltration_load,
        "supply_load": supply_load,
        "supply_credit": credit,
        "room_load": room_load,
        "total_load": room_load + supply_load,
        "balance": supply / exhaust if exhaust > 0.0 else 0.0,
    }
    if v["volume"] is not None:
        out["air_changes"] = exhaust / v["volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Heat balance of a ventilated workshop: air that leaves, air that is blown in and the heating that is left"
        ),
        version="1.0.1",
        summary=(
            "Heating a workshop needs when air is drawn out of it: the balance of the air that the fans take out "
            "against the air they blow in, the outside air that leaks in to make up the rest, the heat to bring "
            "both up to the room temperature, and what the machines and the people inside already give."
        ),
        keywords=(
            "industrial ventilation heat load",
            "make-up air heating",
            "air balance of a workshop",
            "heat balance with exhaust",
            "infiltration from a negative pressure",
            "厂房通风热负荷",
            "热平衡",
            "风量平衡",
            "补风加热",
            "机械排风",
        ),
        inputs=(
            Param(
                "envelope_loss",
                "Heat the walls, the roof, the windows and the floor lose.",
                unit="W",
                symbol="Q_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exhaust",
                "Air the fans take out of the room, both the hoods and the general exhaust.",
                unit="m**3/h",
                symbol="L_p",
                hard_min=0.0,
            ),
            Param(
                "supply",
                "Air the fans blow into the room, before it is heated.",
                unit="m**3/h",
                symbol="L_s",
                hard_min=0.0,
                default=0.0,
                default_reason="no supply fans",
            ),
            Param(
                "supply_temperature",
                "Temperature the supply air is blown in at. Below the room temperature it carries some of the heating itself.",
                unit="degC",
                symbol="t_s",
                hard_min=-30.0,
                hard_max=60.0,
                default=20.0,
                default_reason="air blown in at the room temperature",
            ),
            Param(
                "indoor_temperature",
                "Design temperature of the room.",
                unit="degC",
                symbol="t_n",
                hard_min=0.0,
                hard_max=40.0,
                default=18.0,
                default_reason="a workshop with light work",
            ),
            Param(
                "outdoor_temperature",
                "Outdoor design temperature for heating.",
                unit="degC",
                symbol="t_w",
                hard_min=-50.0,
                hard_max=20.0,
            ),
            Param(
                "internal_gains",
                "Heat the machines, the lights and the people give off and that may be counted on all through the heating season.",
                unit="W",
                symbol="Q_i",
                hard_min=0.0,
                default=0.0,
                default_reason="nothing that can be counted on",
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "specific_heat",
                "Specific heat of the air at constant pressure.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.2,
                default=1.005,
                default_reason="dry air near room temperature",
            ),
            Param(
                "volume",
                "Volume of the room, for the air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "infiltration", "Outside air that leaks in because more air leaves than is blown in.", "m**3/h", "L_j"
            ),
            Output("infiltration_load", "Heat to bring that air up to the room temperature.", "W", "Q_j"),
            Output(
                "supply_load",
                "Heat to bring the supply air from outdoors to the temperature it is blown in at.",
                "W",
                "Q_s",
            ),
            Output(
                "supply_credit",
                (
                    "Heat the room has to add to the supply air to bring it to room temperature. Positive when it is "
                    "blown in colder than the room, negative when it is warmer and helps to heat."
                ),
                "W",
                "Q_c",
            ),
            Output(
                "room_load",
                (
                    "Heating the room itself needs: the envelope, the air that leaks in and the air that is blown in "
                    "colder, less the gains."
                ),
                "W",
                "Q_n",
            ),
            Output(
                "total_load",
                "Heating the whole of it needs: the room and the heater of the supply air together.",
                "W",
                "Q",
            ),
            Output("air_changes", "Air changes by the air that leaves.", "1/h", "n"),
            Output(
                "balance",
                "Air that is blown in over air that leaves. Below 1 the room is under a negative pressure.",
                "1",
                "k_b",
            ),
        ),
        formulas=(
            "L_j = max(L_p − L_s, 0)",
            "Q_j = ρ·c_p·L_j·(t_n − t_w)/3.6",
            "Q_s = ρ·c_p·L_s·(t_s − t_w)/3.6",
            "Q_c = ρ·c_p·L_s·(t_n − t_s)/3.6",
            "Q_n = Q_w + Q_j + Q_c − Q_i",
            "Q = Q_n + Q_s",
        ),
        assumptions=(
            (
                "The air that leaks in comes from outdoors at the outdoor temperature, and it is exactly what the "
                "balance of the fans leaves over."
            ),
            "The room is at one temperature, so the air that leaves carries the room temperature out.",
            "The gains are those that are there whenever the room is heated.",
        ),
        limitations=(
            (
                "Where the fans blow in more air than they take out, the room is under a positive pressure and the "
                "air that leaks out carries heat with it. The balance then gives no infiltration, but the loss "
                "through the gaps is not zero."
            ),
            (
                "The air that leaks in really comes in at the gaps and the doors, so part of the room is colder than "
                "the mean. The balance says nothing about that."
            ),
            (
                "Air that leaves a hood over a hot process is warmer than the room; its heat has to be put in the "
                "gains, not here."
            ),
            "Doors that stand open are not in the balance. Use mechanical/N-2003 or mechanical/N-3405 for them.",
        ),
        sources=(
            own(
                "Balance of the air and of the heat of a room",
                "The air that leaks in is what the fans leave over, and each stream carries ρ·c_p·L·Δt. Both balances follow from the definitions. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-2001",
            "mechanical/N-3001",
            "mechanical/N-2003",
            "mechanical/N-3004",
        ),
        formula=_formula,
    )
)
