"""mechanical/N-2116 — cooling load and air of a data room."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-2116"


def _formula(v, ctx):
    rise = v["return_temperature"] - v["supply_temperature"]
    if rise <= 0.0:
        raise scope_error(CALC_ID, "the air does not warm up in the room.", "return_temperature must be the higher.")
    loss = v["equipment_power"] * (1.0 / v["supply_efficiency"] - 1.0)
    people = v["people"] * v["heat_per_person"] / 1000.0
    heat = v["equipment_power"] + loss + v["lighting"] + people + v["envelope"]
    if heat <= 0.0:
        raise scope_error(CALC_ID, "the room gives off no heat.", "Give the power of the equipment.")
    mass = heat / (v["air_heat"] * rise)
    flow = 3600.0 * mass / v["air_density"]
    if rise > 20.0:
        ctx.warn("large_rise", "The air warms by more than 20 K. Check the temperatures; such a rise is unusual.")
    out = {
        "heat": heat,
        "supply_loss": loss,
        "people_heat": people,
        "capacity": v["redundancy"] * heat,
        "air_flow": flow,
        "mass_flow": mass,
        "flow_per_kw": flow / heat,
        "rise": rise,
    }
    if v["room_area"] is not None:
        out["area_density"] = 1000.0 * heat / v["room_area"]
        if 1000.0 * heat / v["room_area"] > 3000.0:
            ctx.warn("dense", "Over 3 kW per m² of room. Air alone rarely carries that off; look at water at the rack.")
    if v["racks"] is not None:
        out["rack_power"] = heat / v["racks"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Data room: cooling load, air flow and the density of the racks",
        version="1.0.0",
        summary=(
            "Heat that a data room gives off, from the power of the equipment, the losses of the supply, the "
            "lights, the people and the envelope, with the air the room needs at a given temperature rise and the "
            "load per rack and per m²."
        ),
        keywords=(
            "data centre cooling load",
            "server room cooling",
            "air flow of a data room",
            "rack power density",
            "UPS loss heat",
            "computer room air conditioning",
            "数据机房冷负荷",
            "机房送风量",
            "机柜功率密度",
            "UPS 散热",
            "IT 负荷",
        ),
        inputs=(
            Param(
                "equipment_power",
                "Electric power that the information technology equipment really takes.",
                unit="kW",
                symbol="P_it",
                hard_min=0.0,
            ),
            Param(
                "supply_efficiency",
                "Efficiency of the uninterruptible supply and of the distribution inside the room. Their losses become heat in the room.",
                symbol="η_e",
                hard_min=0.5,
                hard_max=1.0,
                default=1.0,
                default_reason="the supply stands outside the room",
            ),
            Param(
                "lighting",
                "Power of the lights in the room.",
                unit="kW",
                symbol="P_l",
                hard_min=0.0,
                default=0.0,
                default_reason="the lights are small against the equipment",
            ),
            Param(
                "people",
                "Number of people in the room, usually none for long.",
                symbol="N",
                hard_min=0.0,
                hard_max=500.0,
                whole=True,
                default=0,
                default_reason="an unmanned room",
            ),
            Param(
                "heat_per_person",
                "Total heat of one person at work.",
                unit="W",
                symbol="q_p",
                hard_min=0.0,
                default=150.0,
                default_reason="a person standing and working",
            ),
            Param(
                "envelope",
                "Heat that comes in through the walls, the roof and the glass, and with the fresh air.",
                unit="kW",
                symbol="P_env",
                hard_min=0.0,
                default=0.0,
                default_reason="an inner room with little fresh air",
            ),
            Param(
                "supply_temperature",
                "Temperature of the air the units blow into the room.",
                unit="degC",
                symbol="t_s",
                hard_min=0.0,
                hard_max=40.0,
            ),
            Param(
                "return_temperature",
                "Temperature of the air that comes back to the units.",
                unit="degC",
                symbol="t_r",
                hard_min=5.0,
                hard_max=60.0,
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
                "redundancy",
                "Factor on the capacity for redundancy and for growth: 1.0 none, 1.33 for N+1 out of three units.",
                symbol="k",
                hard_min=1.0,
                hard_max=2.5,
                default=1.0,
                default_reason="the capacity is just enough",
            ),
            Param(
                "room_area",
                "Area of the room, for the load per m².",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "racks",
                "Number of racks, for the power of one.",
                symbol="N",
                hard_min=1.0,
                hard_max=10000.0,
                whole=True,
                required=False,
            ),
        ),
        outputs=(
            Output("heat", "Heat the room gives off.", "kW", "Q"),
            Output("supply_loss", "Heat of the losses of the supply.", "kW", "Q_e"),
            Output("people_heat", "Heat of the people.", "kW", "Q_p"),
            Output("capacity", "Cooling capacity with the redundancy factor.", "kW", "Q_d"),
            Output("air_flow", "Air the room needs.", "m**3/h", "V"),
            Output("mass_flow", "Air the room needs by mass.", "kg/s", "m_a"),
            Output("flow_per_kw", "Air per kW of heat.", "m**3/(h*kW)", "v_q"),
            Output("rise", "Temperature rise of the air through the room.", "delta_degC", "Δt"),
            Output("area_density", "Heat per m² of room.", "W/m**2", "q_A"),
            Output("rack_power", "Heat per rack.", "kW", "q_r"),
        ),
        formulas=(
            "Q_e = P_it·(1/η_e − 1)",
            "Q = P_it + Q_e + P_l + N·q_p/1000 + P_env",
            "V = 3600·Q/(ρ·c_p·Δt), Δt = t_r − t_s",
            "Q_d = k·Q",
        ),
        assumptions=(
            (
                "All the electric power that goes into the room becomes heat there. None of it leaves as light or as "
                "signal."
            ),
            (
                "The air mixes well enough that the return temperature is the one given. With a hot aisle that is "
                "contained, the real rise is larger and the air flow smaller."
            ),
            "The room gives off no moisture of its own, so the whole load is sensible.",
        ),
        limitations=(
            (
                "This is a balance of the heat, not a simulation of the air. Hot spots, the way the aisles are laid "
                "out and the leaks between them decide what really happens at the racks."
            ),
            ("The equipment power is the power it takes, not the nameplate. The nameplate is usually far above it."),
            (
                "The fresh air for the people and for the pressure of the room is in the envelope figure. Where it is "
                "large and humid, work it out with mechanical/N-2110."
            ),
            "The redundancy factor raises the capacity that is installed, not the heat of the room.",
        ),
        sources=(
            own(
                "Heat balance of a data room",
                "The heat of the room is the sum of the electric power that goes into it and the heat that comes through its envelope. The air follows from the sensible heat balance. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-2104",
            "mechanical/N-2109",
            "mechanical/N-2110",
            "mechanical/N-5001",
            "mechanical/N-8310",
        ),
        formula=_formula,
    )
)
