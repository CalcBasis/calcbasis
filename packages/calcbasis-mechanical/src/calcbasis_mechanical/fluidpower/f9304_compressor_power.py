"""mechanical/F-9304 — power to compress air: isothermal, isentropic and with stages."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._air import ATLAS_COPCO, ESPOSITO_AIR, KELVIN, gauge
from ._common import efficiency
from ._oil import positive

CALC_ID = "mechanical/F-9304"

STAGES = Source(
    title="Step by step derivation of the optimum multistage compression ratio and an application case",
    publisher="Entropy, MDPI (PubMed Central PMC7517211)",
    license_status="method_cited",
    url="https://pmc.ncbi.nlm.nih.gov/articles/PMC7517211/",
    note="Read for the work of n stages with the same pressure ratio and cooling back to the intake temperature. The "
    "printed numbers of its methane example do not follow from the formula and are not used.",
)


def _formula(v, ctx):
    p1, k, z = v["intake_pressure"], v["isentropic_exponent"], v["stages"]
    ratio = (v["discharge_pressure"] + p1) / p1
    base = p1 * v["free_air_flow"] / 0.6  # bar·m³/min -> kW
    stage = ratio ** (1.0 / z)
    rise = stage ** ((k - 1.0) / k)
    isothermal = base * math.log(ratio)
    isentropic = base * z * k / (k - 1.0) * (rise - 1.0)
    shaft = isentropic / v["compressor_efficiency"]
    electric = shaft / v["motor_efficiency"]
    return {
        "shaft_power": shaft,
        "electric_power": electric,
        "specific_power": electric / v["free_air_flow"],
        "isentropic_power": isentropic,
        "isothermal_power": isothermal,
        "stage_ratio": stage,
        "discharge_temperature": (v["intake_temperature"] + KELVIN) * rise - KELVIN,
        "pressure_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Air compressor power: isothermal, isentropic and multistage",
        version="1.0.0",
        summary=(
            "Shaft and electric power of an air compressor from its free air delivery and pressure, with the isentropic "
            "work of one or several cooled stages, the isothermal work as the lower limit, the specific power and the "
            "ideal discharge temperature."
        ),
        keywords=(
            "compressor power",
            "isentropic compression",
            "isothermal compression",
            "specific power",
            "multistage compression",
            "intercooling",
            "kW per m3/min",
            "空压机功率",
            "比功率",
            "等熵压缩",
            "等温压缩",
            "多级压缩",
            "级间冷却",
        ),
        inputs=(
            positive("free_air_flow", "Free air delivery, at the state of the intake.", "m**3/min", "Q"),
            gauge("discharge_pressure", "Pressure behind the compressor, over the pressure at the intake.", "p_2"),
            efficiency(
                "compressor_efficiency",
                "Isentropic efficiency of the compressor with its drive losses: isentropic over shaft power.",
                "η_c",
            ),
            efficiency(
                "motor_efficiency",
                "Efficiency of the electric motor.",
                "η_m",
                required=False,
                default=1.0,
                default_reason="loss of the motor left out",
            ),
            Param(
                "stages",
                "Number of stages with cooling between them.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one stage",
                hard_min=1.0,
                hard_max=6.0,
                whole=True,
            ),
            positive(
                "intake_pressure",
                "Absolute pressure at the intake.",
                "bar",
                "p_1",
                required=False,
                default=1.0,
                default_reason="1 bar absolute, as for free air delivery in data sheets",
            ),
            Param(
                "intake_temperature",
                "Temperature at the intake.",
                unit="degC",
                symbol="T_1",
                required=False,
                default=20.0,
                default_reason="usual reference of data sheets",
                hard_min=-KELVIN,
                hard_min_exclusive=True,
                soft_min=-40.0,
                soft_max=60.0,
                range_reason="unusual for intake air; check the unit",
            ),
            Param(
                "isentropic_exponent",
                "Isentropic exponent of the gas.",
                symbol="κ",
                required=False,
                default=1.4,
                default_reason="air",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1.7,
            ),
        ),
        outputs=(
            Output("shaft_power", "Power at the shaft of the compressor.", "kW", "P_s"),
            Output("electric_power", "Power taken by the motor.", "kW", "P_e"),
            Output("specific_power", "Electric power for 1 m³/min of free air.", "kW*min/m**3", "e"),
            Output("isentropic_power", "Isentropic power of the stages.", "kW", "P_is"),
            Output("isothermal_power", "Isothermal power, the lower limit.", "kW", "P_it"),
            Output("stage_ratio", "Pressure ratio of each stage.", "1", "r_z"),
            Output("discharge_temperature", "Ideal temperature behind each stage, without cooling.", "degC", "T_2"),
            Output("pressure_ratio", "Pressure ratio of the whole compression.", "1", "r", intermediate=True),
        ),
        formulas=(
            "r = (p_2 + p_1)/p_1, r_z = r^(1/z)",
            "P_it = p_1·Q·ln r",
            "P_is = z·κ/(κ − 1)·p_1·Q·[r_z^((κ − 1)/κ) − 1]",
            "P_s = P_is/η_c, P_e = P_s/η_m",
            "e = P_e/Q",
            "T_2 = T_1·r_z^((κ − 1)/κ), T in kelvin",
        ),
        assumptions=(
            "Ideal gas; every stage has the same pressure ratio and starts at the intake temperature.",
            "The discharge pressure is counted from the pressure at the intake.",
        ),
        limitations=(
            "The real discharge temperature is higher in a dry compressor and lower in one with oil injection.",
            "For buying a compressor use the measured specific power of its data sheet.",
        ),
        sources=(ESPOSITO_AIR, ATLAS_COPCO, STAGES),
        related=("mechanical/F-9302", "mechanical/F-9204", "mechanical/F-9001", "mechanical/F-6001"),
        formula=_formula,
    )
)
