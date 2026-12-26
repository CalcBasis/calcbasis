"""mechanical/N-3112 — pressure a room reaches when the exhaust is larger than the supply."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-3112"


_G = 9.80665


def _formula(v, ctx):
    exhaust, supply = v["exhaust"], v["supply"]
    area = v["leakage_area"] / 10000.0
    density = 353.0 / (v["indoor_temperature"] + 273.15)
    imbalance = exhaust - supply
    if imbalance < 0.0:
        ctx.warn(
            "positive_room",
            "The supply is larger than the exhaust, so the room is above the places around it and the air leaks outwards.",
        )
    velocity = abs(imbalance) / 3600.0 / (v["discharge_coefficient"] * area)
    pressure = density * velocity**2 / 2.0
    if imbalance > 0.0:
        pressure = -pressure
    if abs(pressure) > 25.0:
        ctx.warn(
            "high_pressure",
            "The pressure is over twenty-five pascal, which makes doors hard to open and whistles in the gaps. More make-up air or more free area is needed.",
        )
    allowed = v["discharge_coefficient"] * area * (2.0 * 5.0 / density) ** 0.5 * 3600.0
    out = {
        "imbalance": imbalance,
        "pressure_difference": pressure,
        "leakage_velocity": velocity,
        "makeup_share": supply / exhaust,
        "recommended_supply": max(exhaust - allowed, 0.0),
    }
    if v["volume"] is not None:
        out["air_changes"] = exhaust / v["volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Exhaust, make-up air and the pressure a room reaches",
        version="1.0.0",
        summary=(
            "Pressure difference a room settles at when its exhaust and its supply are not equal: the air that is "
            "missing has to come in through the leaks of the envelope, and the orifice law of the leakage area "
            "gives the pressure, the air changes and the velocity in the gaps."
        ),
        keywords=(
            "make up air",
            "room pressure difference",
            "exhaust and supply balance",
            "leakage area of a room",
            "negative pressure of a kitchen",
            "补风量",
            "房间压差",
            "排风与送风平衡",
            "渗透面积",
            "厨房负压",
        ),
        inputs=(
            Param(
                "exhaust",
                "Air the exhaust fans take out of the room.",
                unit="m**3/h",
                symbol="L_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "supply",
                "Air the supply system brings in, the make-up air included.",
                unit="m**3/h",
                symbol="L_s",
                hard_min=0.0,
                default=0.0,
                default_reason="no mechanical supply, so all of the air comes in through the leaks",
            ),
            Param(
                "leakage_area",
                "Effective leakage area of the envelope of the room, the gaps around doors and windows included. Work it out with mechanical/N-3402 or from a test.",
                unit="cm**2",
                symbol="A_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100000.0,
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the leaks. 0.6 to 0.65 for sharp gaps.",
                unit="1",
                symbol="C_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=0.61,
                default_reason="a sharp edged gap",
            ),
            Param(
                "volume",
                "Volume of the room, for its air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "indoor_temperature",
                "Temperature in the room, for the density of the air that moves.",
                unit="degC",
                symbol="t_n",
                hard_min=-40.0,
                hard_max=60.0,
                default=20.0,
                default_reason="a room at a usual temperature",
            ),
        ),
        outputs=(
            Output(
                "imbalance",
                "Air that has to come in through the leaks, which is the exhaust less the supply.",
                "m**3/h",
                "ΔL",
            ),
            Output(
                "pressure_difference",
                (
                    "Pressure of the room against the places it draws from. A negative number means the room is below "
                    "them."
                ),
                "Pa",
                "ΔP",
            ),
            Output("leakage_velocity", "Velocity of the air in the gaps.", "m/s", "v_L"),
            Output("air_changes", "Air changes of the room from the exhaust.", "1/h", "n"),
            Output("makeup_share", "Part of the exhaust that the supply covers.", "1", "x_s"),
            Output(
                "recommended_supply",
                "Supply that would leave five pascal, which is as far as a door still opens easily.",
                "m**3/h",
                "L_r",
            ),
        ),
        formulas=(
            "ΔL = L_p − L_s",
            "v_L = ΔL/(3600·C_d·A_L)",
            "ΔP = −ρ·v_L²/2",
            "n = L_p/V",
        ),
        assumptions=(
            (
                "All of the air that is missing comes in through the leakage area that is given, at one pressure over "
                "the whole envelope."
            ),
            "The leaks behave like a sharp orifice, so the flow goes with the square root of the pressure.",
            "Wind and the stack effect are not in this, so the pressure is the one the fans alone make.",
            "The room is one volume at one pressure, and the doors stay shut.",
        ),
        limitations=(
            (
                "The answer stands or falls with the leakage area, which varies by a factor of several between a "
                "tight and a loose room. Measure it where the pressure matters."
            ),
            (
                "A door that opens, or a transfer grille, changes the picture completely. Put its area into the "
                "leakage area where it is open on purpose."
            ),
            "Only the steady state is worked out, not what happens while a fan starts up.",
            ("Where several rooms are joined, the pressures have to be solved together, which is mechanical/N-3406."),
        ),
        sources=(
            own(
                "Room pressure from the imbalance of the fans",
                "The air the fans take out but do not put in comes in through the leakage area. Putting that flow into the orifice law of the leaks gives the pressure the room settles at.",
            ),
        ),
        related=(
            "mechanical/N-3402",
            "mechanical/N-3406",
            "mechanical/N-3309",
            "mechanical/N-3208",
        ),
        formula=_formula,
    )
)
