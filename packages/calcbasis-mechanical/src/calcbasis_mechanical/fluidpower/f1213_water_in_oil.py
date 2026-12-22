"""mechanical/F-1213 — water content and saturation of oil."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import KELVIN
from ._common import exactly_one
from ._oil import positive

CALC_ID = "mechanical/F-1213"

TREETECH = Source(
    title="Water solubility determination in oil by monitoring temperature, relative saturation and water content",
    publisher="Treetech",
    license_status="method_cited",
    url="https://sac-treetech.freshdesk.com/en/support/solutions/articles/69000799064-water-solubility-determination-in-oil-by-mo",
    note="Read for the form log(100·w/RS%) = A − B/T and the usual constants of mineral insulating oil, A = 7.0895 and "
    "B = 1567 with w in ppm.",
)
US10101313 = Source(
    title="Patent US 10,101,313 B2: condition of an insulating liquid from its water saturation",
    publisher="United States Patent and Trademark Office",
    license_status="method_cited",
    url="https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10101313",
    note="Read for the same relation with natural logarithms, w = RS/100·exp(A − B/T), and for finding B from two points.",
)

_POINTS = ("saturation_1", "saturation_temperature_1", "saturation_2", "saturation_temperature_2")


def _formula(v, ctx):
    given = [v[n] is not None for n in _POINTS]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: two saturation points need {', '.join(_POINTS)}.",
            hint="Leave all four out to use the two constants of the oil.",
        )
    kelvin = v["temperature"] + KELVIN
    if all(given):
        x1, x2 = (1.0 / (v[n] + KELVIN) for n in ("saturation_temperature_1", "saturation_temperature_2"))
        rise = math.log10(v["saturation_2"] / v["saturation_1"])
        if x1 == x2 or rise / (x1 - x2) <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the oil must hold more water at the higher of two different temperatures. No result is returned.",
                hint="Check that each saturation belongs to its own temperature.",
            )
        b = rise / (x1 - x2)
        a = math.log10(v["saturation_1"]) + b * x1
    else:
        a, b = v["constant_a"], v["constant_b"]

    def limit(temperature: float) -> float:
        power = a - b / temperature
        if power > 6.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the oil would hold more water than its own mass. No result is returned.",
                hint="Check the constants or the saturation points; the water content is in mg/kg.",
            )
        return 10.0**power

    full = limit(kelvin)
    if (
        exactly_one(CALC_ID, v, ("water_content", "relative_saturation"), "One follows from the other.")
        == "water_content"
    ):
        water = v["water_content"]
    else:
        water = v["relative_saturation"] * full
    out = {
        "saturation_content": full,
        "water_content_result": water,
        "relative_saturation_result": water / full,
        "free_water": max(0.0, water - full),
        "clouding_temperature": None,
        "constant_a_used": a,
        "constant_b_used": b,
    }
    gap = a - math.log10(water)
    if gap > 0.0 and b / gap < 1000.0:
        out["clouding_temperature"] = b / gap - KELVIN
    else:
        del out["clouding_temperature"]
    lowest = water - full
    if v["lowest_temperature"] is not None:
        cold = limit(v["lowest_temperature"] + KELVIN)
        out["cold_relative_saturation"] = water / cold
        out["cold_free_water"] = max(0.0, water - cold)
        lowest = max(lowest, water - cold)
    if v["oil_volume"] is not None:
        mass = v["oil_volume"] * v["density"] / 1000.0  # kg
        out["water_mass"] = water * mass / 1000.0
        out["free_water_mass"] = max(0.0, lowest) * mass / 1000.0
    if lowest > 1e-9 * water:
        ctx.warn("free_water", "Water falls out as drops: it rusts steel, wears pumps and can freeze in small bores.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water in oil: saturation, relative humidity and free water",
        version="1.0.0",
        summary=(
            "How much water an oil can dissolve at a temperature, the relative saturation from a water content in "
            "mg/kg or the other way round, the temperature at which the oil turns cloudy, and the free water when "
            "it cools down."
        ),
        keywords=(
            "water content of oil",
            "relative saturation of oil",
            "water saturation oil temperature",
            "free water in hydraulic oil",
            "ppm water in oil",
            "油中含水量",
            "油液含水率",
            "水饱和度",
            "溶解水 游离水",
            "油液乳化发白",
        ),
        inputs=(
            Param(
                "temperature",
                "Temperature of the oil at the measurement.",
                unit="degC",
                symbol="t",
                hard_min=-60.0,
                hard_max=150.0,
            ),
            positive("water_content", "Water content of the oil.", "mg/kg", "w", required=False, hard_max=1e6),
            Param(
                "relative_saturation",
                "Relative saturation shown by a sensor, between 0 and 1, or in percent with the unit %.",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "lowest_temperature",
                "Lowest temperature the oil comes to, for example after a stop.",
                unit="degC",
                symbol="t_k",
                required=False,
                hard_min=-60.0,
                hard_max=150.0,
            ),
            positive(
                "constant_a",
                "Constant A of the oil, for a content in mg/kg.",
                "1",
                "A",
                required=False,
                default=7.0895,
                default_reason="mineral oil without additives, Treetech",
                hard_max=20.0,
            ),
            positive(
                "constant_b",
                "Constant B of the oil.",
                "K",
                "B",
                required=False,
                default=1567.0,
                default_reason="mineral oil without additives, Treetech",
                hard_max=6000.0,
            ),
            positive(
                "saturation_1",
                "Instead of the constants: saturation of the oil at a first temperature.",
                "mg/kg",
                "w_1",
                required=False,
            ),
            Param(
                "saturation_temperature_1",
                "First temperature.",
                unit="degC",
                symbol="t_1",
                required=False,
                hard_min=-60.0,
                hard_max=150.0,
            ),
            positive("saturation_2", "Saturation at a second temperature.", "mg/kg", "w_2", required=False),
            Param(
                "saturation_temperature_2",
                "Second temperature.",
                unit="degC",
                symbol="t_2",
                required=False,
                hard_min=-60.0,
                hard_max=150.0,
            ),
            positive("oil_volume", "Volume of the oil, for the mass of the water.", "L", "V", required=False),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("saturation_content", "Water the oil can dissolve at the temperature.", "mg/kg", "w_s"),
            Output("water_content_result", "Water content.", "mg/kg", "w_x"),
            Output("relative_saturation_result", "Relative saturation; above 1 there is free water.", "1", "φ_x"),
            Output("free_water", "Free water at the temperature.", "mg/kg", "w_f"),
            Output("clouding_temperature", "Temperature at which the first water falls out.", "degC", "t_c"),
            Output("cold_relative_saturation", "Relative saturation at the lowest temperature.", "1", "φ_k"),
            Output("cold_free_water", "Free water at the lowest temperature.", "mg/kg", "w_k"),
            Output("water_mass", "All water in the oil volume.", "g", "m_w"),
            Output("free_water_mass", "Free water in the oil volume, at the colder of the temperatures.", "g", "m_f"),
            Output("constant_a_used", "Constant A used.", "1", "A_x"),
            Output("constant_b_used", "Constant B used.", "K", "B_x"),
        ),
        formulas=(
            "log₁₀ w_s = A_x − B_x/T, T = t + 273.15, w_s in mg/kg",
            "φ_x = w_x/w_s",
            "w_f = max(0, w_x − w_s)",
            "t_c = B_x/(A_x − log₁₀ w_x) − 273.15",
            "B_x = log₁₀(w_2/w_1)/(1/T_1 − 1/T_2), A_x = log₁₀ w_1 + B_x/T_1",
            "m_w = w_x·ρ·V, m_f = max(w_f, w_k)·ρ·V",
        ),
        assumptions=(("The oil is in balance: water had time to dissolve or to fall out."),),
        limitations=(
            (
                "Hydraulic and gear oils with additives, ester oils and aged oils hold much more water than the "
                "default: use two saturation points of your oil."
            ),
            ("Emulsified water in detergent oils (HLP-D) is not covered."),
        ),
        sources=(
            TREETECH,
            US10101313,
        ),
        related=(
            "mechanical/F-1201",
            "mechanical/F-7002",
            "mechanical/F-7008",
            "mechanical/F-9003",
        ),
        formula=_formula,
    )
)
