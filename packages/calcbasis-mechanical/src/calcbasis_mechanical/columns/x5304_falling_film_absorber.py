"""mechanical/X-5304 — falling film absorber."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, inner_fraction, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-5304"


FILM = own(
    "Transfer of a substance and of its heat over the same wall",
    "Balance of the substance and of heat, each with a logarithmic mean difference between the ends.",
)


def _mean(a, b):
    return a if abs(a - b) < 1e-9 * a else (a - b) / math.log(a / b)


def _formula(v, ctx):
    y1, y2 = v["gas_in"], v["gas_out"]
    if y2 >= y1:
        raise value_error(CALC_ID, "the gas must leave leaner than it enters.", "Exchange gas_in and gas_out.")
    ends = y1 - v["equilibrium_in"], y2 - v["equilibrium_out"]
    if min(ends) <= 0.0:
        raise scope_error(
            CALC_ID, "the liquid is saturated at one end, nothing is absorbed there.", "Take colder or more liquid."
        )
    if v["water_out"] <= v["water_in"]:
        raise value_error(CALC_ID, "the cooling water must leave warmer than it enters.", "Exchange the temperatures.")
    moles = v["gas_flow"] * (1.0 - y1) * (y1 / (1.0 - y1) - y2 / (1.0 - y2))
    kept = v["liquid_flow"] * v["liquid_heat_capacity"] * (v["liquid_out"] - v["liquid_in"])
    heat = (moles * v["heat_of_absorption"] * 1000.0 - kept) / 3600.0
    if heat <= 0.0:
        raise scope_error(
            CALC_ID, "the liquid carries all of the heat away itself.", "No cooling is needed: see mechanical/X-5301."
        )
    warm = v["liquid_in"] - v["water_out"], v["liquid_out"] - v["water_in"]
    if min(warm) <= 0.0:
        raise scope_error(CALC_ID, "the water is not colder than the film at one end.", "Take more or colder water.")
    gas, difference = _mean(*ends), _mean(*warm)
    mass_area = moles / (v["mass_transfer_coefficient"] * gas)
    heat_area = heat * 1000.0 / (v["heat_transfer_coefficient"] * difference)
    area = max(mass_area, heat_area)
    out = {
        "absorbed": moles,
        "heat": heat,
        "mean_gas_difference": gas,
        "mean_temperature_difference": difference,
        "mass_transfer_area": mass_area,
        "cooling_area": heat_area,
        "area": area,
        "cooling_water": heat * 3600.0 / (4.18 * (v["water_out"] - v["water_in"])),
    }
    if heat_area > mass_area:
        ctx.warn(
            "cooling_rules", "The heat needs more area than the substance: check the hottest place section by section."
        )
    if (v["tube_diameter"] is None) != (v["tubes"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: tube_diameter and tubes belong together.", hint="Give both or none."
        )
    if v["tubes"] is not None:
        width = math.pi * v["tube_diameter"] / 1000.0 * v["tubes"]
        out["tube_length"], out["film_load"] = area / width, v["liquid_flow"] / 3600.0 / width
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Falling film absorber: tube area for mass transfer and for cooling, tube length and cooling water",
        version="1.0.0",
        summary=(
            "Tube area of a cooled absorber in which the liquid runs down the walls as a film, once for the "
            "transfer of the substance and once for its heat, with the tube length, film load and cooling water."
        ),
        keywords=(
            "falling film absorber",
            "cooled absorber tube area",
            "hydrogen chloride absorber",
            "graphite falling film absorber",
            "isothermal absorber cooling water",
            "降膜吸收器",
            "降膜吸收 面积",
            "氯化氢吸收 冷却水",
            "石墨降膜吸收器",
            "吸收器 移热 面积",
        ),
        inputs=(
            positive("gas_flow", "Flow of the entering gas.", "kmol/h", "G"),
            inner_fraction("gas_in", "Mole fraction of the substance in the entering gas.", "y_1"),
            inner_fraction("gas_out", "Mole fraction of the substance in the leaving gas.", "y_2"),
            fraction(
                "equilibrium_in",
                "Mole fraction in equilibrium with the liquid where the gas enters.",
                "y_e1",
                default=0.0,
                default_reason="no back pressure",
            ),
            fraction(
                "equilibrium_out",
                "Mole fraction in equilibrium with the liquid where the gas leaves.",
                "y_e2",
                default=0.0,
                default_reason="no back pressure",
            ),
            positive(
                "mass_transfer_coefficient",
                "Overall mass transfer coefficient for differences of the mole fraction in the gas.",
                "kmol/(m**2*h)",
                "K_y",
            ),
            positive("heat_of_absorption", "Heat set free per mole absorbed.", "kJ/mol", "H_A"),
            positive(
                "heat_transfer_coefficient",
                "Overall heat transfer coefficient from the film to the water.",
                "W/(m**2*K)",
                "U",
            ),
            positive("liquid_flow", "Flow of the entering liquid.", "kg/h", "L"),
            positive("liquid_heat_capacity", "Specific heat capacity of the liquid.", "kJ/(kg*K)", "c_L"),
            temperature("liquid_in", "Temperature of the entering liquid.", "t_1"),
            temperature("liquid_out", "Temperature of the leaving liquid.", "t_2"),
            temperature("water_in", "Temperature of the entering cooling water.", "t_W1"),
            temperature("water_out", "Temperature of the leaving cooling water.", "t_W2"),
            positive("tube_diameter", "Inner diameter of the tubes.", "mm", "d_i", required=False),
            Param("tubes", "Number of tubes.", symbol="n_T", whole=True, hard_min=1.0, hard_max=1e5, required=False),
        ),
        outputs=(
            Output("absorbed", "Substance absorbed.", "kmol/h", "n_A"),
            Output("heat", "Heat to be taken away by the water.", "kW", "Q"),
            Output("mean_gas_difference", "Mean driving difference in the gas.", "1", "Δy_m"),
            Output("mean_temperature_difference", "Mean temperature difference.", "K", "ΔT_m"),
            Output("mass_transfer_area", "Area for the transfer of the substance.", "m**2", "A_m"),
            Output("cooling_area", "Area for the heat.", "m**2", "A_Q"),
            Output("area", "Area needed, the larger of both.", "m**2", "A"),
            Output("cooling_water", "Cooling water.", "kg/h", "m_W"),
            Output("tube_length", "Length of the tubes.", "m", "l_T"),
            Output("film_load", "Liquid per wetted width at the top.", "kg/(m*s)", "Γ"),
        ),
        formulas=(
            "Y = y/(1 − y), n_A = G·(1 − y_1)·(Y_1 − Y_2)",
            "Q = n_A·H_A − L·c_L·(t_2 − t_1)",
            "Δy_m: logarithmic mean of y_1 − y_e1 and y_2 − y_e2",
            "ΔT_m: logarithmic mean of t_1 − t_W2 and t_2 − t_W1",
            "A_m = n_A/(K_y·Δy_m)",
            "A_Q = Q/(U·ΔT_m), A = max(A_m, A_Q)",
            "m_W = Q/[c_W·(t_W2 − t_W1)], c_W = 4.18 kJ/(kg·K)",
            "l_T = A/(π·d_i·n_T), Γ = L/(π·d_i·n_T)",
        ),
        assumptions=(
            "The water runs upwards, against the film.",
            "The heat is set free evenly enough for one mean temperature difference; the gas takes up no heat.",
            "Mean coefficients over the whole length.",
        ),
        limitations=(
            (
                "Most heat is set free where the gas is richest. If the cooling area rules, the film is hotter there "
                "than the mean values show: calculate in sections."
            ),
            (
                "Every tube needs its share of liquid; a film that tears leaves hot dry spots. Take the least film "
                "load from the maker."
            ),
            "For concentrated gases the coefficient itself changes along the tube.",
        ),
        sources=(FILM,),
        related=(
            "mechanical/X-5301",
            "mechanical/X-5102",
            "mechanical/X-5306",
            "mechanical/X-5001",
        ),
        formula=_formula,
    )
)
