"""mechanical/S-7005 — first volume of a pulsation bottle and the allowed pulsation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import LIQUIDS_GUIDE, PULSATION_GUIDE, positive

CALC_ID = "mechanical/S-7005"

# service: least and greatest bottle volume over the swept volume
MULTIPLES = {
    "gas_gathering": (10.0, 15.0),
    "pipeline": (15.0, 20.0),
    "process": (20.0, 25.0),
    "low_pressure_suction": (20.0, 30.0),
}


def allowed_pulsation(pressure: float, bore: float, frequency: float, sound: float) -> float:
    """Allowed peak-to-peak pulsation in per cent of the line pressure (bar absolute, mm, Hz, m/s)."""
    return 400.0 * math.sqrt(sound / 350.0) / math.sqrt(pressure * bore * frequency)


def _formula(v, ctx):
    bore, stroke = v["cylinder_bore"] / 1000.0, v["stroke"] / 1000.0
    swept = math.pi * bore**2 / 4.0 * stroke
    low, high = MULTIPLES[v["service"]]
    out = {"swept_volume": swept, "least_volume": low * swept, "greatest_volume": high * swept}
    if v["bottle_diameter"] is not None:
        area = math.pi * (v["bottle_diameter"] / 1000.0) ** 2 / 4.0
        out["least_length"] = low * swept / area
        out["greatest_length"] = high * swept / area
    if v["pressure_ratio"] is not None:
        out["flange_pulsation"] = min(7.0, 3.0 * v["pressure_ratio"])
    line = ("line_pressure", "pipe_diameter", "speed", "sound_speed")
    given = [name for name in line if v[name] is not None]
    if given and len(given) < len(line):
        missing = next(name for name in line if v[name] is None)
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {missing} is needed for the allowed pulsation in the line.",
            hint="Give the line pressure, pipe diameter, speed and speed of sound together, or none of them.",
        )
    if given:
        frequency = v["speed"] * v["harmonic"] / 60.0
        share = allowed_pulsation(v["line_pressure"], v["pipe_diameter"], frequency, v["sound_speed"])
        out["frequency"] = frequency
        out["line_pulsation"] = share
        out["line_pulsation_pressure"] = share / 100.0 * v["line_pressure"] * 100.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pulsation bottle of a reciprocating compressor: first volume",
        version="1.0.0",
        summary=(
            "First volume of the suction or discharge bottle of a reciprocating compressor from the swept volume "
            "of the cylinder, with its length for a chosen diameter and the pulsation that is allowed in the line "
            "and at the cylinder flange."
        ),
        keywords=(
            "pulsation bottle sizing",
            "pulsation dampener volume",
            "reciprocating compressor bottle",
            "surge volume compressor",
            "allowable pulsation",
            "API 618 pulsation level",
            "脉动缓冲罐",
            "往复压缩机缓冲罐",
            "缓冲罐容积",
            "脉动抑制",
            "允许脉动",
        ),
        inputs=(
            positive("cylinder_bore", "Bore of the cylinder.", "mm", "b"),
            positive("stroke", "Stroke of the piston.", "mm", "s"),
            Param(
                "service",
                "Service, which sets the usual multiple of the swept volume: gas_gathering 10 to 15, pipeline 15 to 20, process 20 to 25, low_pressure_suction 20 to 30.",
                kind="choice",
                choices=("gas_gathering", "pipeline", "process", "low_pressure_suction"),
                required=False,
                default="process",
                default_reason="the higher multiple of the usual services",
            ),
            positive("bottle_diameter", "Inside diameter of the bottle, for its length.", "mm", "D", required=False),
            Param(
                "pressure_ratio",
                "Discharge over suction pressure of the stage, for the limit at the cylinder flange.",
                unit="1",
                symbol="r_p",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "line_pressure",
                "Mean absolute pressure in the line, at least 3.5 bar.",
                unit="bar",
                symbol="p",
                required=False,
                hard_min=3.5,
            ),
            positive("pipe_diameter", "Inside diameter of the line pipe.", "mm", "d_i", required=False),
            positive("speed", "Speed of the compressor; with variable speed the lowest.", "rpm", "N", required=False),
            positive("sound_speed", "Speed of sound in the gas.", "m/s", "c", required=False),
            positive(
                "harmonic",
                "Multiple of the speed for which the limit counts. The limit is highest for 1.",
                "1",
                "z",
                required=False,
                default=1,
                default_reason="once per turn",
                whole=True,
            ),
        ),
        outputs=(
            Output("swept_volume", "Swept volume of one stroke.", "m**3", "V_s"),
            Output("least_volume", "Lower end of the usual bottle volume.", "m**3", "V_1"),
            Output("greatest_volume", "Upper end of the usual bottle volume.", "m**3", "V_2"),
            Output("least_length", "Length of the bottle for the lower end, without heads.", "m", "L_1"),
            Output("greatest_length", "Length of the bottle for the upper end, without heads.", "m", "L_2"),
            Output(
                "flange_pulsation",
                "Allowed peak-to-peak pulsation at the cylinder flange, as percentage of the pressure.",
                "percent",
                "P_f",
            ),
            Output("frequency", "Frequency of the pulsation.", "Hz", "f"),
            Output(
                "line_pulsation",
                "Allowed peak-to-peak pulsation in the line, as percentage of the pressure.",
                "percent",
                "P_1",
            ),
            Output("line_pulsation_pressure", "The same as a pressure.", "kPa", "p_1"),
        ),
        formulas=(
            "V_s = π·b²·s/4",
            "V_1, V_2 = 10 … 30·V_s (by service)",
            "L_1 = 4·V_1/(π·D²), L_2 = 4·V_2/(π·D²)",
            "P_f = min(7 %, 3·r_p %)",
            "f = N·z/60",
            "P_1 = 400·(c/350)^0.5/(p·d_i·f)^0.5, p_1 = P_1·p",
        ),
        assumptions=(
            ("The swept volume is that of one side of the piston in one stroke; the piston rod is left out."),
            ("The formula for the line takes bar, millimetres, hertz and metres per second and gives per cent."),
        ),
        limitations=(
            (
                "The multiples are a rule of thumb for the first layout. The final volume comes from an acoustic "
                "study of the whole piping."
            ),
            (
                "The limits are those of API 618 as quoted by two open guides; check the edition of your "
                "contract. Line pressures below 3.5 bar absolute follow another rule and are refused."
            ),
            ("The pressure loss of choke tubes and nozzles is not part of it."),
        ),
        sources=(
            PULSATION_GUIDE,
            LIQUIDS_GUIDE,
        ),
        related=(
            "mechanical/S-2302",
            "mechanical/S-7001",
            "mechanical/S-1103",
        ),
        formula=_formula,
    )
)
