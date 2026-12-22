"""mechanical/F-7202 — choice of an air-oil cooler."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._heat import HEAT_CAPACITY, HEAT_DENSITY
from ._oil import positive

HANSA_FLEX_COOLER = Source(
    title="Technical information: oil-air coolers",
    publisher="HANSA-FLEX",
    license_status="method_cited",
    url="https://www.hansa-flex.de/fileadmin/hansaflex/Technical_Information/English/TI-OEl-Luft-Kuehler_EN_web.pdf",
    note="Read for the definition of the specific cooling capacity in kW/°C with the inlet temperature of the oil and the "
    "temperature of the air, and for the example of 60 °C and 20 °C. The formula itself is a picture.",
)

CALC_ID = "mechanical/F-7202"


def _formula(v, ctx):
    oil, air, heat = v["oil_temperature"], v["air_temperature"], v["heat"]
    gap = oil - air
    if gap <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the oil ({oil:g} °C) must be warmer than the air ({air:g} °C). No result is returned.",
            hint="An air cooler cannot bring the oil below the temperature of the air; use cold water or a chiller.",
        )
    need = heat * (1.0 + v["reserve"]) / gap
    out = {"temperature_difference": gap, "needed_specific_cooling": need}
    flow = v["oil_flow"]
    if flow is not None:
        drop = heat / (v["density"] * v["specific_heat"] * flow / 6.0e7)
        out["oil_temperature_drop"] = drop
        if drop > gap * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the oil would leave the cooler colder than the air comes in. No result is returned.",
                hint="More oil has to flow through the cooler for this heat.",
            )
    have = v["specific_cooling"]
    if have is not None:
        out["cooling_capacity"] = have * gap
        out["capacity_ratio"] = have / need
        out["settled_oil_temperature"] = air + heat / have
        out["highest_air_temperature"] = oil - heat / have
        if have < need * (1.0 - 1e-9):
            ctx.warn("cooler_too_small", "The cooler is smaller than needed: the oil gets hotter than allowed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air-oil cooler selection from the specific cooling capacity",
        version="1.0.0",
        summary=(
            "Specific cooling capacity in kW per degree an air-oil cooler must have for a heat load, an allowed "
            "oil temperature and the warmest air, and for a given cooler the temperature at which the oil settles "
            "and the warmest air it can stand."
        ),
        keywords=(
            "air oil cooler selection",
            "specific cooling capacity kW/K",
            "hydraulic oil cooler size",
            "oil cooler ambient temperature",
            "entering temperature difference cooler",
            "风冷却器 选型",
            "风冷 液压油 散热器",
            "比冷却功率",
            "风冷器 油温 气温",
            "冷却器 环境温度",
        ),
        inputs=(
            positive("heat", "Heat the cooler has to take away.", "kW", "P"),
            Param(
                "oil_temperature",
                "Highest allowed temperature of the oil where it enters the cooler.",
                unit="degC",
                symbol="T_o",
                hard_min=-60.0,
                hard_max=300.0,
            ),
            Param(
                "air_temperature",
                "Temperature of the warmest air that reaches the cooler.",
                unit="degC",
                symbol="T_a",
                hard_min=-60.0,
                hard_max=150.0,
            ),
            Param(
                "reserve",
                "Extra capacity for dirt on the fins, as a share.",
                symbol="x_r",
                required=False,
                default=0.0,
                default_reason="no reserve asked for",
                hard_min=0.0,
                hard_max=5.0,
            ),
            positive("oil_flow", "Oil flow through the cooler.", "L/min", "Q", required=False),
            positive(
                "specific_cooling",
                "Specific cooling capacity of a cooler from its curve, at the oil flow.",
                "kW/K",
                "P_s",
                required=False,
            ),
            HEAT_DENSITY,
            HEAT_CAPACITY,
        ),
        outputs=(
            Output("needed_specific_cooling", "Specific cooling capacity the cooler must have.", "kW/K", "P_n"),
            Output("temperature_difference", "Oil at the inlet over the air.", "delta_degC", "ΔT"),
            Output("oil_temperature_drop", "Cooling of the oil on its way through.", "delta_degC", "ΔT_o"),
            Output("cooling_capacity", "Heat the given cooler takes away at these temperatures.", "kW", "P_c"),
            Output("capacity_ratio", "Capacity of the given cooler over that needed.", "1", "x_P"),
            Output("settled_oil_temperature", "Oil temperature at the inlet once it has settled.", "degC", "T_s"),
            Output("highest_air_temperature", "Warmest air at which the oil stays at its limit.", "degC", "T_amax"),
        ),
        formulas=(
            "ΔT = T_o − T_a",
            "P_n = P·(1 + x_r)/ΔT",
            "ΔT_o = P/(ρ·c·Q)",
            "P_c = P_s·ΔT, x_P = P_s/P_n",
            "T_s = T_a + P/P_s",
            "T_amax = T_o − P/P_s",
        ),
        assumptions=(
            (
                "The capacity of a cooler grows in proportion to the difference between the oil at the inlet and "
                "the air."
            ),
        ),
        limitations=(
            (
                "The specific capacity depends on the oil flow, the fan and the oil: read it from the curve of "
                "the maker at the flow in question."
            ),
            ("Warm air from the machine that is drawn in again counts as air temperature."),
            ("Cold, thick oil needs a bypass valve around the cooler."),
        ),
        sources=(
            HANSA_FLEX_COOLER,
            MECHANICS,
        ),
        related=(
            "mechanical/F-7105",
            "mechanical/F-7101",
            "mechanical/F-7206",
            "mechanical/F-7204",
        ),
        formula=_formula,
    )
)
