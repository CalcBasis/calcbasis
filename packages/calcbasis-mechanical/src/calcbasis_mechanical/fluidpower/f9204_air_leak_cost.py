"""mechanical/F-9204 — air lost through leaks and what it costs."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._air import GAS_CONSTANT, KELVIN, M_AIR, gauge
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-9204"
KAPPA = 1.4

NREL_LEAKS = Source(
    title="Minimize compressed air leaks (Compressed Air Tip Sheet 3)",
    publisher="U.S. Department of Energy, Industrial Technologies Program",
    license_status="public_domain",
    url="https://nrel.gov/docs/fy01osti/28008.pdf",
    note="Read for the table of leak rates (104 cfm through 1/4 in at 100 psig), the factors 0.97 for well-rounded and "
    "0.61 for sharp-edged holes, 18 kW per 100 cfm and the worked cost example.",
)
GAS_DYNAMICS = Source(
    title="CalcBasis derivation from isentropic flow of an ideal gas through a nozzle",
    license_status="own_derivation",
    note="With a coefficient of 1 it gives the leak table of the tip sheet within 1 % from 70 to 125 psig.",
)


def _formula(v, ctx):
    patm = v["atmospheric_pressure"]
    p1 = v["pressure"] + patm
    ratio = max(patm / p1, (2.0 / (KAPPA + 1.0)) ** (KAPPA / (KAPPA - 1.0)))
    psi = math.sqrt(2.0 * KAPPA / (KAPPA - 1.0) * (ratio ** (2.0 / KAPPA) - ratio ** ((KAPPA + 1.0) / KAPPA)))
    gas = GAS_CONSTANT / M_AIR
    temperature = v["air_temperature"] + KELVIN
    area = math.pi / 4.0 * (v["hole_diameter"] / 1000.0) ** 2
    mass = v["hole_count"] * v["discharge_coefficient"] * area * p1 * 1e5 * psi / math.sqrt(gas * temperature)
    flow = 60.0 * mass * gas * temperature / (patm * 1e5)  # m³/min of free air at the same temperature
    power = flow * v["specific_power"]
    out = {"leak_flow": 1000.0 * flow, "compressor_power": power}
    if v["hours_per_year"] is not None:
        out["annual_energy"] = power * v["hours_per_year"]
        if v["energy_price"] is not None:
            out["annual_cost"] = out["annual_energy"] * v["energy_price"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressed air leak: flow and yearly cost",
        version="1.0.0",
        summary=(
            "Free air lost through a hole of given size in a compressed air system, the compressor power it takes and "
            "what it costs in a year. Nozzle flow with the coefficients of the US Department of Energy tip sheet "
            "(0.61 for a sharp-edged hole)."
        ),
        keywords=(
            "compressed air leak",
            "leak cost",
            "air leakage",
            "hole diameter",
            "energy cost",
            "compressor energy",
            "leak rate",
            "压缩空气漏气",
            "漏气量",
            "漏气成本",
            "漏气费用",
            "节能",
        ),
        inputs=(
            positive("hole_diameter", "Diameter of the hole.", "mm", "d"),
            gauge("pressure", "Pressure in the pipe.", "p"),
            Param(
                "discharge_coefficient",
                "Coefficient of the hole: 0.61 sharp-edged, 0.97 well rounded.",
                symbol="C_d",
                required=False,
                default=0.61,
                default_reason="sharp-edged hole, tip sheet of the US Department of Energy",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "hole_count",
                "Number of such holes.",
                symbol="z",
                whole=True,
                required=False,
                default=1,
                default_reason="one hole",
                hard_min=1.0,
            ),
            positive(
                "specific_power",
                "Electric power of the compressor for each m³/min of free air.",
                "kW/(m**3/min)",
                "e",
                required=False,
                default=6.357,
                default_reason="18 kW per 100 cfm, tip sheet of the US Department of Energy",
            ),
            positive("hours_per_year", "Hours per year under pressure.", "h", "t", required=False),
            positive(
                "energy_price",
                "Price of a kilowatt-hour, in any currency, as a plain number.",
                "1",
                "k",
                required=False,
            ),
            Param(
                "air_temperature",
                "Temperature of the air in the pipe.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="usual room temperature",
                hard_min=-KELVIN,
                hard_min_exclusive=True,
                soft_min=-20.0,
                soft_max=80.0,
                range_reason="usual temperature of compressed air pipes; check the unit",
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("leak_flow", "Free air lost, all holes.", "L/min", "Q"),
            Output("compressor_power", "Electric power for this air.", "kW", "P"),
            Output("annual_energy", "Energy in a year.", "kWh", "E"),
            Output("annual_cost", "Cost in a year, in the currency of the price.", "1", "C_a"),
        ),
        formulas=(
            "r = max[p_atm/(p + p_atm), 0.5283]",
            "ψ = √{2·κ/(κ − 1)·[r^(2/κ) − r^((κ+1)/κ)]}, κ = 1.4",
            "Q = z·C_d·π/4·d²·(p + p_atm)/p_atm·ψ·√(R_a·T)",
            "P = e·Q",
            "E = P·t",
            "C_a = k·E",
        ),
        assumptions=(
            "The hole blows into the open air. The free air is counted at the temperature of the air in the pipe.",
            "The compressor saves the full specific power when the leak is closed, as with a well-controlled plant.",
        ),
        limitations=(
            "Real leaks at threads and seals are not round holes; measure the whole loss by the running time of the "
            "compressor when nothing is in use.",
        ),
        sources=(NREL_LEAKS, GAS_DYNAMICS),
        related=("mechanical/F-9303", "mechanical/F-9103", "mechanical/P-408"),
        formula=_formula,
    )
)
