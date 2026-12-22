"""mechanical/F-9408 — volume and delay of a pneumatic signal tube."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, Source, register

from ._air import GAS_CONSTANT, KELVIN, M_AIR, gauge
from ._oil import ATMOSPHERE, positive
from .f9201_pneumatic_valve_flow import ISO6358_PREVIEW, MATHWORKS_ISO6358, T_REF
from .f9210_air_tank_time import _charge, _discharge

CALC_ID = "mechanical/F-9408"

SIGNAL = Source(
    title="CalcBasis derivation: pressure wave in the tube and filling of its volume",
    license_status="own_derivation",
    note="The first wave runs with the speed of sound of an ideal gas; after it the volume fills through the resistance of "
    "valve and tube. Both times are added.",
)
KAPPA = 1.4


def _formula(v, ctx):
    patm, kelvin = v["atmospheric_pressure"], v["air_temperature"] + KELVIN
    tube = math.pi / 4.0 * v["tube_bore"] ** 2 * v["tube_length"]  # mm²·m = cm³
    volume = (tube + v["end_volume"]) / 1000.0  # L
    sound = math.sqrt(KAPPA * GAS_CONSTANT * kelvin / M_AIR)
    wave = v["tube_length"] / sound  # s
    heat = math.sqrt(T_REF / kelvin)
    unit = volume * heat / v["sonic_conductance"]
    b = v["critical_pressure_ratio"]
    supply, on = v["supply_pressure"] + patm, v["switch_on_pressure"] + patm
    filling = unit * _charge(supply, patm, on, b)
    out = {
        "tube_volume": tube,
        "total_volume": 1000.0 * volume,
        "speed_of_sound": sound,
        "wave_time": 1000.0 * wave,
        "filling_time": 1000.0 * filling,
        "switch_on_delay": 1000.0 * (wave + filling),
        "air_per_signal": volume * v["supply_pressure"] / patm,
    }
    if v["switch_off_pressure"] is not None:
        emptying = unit * _discharge(patm, supply, v["switch_off_pressure"] + patm, b)
        out["emptying_time"] = 1000.0 * emptying
        out["switch_off_delay"] = 1000.0 * (wave + emptying)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic signal delay and volume of a tube",
        version="1.0.0",
        summary=(
            "Time from the switching of a pilot valve until the pressure at the other end of a tube is high "
            "enough to switch a valve or cylinder, the time until it has fallen again, the volume of the tube and "
            "the air it uses for each signal."
        ),
        keywords=(
            "pneumatic signal delay",
            "pilot line delay",
            "air tube volume",
            "long pilot tube switching time",
            "pneumatic tube dead volume",
            "气动信号延迟",
            "气管容积",
            "控制气管 延时",
            "先导气管太长",
            "气路死容积",
        ),
        inputs=(
            positive("tube_length", "Length of the tube.", "m", "L"),
            positive("tube_bore", "Inside diameter of the tube.", "mm", "d"),
            Param(
                "end_volume",
                "Volume behind the tube, such as the pilot chamber of the valve.",
                unit="cm**3",
                symbol="V_e",
                required=False,
                default=0.0,
                default_reason="tube alone",
                hard_min=0.0,
            ),
            gauge("supply_pressure", "Pressure of the signal air.", "p_1"),
            gauge("switch_on_pressure", "Pressure at which the valve at the end switches.", "p_e"),
            gauge(
                "switch_off_pressure",
                "Pressure at which it switches back, for the delay when the tube is emptied.",
                "p_a",
                required=False,
                hard_min_exclusive=True,
            ),
            positive(
                "sonic_conductance",
                "Sonic conductance C of pilot valve and tube together, see mechanical/F-9206.",
                "L/(s*bar)",
                "C",
            ),
            Param(
                "critical_pressure_ratio",
                "Critical pressure ratio b of valve and tube together.",
                symbol="b",
                hard_min=0.0,
                hard_max=0.99,
                soft_max=0.53,
                range_reason="0.528 is the value of an ideal nozzle; valves lie below it",
            ),
            Param(
                "air_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="reference temperature of ISO 6358",
                hard_min=-80.0,
                hard_max=200.0,
            ),
            ATMOSPHERE,
        ),
        checks=(
            Check(
                "supply_switches_valve",
                "hard",
                "The switching pressures must lie below the supply pressure.",
                lambda v: max(v["switch_on_pressure"], v["switch_off_pressure"] or 0.0) < v["supply_pressure"],
                hint="Check that the pressures were not swapped.",
            ),
        ),
        outputs=(
            Output("tube_volume", "Volume of the tube.", "cm**3", "V_R"),
            Output("total_volume", "Volume of the tube and what follows it.", "cm**3", "V"),
            Output("speed_of_sound", "Speed of sound in the air.", "m/s", "c"),
            Output("wave_time", "Time of the first pressure wave through the tube.", "ms", "t_c"),
            Output("filling_time", "Time to fill the volume up to the switching pressure.", "ms", "t_F"),
            Output("switch_on_delay", "Delay until the valve at the end switches.", "ms", "t_on"),
            Output("air_per_signal", "Free air for each signal.", "L", "V_N"),
            Output("emptying_time", "Time to empty the volume down to the switch-back pressure.", "ms", "t_E"),
            Output("switch_off_delay", "Delay until the valve switches back.", "ms", "t_off"),
        ),
        formulas=(
            "V_R = π·d²·L/4, V = V_R + V_e",
            "c = √(κ·R·T/M), κ = 1.4, t_c = L/c",
            "t_F = V/C·√(293.15 K/T)·∫ dp/(p_1·ψ(p/p_1)) from p_atm to p_e, absolute",
            "t_E = V/C·√(293.15 K/T)·∫ dp/(p·ψ(p_atm/p)) from p_a to p_1, absolute",
            "ψ = 1 below b, else √[1 − ((r − b)/(1 − b))²]",
            "t_on = t_c + t_F, t_off = t_c + t_E",
            "V_N = V·p_1/p_atm",
        ),
        assumptions=(
            ("The air keeps its temperature, and the resistance acts at the inlet of the volume."),
            ("The valve empties the tube with the same conductance as it fills it."),
        ),
        limitations=(
            (
                "In very long and narrow tubes the resistance is spread along the tube and the end follows later: "
                "measure the delay when it matters."
            ),
            ("The switching time of the valves themselves comes on top."),
        ),
        sources=(
            SIGNAL,
            ISO6358_PREVIEW,
            MATHWORKS_ISO6358,
        ),
        related=(
            "mechanical/F-9206",
            "mechanical/F-9210",
            "mechanical/F-9001",
        ),
        formula=_formula,
    )
)
