"""mechanical/N-3110 — ventilation that keeps a gas below its explosive limit."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own

CALC_ID = "mechanical/N-3110"


def _formula(v, ctx):
    if (v["leak"] is None) == (v["mass_leak"] is None):
        raise missing(CALC_ID, "the leak is not given once.", "Give leak or mass_leak, not both and not neither.")
    if v["mass_leak"] is not None:
        if v["molar_mass"] is None:
            raise missing(CALC_ID, "a mass leak needs the molar mass.", "Give molar_mass.")
        gas = v["mass_leak"] * 8.314462618 * (v["temperature"] + 273.15) / (v["molar_mass"] * v["absolute_pressure"])
        mass = v["mass_leak"]
    else:
        gas = v["leak"]
        mass = (
            gas * v["molar_mass"] * v["absolute_pressure"] / (8.314462618 * (v["temperature"] + 273.15))
            if v["molar_mass"] is not None
            else None
        )
    allowed = v["allowed_share"] * v["lower_limit"]
    ideal = gas * (1.0 - allowed) / allowed
    out = {
        "allowed_concentration": allowed,
        "gas_flow": gas,
        "ideal_flow": ideal,
        "flow": v["mixing"] * ideal,
        "mass_rate": mass,
    }
    if v["volume"] is not None:
        out["air_changes"] = v["mixing"] * ideal / v["volume"]
        out["time_to_limit"] = allowed * v["volume"] / gas
        out["time_to_lel"] = v["lower_limit"] * v["volume"] / gas
        if out["time_to_limit"] < 0.25:
            ctx.warn("fast", "The room reaches the allowed share in under 15 minutes without ventilation.")
        if out["air_changes"] > 20.0:
            ctx.warn("many_changes", "Over 20 air changes an hour. Look at catching the leak at its source instead.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ventilation that keeps a flammable gas or vapour below its lower explosive limit",
        version="1.0.0",
        summary=(
            "Air a room needs so that a flammable gas or vapour that leaks into it stays under a chosen share of "
            "its lower explosive limit, with the time the room has before that share is reached if the "
            "ventilation fails."
        ),
        keywords=(
            "explosion dilution ventilation",
            "lower explosive limit",
            "LEL dilution air",
            "flammable vapour ventilation",
            "emergency ventilation flammable gas",
            "防爆通风量",
            "爆炸下限",
            "稀释通风",
            "可燃气体",
            "事故通风",
            "泄漏量",
        ),
        inputs=(
            Param(
                "leak",
                "Gas or vapour that leaks in, by volume at the state of the room. Give this or the mass leak.",
                unit="m**3/h",
                symbol="V_g",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "mass_leak",
                "Gas or vapour that leaks in, by mass.",
                unit="kg/h",
                symbol="m_g",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "molar_mass",
                "Molar mass of the gas, for the volume of a mass leak.",
                unit="kg/kmol",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "temperature",
                "Temperature in the room, for the volume of a mass leak.",
                unit="degC",
                symbol="t",
                hard_min=-40.0,
                hard_max=80.0,
                default=20.0,
                default_reason="a room at about 20 °C",
            ),
            Param(
                "absolute_pressure",
                "Absolute pressure in the room.",
                unit="kPa",
                symbol="p",
                hard_min=50.0,
                hard_max=200.0,
                default=101.325,
                default_reason="standard atmosphere at sea level",
            ),
            Param(
                "lower_limit",
                "Lower explosive limit of the gas by volume: 0.04 for hydrogen, 0.05 for methane, 0.012 for petrol vapour.",
                unit="1",
                symbol="LEL",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.5,
            ),
            Param(
                "allowed_share",
                "Share of the lower explosive limit that may be reached. 0.25 is the usual rule for a room that is watched, 0.5 for emergency ventilation that runs on an alarm.",
                symbol="k",
                hard_min=0.01,
                hard_max=0.5,
                default=0.25,
                default_reason="the usual quarter of the lower limit",
            ),
            Param(
                "mixing",
                "Mixing factor: how much more air is needed than perfect mixing would take. 1 for a small well stirred room, 3 to 10 where the gas can pocket.",
                symbol="K",
                hard_min=1.0,
                hard_max=10.0,
                default=3.0,
                default_reason="a room that does not mix perfectly",
            ),
            Param(
                "volume",
                "Volume of the room, for the air changes and for the time without ventilation.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("allowed_concentration", "Concentration that may be reached, by volume.", "1", "c_a"),
            Output("gas_flow", "Gas that leaks in, by volume.", "m**3/h", "V_g"),
            Output("ideal_flow", "Air at perfect mixing.", "m**3/h", "L_0"),
            Output("flow", "Air the room needs, with the mixing factor.", "m**3/h", "L"),
            Output("air_changes", "Air changes an hour that this air makes.", "1/h", "n"),
            Output(
                "time_to_limit",
                "Time in which the room reaches the allowed concentration with no ventilation at all.",
                "h",
                "τ",
            ),
            Output("time_to_lel", "Time in which it reaches the lower explosive limit itself.", "h", "τ_L"),
            Output("mass_rate", "Gas that leaks in, by mass.", "kg/h", "m_g"),
        ),
        formulas=(
            "V_g = m_g·R·T/(M·p), for a mass leak",
            "c_a = k·LEL",
            "L_0 = V_g·(1 − c_a)/c_a, which is V_g/c_a to a close approximation",
            "L = K·L_0",
            "τ = c_a·V/V_g, τ_L = LEL·V/V_g",
        ),
        assumptions=(
            "The gas leaks in at a steady rate and the room is at steady state.",
            "The air that comes in holds none of the gas.",
            "The gas behaves as an ideal gas at the state of the room.",
            "With perfect mixing the concentration is the same everywhere in the room.",
        ),
        limitations=(
            (
                "The mixing factor is a judgement, not a measurement. A gas much heavier or much lighter than air "
                "gathers at the floor or at the ceiling, and no single factor can describe that; the openings have to "
                "be placed for it."
            ),
            (
                "The lower explosive limit falls as the temperature and the pressure rise. The value for the "
                "conditions in the room should be used."
            ),
            (
                "A leak that comes in bursts is not covered. For that the room should be looked at over time, or the "
                "emergency ventilation should be started by a detector."
            ),
            (
                "This is about keeping the room out of the explosive range. The limit for breathing the gas is "
                "usually far lower; check that too."
            ),
        ),
        sources=(
            own(
                "Dilution of a leak to a share of the explosive limit",
                "A steady state mass balance of the room: the air carries off as much gas as leaks in, at the concentration that is allowed. The mixing factor and the share of the limit are chosen by the user. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-3001",
            "mechanical/N-3004",
            "mechanical/N-3207",
            "mechanical/N-1203",
            "mechanical/N-3112",
        ),
        formula=_formula,
    )
)
