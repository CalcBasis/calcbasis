"""mechanical/D-3309 — surface and length of a scraped surface crystallizer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, positive, scope_error

CALC_ID = "mechanical/D-3309"


def _formula(v, ctx):
    t1, t2, k1, k2 = (v[n] for n in ("feed_temperature", "end_temperature", "coolant_inlet", "coolant_outlet"))
    if t2 >= t1 or k2 < k1:
        raise scope_error(CALC_ID, "the slurry must cool down and the coolant warm up.", "Check the temperatures.")
    warm, cold = t1 - k2, t2 - k1
    if warm <= 0.0 or cold <= 0.0:
        raise scope_error(CALC_ID, "the coolant would be warmer than the slurry at one end.", "Use a colder coolant.")
    mean = warm if abs(warm - cold) <= 1e-9 * warm else (warm - cold) / math.log(warm / cold)
    cooling = v["feed_flow"] * v["specific_heat"] / 1000.0 * (t1 - t2) / 3600.0
    crystal = v["crystal_rate"] * v["heat_of_crystallization"] / 3600.0
    duty = cooling + crystal + v["scraper_power"]
    if duty <= 0.0:
        raise scope_error(CALC_ID, "no heat has to be removed.", "Check heat_of_crystallization.")
    area = 1000.0 * duty / (v["coefficient"] * mean)
    diameter = v["pipe_diameter"] / 1000.0
    length = area / (math.pi * diameter)
    out = {
        "area": area,
        "total_length": length,
        "units": math.ceil(length / v["unit_length"] - 1e-9),
        "heat_duty": duty,
        "crystallization_heat": crystal,
        "mean_difference": mean,
        "holding_time": 60.0 * math.pi / 4.0 * diameter**2 * length * v["slurry_density"] / v["feed_flow"],
    }
    if k2 > k1:
        out["coolant_flow"] = 3600.0 * duty / (v["coolant_specific_heat"] / 1000.0 * (k2 - k1))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Scraped surface crystallizer: area and length",
        version="1.0.0",
        summary=(
            "Cooling surface, length and number of pipe units of a crystallizer whose wall is kept clean by "
            "scrapers, with the heat of crystallization, the power of the scrapers and the coolant flow."
        ),
        keywords=(
            "scraped surface crystallizer",
            "scraped surface heat exchanger",
            "double pipe crystallizer",
            "wax crystallization",
            "cooling crystallizer length",
            "刮面结晶器",
            "刮板冷却结晶器",
            "套管结晶器",
            "冷却面积",
            "结晶器长度",
        ),
        inputs=(
            positive("feed_flow", "Slurry that passes through.", "kg/h", "F"),
            positive("specific_heat", "Specific heat of the slurry.", "J/(kg*K)", "c_L"),
            Param(
                "feed_temperature",
                "Temperature at the inlet.",
                unit="degC",
                symbol="t_1",
                hard_min=-50.0,
                hard_max=300.0,
            ),
            Param(
                "end_temperature",
                "Temperature at the outlet.",
                unit="degC",
                symbol="t_2",
                hard_min=-50.0,
                hard_max=300.0,
            ),
            Param("crystal_rate", "Crystals formed.", unit="kg/h", symbol="P_c", hard_min=0.0),
            Param(
                "heat_of_crystallization",
                "Heat set free per kg of crystals. Negative if crystallizing takes up heat.",
                unit="kJ/kg",
                symbol="r_c",
            ),
            Param(
                "scraper_power",
                "Power of the scrapers, all of which warms the slurry.",
                unit="kW",
                symbol="P_s",
                required=False,
                default=0.0,
                default_reason="scrapers not counted",
                hard_min=0.0,
            ),
            Param(
                "coolant_inlet",
                "Temperature of the coolant at its inlet, where the slurry leaves.",
                unit="degC",
                symbol="t_3",
                hard_min=-50.0,
                hard_max=300.0,
            ),
            Param(
                "coolant_outlet",
                "Temperature of the coolant at its outlet.",
                unit="degC",
                symbol="t_4",
                hard_min=-50.0,
                hard_max=300.0,
            ),
            positive("coefficient", "Overall heat transfer coefficient, from a test or the maker.", "W/(m**2*K)", "U"),
            positive("pipe_diameter", "Inner diameter of the scraped pipe.", "mm", "d_i"),
            positive("unit_length", "Scraped length of one unit.", "m", "L_u"),
            positive(
                "slurry_density",
                "Density of the slurry.",
                "kg/m**3",
                "ρ",
                required=False,
                default=1000.0,
                default_reason="only the holding time depends on it",
            ),
            positive(
                "coolant_specific_heat",
                "Specific heat of the coolant.",
                "J/(kg*K)",
                "c_K",
                required=False,
                default=4186.0,
                default_reason="water",
            ),
        ),
        outputs=(
            Output("area", "Cooling surface.", "m**2", "A"),
            Output("total_length", "Scraped length in all.", "m", "L_t"),
            Output("units", "Units in series.", "1", "n_u"),
            Output("heat_duty", "Heat to remove.", "kW", "q"),
            Output("crystallization_heat", "Part of it from the crystals.", "kW", "q_c"),
            Output("mean_difference", "Mean temperature difference in counterflow.", "delta_degC", "Δt_m"),
            Output("holding_time", "Holding time in the pipes, shaft not deducted.", "min", "t_h"),
            Output("coolant_flow", "Coolant.", "kg/h", "G_K"),
        ),
        formulas=(
            "q_c = P_c·r_c/3600, q = F·c_L/1000·(t_1 − t_2)/3600 + q_c + P_s",
            "Δt_m = [(t_1 − t_4) − (t_2 − t_3)]/ln[(t_1 − t_4)/(t_2 − t_3)]",
            "A = 1000·q/(U·Δt_m)",
            "L_t = 1000·A/(π·d_i), n_u = ⌈L_t/L_u⌉",
            "t_h = 60·π/4·(d_i/1000)²·L_t·ρ/F",
            "G_K = 3600·q/[c_K/1000·(t_4 − t_3)]",
        ),
        assumptions=(
            (
                "Slurry and coolant flow in opposite directions, and the crystals form evenly over the change of "
                "temperature."
            ),
            ("No heat is lost to the surroundings."),
        ),
        limitations=(
            (
                "Keep the wall only a few degrees colder than the slurry, or fines and crusts form between two "
                "passes of the scraper."
            ),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-3301",
            "mechanical/D-3302",
            "mechanical/D-3001",
        ),
        formula=_formula,
    )
)
