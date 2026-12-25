"""mechanical/Q-8102 — capacity and power of a screw compressor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HEAT_RATIO, SCREW_ROTORS, isentropic_exponent, ordered, scope_error

CALC_ID = "mechanical/Q-8102"


def _formula(v, ctx):
    low, high = v["suction_pressure"], v["discharge_pressure"]
    ordered(CALC_ID, low, high)
    if high / low > 50.0:
        raise scope_error(CALC_ID, "the pressure ratio is above 50.", "Split it over stages.")
    turn = v["wrap_coefficient"] * v["male_lobes"] * v["lobe_areas"] * v["rotor_length"] * 1e-9  # m³
    swept = turn * v["male_speed"]
    flow = v["volumetric_efficiency"] * swept
    kappa = isentropic_exponent(v["heat_capacity_ratio"])
    ideal = low * flow / 60.0 * ((high / low) ** kappa - 1.0) / kappa
    power = ideal / v["adiabatic_efficiency"]
    out = {
        "displacement": swept,
        "volume_per_turn": 1000.0 * turn,
        "delivered_flow": flow,
        "pressure_ratio": high / low,
        "adiabatic_power": ideal,
        "shaft_power": power,
        "specific_power": power / flow,
        "torque": 1000.0 * power / (v["male_speed"] * math.pi / 30.0),
    }
    if v["male_diameter"] is not None:
        out["tip_speed"] = math.pi * v["male_diameter"] / 1000.0 * v["male_speed"] / 60.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capacity and power of a screw compressor",
        version="1.0.0",
        summary="Displacement of a twin screw compressor from the lobe areas, length and speed of its rotors, the gas it delivers with a volumetric efficiency, the adiabatic power, the shaft power and the specific power.",
        keywords=(
            "screw compressor",
            "twin screw",
            "displacement",
            "volumetric efficiency",
            "adiabatic efficiency",
            "specific power",
            "螺杆压缩机",
            "双螺杆",
            "排量",
            "容积效率",
            "绝热效率",
            "比功率",
        ),
        inputs=(
            Param("male_lobes", "Lobes of the male rotor.", symbol="z_1", hard_min=2.0, hard_max=12.0, whole=True),
            Param(
                "lobe_areas",
                "Area of one lobe space of the male and one of the female rotor together, in the end section.",
                unit="mm**2",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rotor_length", "Length of the rotors.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "male_speed", "Speed of the male rotor.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "wrap_coefficient",
                "Share of the lobe spaces that fills before compression starts.",
                symbol="C_φ",
                required=False,
                default=1.0,
                default_reason="all spaces fill completely",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "volumetric_efficiency",
                "Delivered over displaced volume at suction conditions.",
                symbol="η_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "suction_pressure",
                "Suction pressure, absolute.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Discharge pressure, absolute.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            HEAT_RATIO,
            Param(
                "adiabatic_efficiency",
                "Adiabatic power over shaft power.",
                symbol="η_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "male_diameter",
                "Outer diameter of the male rotor, for the tip speed.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("displacement", "Displacement.", "m**3/min", "V_t"),
            Output("volume_per_turn", "Displacement per turn of the male rotor.", "L", "q"),
            Output("delivered_flow", "Gas delivered, at suction conditions.", "m**3/min", "V"),
            Output("pressure_ratio", "Pressure ratio.", "1", "Π"),
            Output("adiabatic_power", "Adiabatic power.", "kW", "P_a"),
            Output("shaft_power", "Shaft power.", "kW", "P"),
            Output("specific_power", "Shaft power per volume delivered.", "kW/(m**3/min)", "P_s"),
            Output("torque", "Torque on the male rotor shaft.", "N*m", "T"),
            Output("tip_speed", "Tip speed of the male rotor.", "m/s", "u"),
        ),
        formulas=(
            "q = C_φ·z_1·F·L, V_t = q·n, V = η_v·V_t",
            "P_a = k/(k − 1)·p_1·V·[(p_2/p_1)^((k − 1)/k) − 1]",
            "P = P_a/η_a, P_s = P/V, T = P/(2·π·n)",
        ),
        assumptions=(
            "The male rotor is driven, and each of its lobes fills one space of both rotors per turn.",
            "The efficiencies hold at this speed and pressure ratio.",
            "The gas is ideal.",
        ),
        limitations=(
            "Volumetric and adiabatic efficiency come from the maker or a test; both change with tip speed, clearances and pressure ratio.",
            "A built-in volume ratio that does not fit the pressures costs more power.",
            "Power of fans, oil pump, gears and motor losses comes on top.",
        ),
        sources=(SCREW_ROTORS,),
        related=(
            "mechanical/Q-8103",
            "mechanical/Q-8104",
            "mechanical/Q-8003",
        ),
        formula=_formula,
    )
)
