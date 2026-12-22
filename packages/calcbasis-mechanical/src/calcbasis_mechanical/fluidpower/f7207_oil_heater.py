"""mechanical/F-7207 — heater power and warm-up time of a hydraulic tank."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS, exactly_one
from ._heat import HAWE_OIL, HEAT_CAPACITY, HEAT_DENSITY
from ._oil import positive

CALC_ID = "mechanical/F-7207"

PMT_HEATER = Source(
    title="How to heat hydraulic oil without 'cracking' it",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/hydraulics-at-work/article/21886513/"
    "how-to-heat-hydraulic-oil-without-cracking-it",
    note="Read for the rule kW = L × °C/(35 × min), which is this formula with 1.71 kJ/(L·K), and for the largest "
    "surface load of a heater in oil, 0.7 W/cm².",
)


def _formula(v, ctx):
    rise = v["target_temperature"] - v["start_temperature"]
    if rise <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the target temperature must be above the start temperature.",
            hint="Check that the two temperatures were not swapped.",
        )
    energy = v["density"] * v["specific_heat"] * v["oil_volume"] / 1000.0 * rise / 1000.0  # kJ
    loss = v["heat_loss"]
    which = exactly_one(
        CALC_ID,
        v,
        ("heating_time", "heater_power"),
        "Give the time to get the power, or the power of a heater to get the time.",
    )
    out = {"heat_energy": energy / 3600.0}
    if which == "heating_time":
        power = energy / (60.0 * v["heating_time"]) + loss
        out["required_power"] = power
    else:
        power = v["heater_power"]
        if power <= loss:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the heater ({power:g} kW) does not make up for the heat loss ({loss:g} kW); the oil does "
                "not reach the target. No result is returned.",
                hint="Use a stronger heater or insulate the tank.",
            )
        out["warm_up_time"] = energy / (power - loss) / 60.0
    out["heater_surface"] = 1000.0 * power / v["surface_load"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic tank heater power and warm-up time",
        version="1.0.0",
        summary=(
            "Electric heater power that warms the oil of a hydraulic tank in a given time, P = ρ·c·V·ΔT/t plus the "
            "heat lost, or the time a given heater takes. Also the heater surface that keeps the oil from burning on "
            "the element."
        ),
        keywords=(
            "tank heater",
            "oil heater",
            "immersion heater",
            "warm-up time",
            "cold start",
            "heating oil",
            "油箱加热器",
            "加热功率",
            "油液加热",
            "升温时间",
            "冷启动",
            "电加热",
        ),
        inputs=(
            positive("oil_volume", "Oil in the tank.", "L", "V"),
            Param("start_temperature", "Temperature of the cold oil.", unit="degC", symbol="T_1"),
            Param("target_temperature", "Temperature the oil should reach.", unit="degC", symbol="T_2"),
            positive(
                "heating_time",
                "Time allowed. Give this or the heater power. An hour or more is gentle on the oil.",
                "min",
                "t",
                required=False,
            ),
            positive("heater_power", "Power of the heater. Give this or the time.", "kW", "P", required=False),
            Param(
                "heat_loss",
                "Heat the tank loses while it warms up, average.",
                unit="kW",
                symbol="P_v",
                required=False,
                default=0.0,
                default_reason="losses left out; they matter with a long heating time in the cold",
                hard_min=0.0,
            ),
            positive(
                "surface_load",
                "Largest heat flux at the surface of the heater.",
                "W/cm**2",
                "q",
                required=False,
                default=0.7,
                default_reason="highest value for hydraulic oil in the Power & Motion article",
                soft_max=2.0,
                range_reason="water heaters with about 6 W/cm² burn the oil",
            ),
            HEAT_DENSITY,
            HEAT_CAPACITY,
        ),
        outputs=(
            Output("required_power", "Heater power for the time given.", "kW", "P"),
            Output("warm_up_time", "Time the given heater takes.", "min", "t"),
            Output("heat_energy", "Heat that goes into the oil.", "kWh", "E"),
            Output("heater_surface", "Smallest surface of the heater.", "cm**2", "A_h"),
        ),
        formulas=(
            "E = ρ·c·V·(T_2 − T_1)",
            "P = E/t + P_v",
            "t = E/(P − P_v)",
            "A_h = P/q",
        ),
        assumptions=(
            "The oil is stirred, so that it has one temperature. The steel of the tank is not included; add its mass "
            "as extra oil volume when it counts.",
        ),
        limitations=(
            "Cold, thick oil moves slowly around the heater and can burn although the average is right: circulate it.",
        ),
        sources=(PMT_HEATER, HAWE_OIL, MECHANICS),
        related=("mechanical/F-7105", "mechanical/F-7101"),
        formula=_formula,
    )
)
