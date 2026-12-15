"""mechanical/P-420 — gas inventory (line pack) of a pipeline section."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER
from .p401_gas_density_flow import GAS_LAW, MOLAR_MASS, REFERENCES, T0, TEMPERATURE, R

CALC_ID = "mechanical/P-420"

AVERAGE_PRESSURE = Source(
    title="Average pressure in a flowing gas line, p_avg = (2/3)·(p₁ + p₂ − p₁·p₂/(p₁ + p₂))",
    license_status="own_derivation",
    note="In steady isothermal flow p² falls linearly along the line, p(x)² = p₁² − (p₁² − p₂²)·x/L. Averaging "
    "p(x) over the length gives (2/3)·(p₁³ − p₂³)/(p₁² − p₂²), which is the expression above. The same formula "
    "is given in gas pipeline texts, which were not consulted; the derivation is checked numerically in the "
    "validation cases.",
)


def average_pressure(p1: float, p2: float) -> float:
    return 2.0 / 3.0 * (p1 + p2 - p1 * p2 / (p1 + p2))


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    volume = math.pi / 4.0 * d**2 * v["length"] * 1e3
    p1 = v["inlet_pressure"]
    p2 = v["outlet_pressure"] if v["outlet_pressure"] is not None else p1
    if p2 > p1:
        raise CalcError(
            "invalid_value",
            "The outlet pressure is above the inlet pressure.",
            hint="Give the higher pressure as inlet_pressure; leave outlet_pressure out for a shut-in section.",
        )
    p_avg = average_pressure(p1, p2)
    z = v["compressibility_factor"]
    temp_k = v["temperature"] + T0
    ref_temp, ref_p = REFERENCES[v["reference_conditions"]]
    standard = volume * (p_avg / ref_p) * ((ref_temp + T0) / temp_k) / z
    out = {"geometric_volume": volume, "average_pressure": p_avg, "standard_volume": standard}
    if v["molar_mass"] is not None:
        out["gas_mass"] = p_avg * 1e3 * volume * v["molar_mass"] * 1e-3 / (z * R * temp_k)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pipeline line pack",
        version="1.0.0",
        summary=(
            "Quantity of gas held in a pipeline section: the geometric volume, the average pressure of a "
            "flowing line, and the contained gas as a volume at stated reference conditions, "
            "V_n = V·(p_avg/p_n)·(T_n/T)/Z, and as a mass."
        ),
        keywords=(
            "line pack",
            "pipeline gas inventory",
            "gas stored in pipeline",
            "average pressure gas pipeline",
            "blowdown volume",
            "管存量",
            "管道储气量",
            "平均压力",
        ),
        inputs=(
            DIAMETER,
            Param(
                "length",
                "Length of the pipeline section.",
                unit="km",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_pressure",
                "Absolute pressure at the upstream end; for a shut-in section, the settled pressure.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure at the downstream end of a flowing line. Leave out for a shut-in section "
                "at uniform pressure.",
                unit="kPa",
                symbol="p_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            TEMPERATURE,
            Param(
                "compressibility_factor",
                "Compressibility factor Z of the gas at the average pressure and the gas temperature. No "
                "default: at pipeline pressures natural gas is typically 0.85 to 0.95, and taking 1 "
                "understates the inventory by the same proportion.",
                symbol="Z",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.2,
                soft_max=1.5,
                range_reason="Z of common gases lies between about 0.2 and 1.5; check the value.",
            ),
            Param(
                "reference_conditions",
                "Base temperature and absolute pressure the volume is stated at. No default: 0 °C, 15 °C, 20 °C "
                "and 60 °F are all in use.",
                kind="choice",
                choices=tuple(REFERENCES),
            ),
            Param(
                MOLAR_MASS.name,
                "Molar mass of the gas, to get the mass (pipeline natural gas is about 16 to 20 g/mol). Optional.",
                unit="g/mol",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("standard_volume", "Gas content as a volume at the reference conditions.", "m**3", "V_n"),
            Output("gas_mass", "Mass of gas in the section.", "kg", "m"),
            Output("average_pressure", "Average absolute pressure in the section.", "kPa", "p_avg"),
            Output("geometric_volume", "Internal volume of the section.", "m**3", "V", intermediate=True),
        ),
        formulas=(
            "V = (π/4)·d²·L",
            "p_avg = (2/3)·(p₁ + p₂ − p₁·p₂/(p₁ + p₂))",
            "V_n = V·(p_avg/p_n)·(T_n/T)/Z",
            "m = p_avg·V·M/(Z·R·T)",
        ),
        assumptions=(
            "One temperature and one compressibility factor for the whole section, taken at the average pressure.",
            "The gas behaves ideally at the reference conditions (Z_n = 1).",
            "Steady flow for the average pressure; a shut-in section is at uniform pressure.",
        ),
        limitations=(
            "Long lines with a large pressure drop or temperature change should be split into sections, "
            "each with its own Z and temperature.",
            "Usable line pack is the difference between two such inventories, at the highest and lowest "
            "operating pressure profiles; run the calculation twice.",
            "Liquids in the line are not accounted for.",
        ),
        sources=(GAS_LAW, AVERAGE_PRESSURE),
        related=("mechanical/P-401", "mechanical/P-409", "mechanical/P-405"),
        formula=_formula,
    )
)
