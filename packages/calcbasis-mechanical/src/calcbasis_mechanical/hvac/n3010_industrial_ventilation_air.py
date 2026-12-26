"""mechanical/N-3010 — air a workshop needs for its heat and its moisture."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import IS_3103

CALC_ID = "mechanical/N-3010"


_KCAL = 1.163  # W in one kcal/h
_MMHG = 133.322387415  # Pa in one mm of mercury
_ATM = 101325.0  # Pa
_RHO_A = 1.2  # kg/m³, the density the 3.462 of the code goes with


def _formula(v, ctx):
    sensible_kcal = v["sensible_heat"] * 1000.0 / _KCAL
    sensible = 3.462 * sensible_kcal / v["temperature_rise"]
    latent = None
    if v["latent_heat"] is not None:
        if v["vapour_pressure_rise"] is None:
            raise CalcError(
                "missing_input",
                "The latent heat needs the allowed rise of the vapour pressure.",
                hint="Give vapour_pressure_rise in mm of mercury, or leave the latent heat out.",
            )
        printed = 4800.0 * (v["latent_heat"] * 1000.0 / _KCAL) / v["vapour_pressure_rise"]
        moisture = v["latent_heat"] * 3600.0 / v["vaporisation_heat"]
        rise = 0.622 * v["vapour_pressure_rise"] * _MMHG / _ATM
        latent = moisture / (_RHO_A * rise)
        ctx.warn(
            "printed_constant",
            "The 4800 of clause 4.3.1.3 does not agree with a balance of the water, which gives a constant near 1.7, "
            "so the flow it prints comes out about 2 700 times larger. The flow that is reported follows the balance "
            "of the water; the printed one is given beside it.",
        )
    flow = sensible if latent is None else max(sensible, latent)
    out = {
        "air_flow": flow,
        "sensible_flow": sensible,
        "latent_flow": latent,
        "governing": 1.0 if latent is None or sensible >= latent else 2.0,
        "mass_flow": flow * _RHO_A,
    }
    if latent is not None:
        out["printed_latent_flow"] = printed
        out["moisture_rate"] = moisture
        out["humidity_rise"] = rise
    if v["volume"] is not None:
        out["air_changes"] = flow / v["volume"]
        if flow / v["volume"] > 60.0:
            ctx.warn(
                "many_changes",
                "The flow is more than 60 air changes an hour, which is far above what general ventilation usually reaches.",
            )
    if v["floor_area"] is not None:
        out["flow_per_area"] = flow / v["floor_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ventilation air of an industrial building for sensible and for latent heat (IS 3103)",
        version="1.0.0",
        summary=(
            "Outside air that a workshop needs after clause 4.3.1 of IS 3103: the air that carries the sensible "
            "heat away for an allowed rise of the temperature, the air that carries the latent heat away for an "
            "allowed rise of the vapour pressure, and the larger of the two, with the allowed rise that table 2 "
            "gives by the height of the outlet."
        ),
        keywords=(
            "industrial ventilation air",
            "sensible heat ventilation",
            "latent heat ventilation",
            "allowable temperature rise",
            "IS 3103 ventilation",
            "工业建筑通风量",
            "消除余热风量",
            "消除余湿风量",
            "允许温升",
            "全面通风",
        ),
        inputs=(
            Param(
                "sensible_heat",
                "Sensible heat the sun, the machines, the processes and the people give the room.",
                unit="kW",
                symbol="K_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "latent_heat",
                "Latent heat the processes and the people give the room. Leave it out to work with the sensible heat alone.",
                unit="kW",
                symbol="K_l",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "temperature_rise",
                "Allowed rise of the temperature from the inlet to the outlet. Table 2 gives 3 K to 4.5 K with the outlet at 6 m, 4.5 K to 6.5 K at 9 m and 6.5 K to 11 K at 12 m.",
                unit="K",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
                default=4.5,
                default_reason="an outlet about 6 m to 9 m above the floor",
            ),
            Param(
                "vapour_pressure_rise",
                "Allowed rise of the pressure of the water vapour from the inlet to the outlet.",
                unit="mmHg",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
                default=2.0,
                default_reason="a rise that goes with a few grams of water in each kg of air",
                required=False,
            ),
            Param(
                "vaporisation_heat",
                "Latent heat of the water at the temperature it evaporates at, for the balance of the water.",
                unit="kJ/kg",
                symbol="r",
                hard_min=2000.0,
                hard_max=2600.0,
                default=2450.0,
                default_reason="water at about 25 degrees",
            ),
            Param(
                "floor_area",
                "Floor area of the workshop, for the air per m² of floor.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "volume",
                "Volume of the workshop, for the air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "air_flow",
                "Air the workshop needs: the larger of the sensible side and the balance of the water.",
                "m**3/h",
                "Q",
            ),
            Output("sensible_flow", "Air that carries the sensible heat away.", "m**3/h", "Q_1"),
            Output("latent_flow", "Air that carries the moisture away, from a balance of the water.", "m**3/h", "Q_2"),
            Output(
                "printed_latent_flow",
                (
                    "Air that clause 4.3.1.3 gives as it is printed. It does not agree with the balance of the water, see "
                    "the limitations."
                ),
                "m**3/h",
                "Q_2p",
            ),
            Output("moisture_rate", "Water the latent heat stands for.", "kg/h", "m_w"),
            Output(
                "humidity_rise",
                "Rise of the humidity ratio that the allowed rise of the vapour pressure gives.",
                "1",
                "Δd",
            ),
            Output("air_changes", "Air changes an hour with that flow.", "1/h", "n"),
            Output("flow_per_area", "Air per m² of floor.", "m**3/(h*m**2)", "q_A"),
            Output("governing", "1 when the sensible heat asks for more, 2 when the latent heat does.", "1", "g"),
            Output("mass_flow", "Mass of air that goes through.", "kg/h", "m"),
        ),
        formulas=(
            "Q_1 = 3.462·K_s/t, with K_s in kcal/h",
            "as printed in 4.3.1.3: Q_2p = 4800·K_l/h, with K_l in kcal/h",
            "balance of the water: m_w = K_l/r, Δd = 0.622·h/p",
            "Q_2 = m_w/(ρ·Δd)",
            "Q = max(Q_1, Q_2)",
        ),
        assumptions=(
            "The air is well mixed, so the air that leaves is at the temperature of the room.",
            (
                "The 3.462 of the code holds the density and the specific heat of the air together: it is 1 209 J per "
                "m³ and K, which is air of about 1.2 kg/m³."
            ),
            (
                "The balance of the water takes the latent heat of the water at the temperature it evaporates at, air "
                "of 1.2 kg/m³ and the pressure of the air at sea level."
            ),
        ),
        limitations=(
            (
                "The code is written in kcal per hour and in mm of mercury. The two constants are kept as they are "
                "printed and the units are converted around them."
            ),
            (
                "The allowed rise of table 2 holds for light or medium heavy work, with no radiant heat and with the "
                "inlets no more than 3 m to 4.5 m above the floor. Note 2 of the table asks for no more than 2 K to 3 "
                "K in the zone people work in."
            ),
            (
                "The 4800 as the code prints it does not agree with a balance of the water. A kcal of latent heat is "
                "about a six-hundredth of a kg of water, and a rise of 1 mm Hg of vapour pressure lets a kg of air "
                "carry about 0.8 g more of it, which gives a constant near 1.7 and not 4800. The flow that is "
                "reported for the moisture follows the balance of the water, and the one the clause prints is given "
                "beside it so that the difference can be seen."
            ),
            (
                "The code gives no guide for the allowed rise of the vapour pressure; it has to be chosen from the "
                "moisture the room may hold."
            ),
            (
                "Where the heat is given off by a few hot machines, local exhaust takes far less air than general "
                "ventilation. Use mechanical/N-3101 and the calculations around it."
            ),
        ),
        sources=(IS_3103,),
        related=(
            "mechanical/N-3001",
            "mechanical/N-3003",
            "mechanical/N-3109",
            "mechanical/N-3104",
        ),
        formula=_formula,
    )
)
