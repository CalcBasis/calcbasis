"""mechanical/F-7103 — temperature rise of oil that loses pressure without doing work."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import MECHANICS, pressure
from ._oil import ESPOSITO_HEAT, SULLIVAN_12, positive

CALC_ID = "mechanical/F-7103"

LEE = Source(
    title="Temperature rise in hydraulic fluids",
    publisher="The Lee Company",
    license_status="method_cited",
    url="https://www.theleeco.com/engineering/lohm-laws-working-with-liquids/temperature-rise-in-hydraulic-fluids",
    note="Read for the relation in US units and its worked example (MIL-H-83282 at 2500 psi).",
)


def _formula(v, ctx):
    dp = v["pressure_drop"]
    rise = dp * 1e5 / (v["density"] * v["specific_heat"])
    out = {"temperature_rise": rise, "rise_per_100_bar": 1e7 / (v["density"] * v["specific_heat"])}
    if v["inlet_temperature"] is not None:
        out["outlet_temperature"] = v["inlet_temperature"] + rise
    if v["flow"] is not None:
        out["heat"] = v["flow"] * dp / 600.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oil temperature rise across a relief valve or throttle",
        version="1.0.0",
        summary=(
            "Temperature rise of hydraulic oil that drops in pressure across a relief valve, throttle or leak "
            "without doing work, ΔT = Δp/(ρ·c). About 6 °C for every 100 bar with mineral oil. With the flow it also "
            "gives the heat the cooler has to take away."
        ),
        keywords=(
            "temperature rise",
            "oil heating",
            "relief valve",
            "throttling",
            "heat generation",
            "pressure drop",
            "oil temperature",
            "油温升高",
            "节流温升",
            "溢流阀发热",
            "液压油发热",
            "温升",
        ),
        inputs=(
            pressure("pressure_drop", "Pressure drop without work.", "Δp"),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=895.0,
                default_reason="oil of the worked example of Esposito",
            ),
            positive(
                "specific_heat",
                "Specific heat capacity of the oil.",
                "J/(kg*K)",
                "c",
                required=False,
                default=1800.0,
                default_reason="oil of the worked example of Esposito",
                soft_min=1000.0,
                soft_max=4500.0,
                range_reason="oils lie near 1800 to 2100 J/(kg·K) and water at 4180; check the unit",
            ),
            Param(
                "inlet_temperature",
                "Oil temperature before the pressure drop.",
                unit="degC",
                symbol="T_1",
                required=False,
            ),
            positive("flow", "Flow across the pressure drop, for the heat.", "L/min", "Q", required=False),
        ),
        outputs=(
            Output("temperature_rise", "Temperature rise of the oil.", "delta_degC", "ΔT"),
            Output("rise_per_100_bar", "Temperature rise for each 100 bar.", "delta_degC", "ΔT_100"),
            Output("outlet_temperature", "Oil temperature behind the valve (with the inlet).", "degC", "T_2"),
            Output("heat", "Heat set free in the oil (with the flow).", "kW", "P_v"),
        ),
        formulas=("ΔT = Δp/(ρ·c)", "ΔT_100 = 100 bar/(ρ·c)", "T_2 = T_1 + ΔT", "P_v = Q·Δp"),
        assumptions=("All the lost pressure energy stays in the oil; nothing goes to the housing or the air.",),
        limitations=(
            "The rise is for one pass. The tank temperature follows from the heat balance of the whole system.",
            "The cooling of the oil by its own expansion is left out, so the real rise is a little smaller.",
        ),
        sources=(ESPOSITO_HEAT, LEE, SULLIVAN_12, MECHANICS),
        related=("mechanical/F-1003", "mechanical/F-1401", "mechanical/F-4002"),
        formula=_formula,
    )
)
