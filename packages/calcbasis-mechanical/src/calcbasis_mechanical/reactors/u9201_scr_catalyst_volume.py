"""mechanical/U-9201 — SCR catalyst volume."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import missing, positive, scope_error
from ._treatment import BURNER, CFM, FOOT, LB_MMBTU, MMBTU, SCR_MANUAL

CALC_ID = "mechanical/U-9201"


def _formula(v, ctx):
    heat, nox = v["heat_input"] / MMBTU, v["nox_in"] / LB_MMBTU
    hot = 1.8 * v["temperature"] + 32.0
    factors = {
        "factor_removal": 0.2869 + 1.058 * v["removal"],
        "factor_slip": 1.2835 - 0.0567 * v["slip"],
        "factor_nox": 0.8524 + 0.3208 * nox,
        "factor_sulfur": 0.9636 + 0.0455 * v["sulfur"],
        "factor_temperature": 15.16 - 0.03937 * hot + 2.74e-5 * hot * hot,
    }
    volume = 2.81 * heat / v["reactors"] * math.prod(factors.values()) * FOOT**3
    flow = v["gas_flow"] or 484.0 * heat * (460.0 + hot) / 1160.0 / v["reactors"] * CFM
    out = {"volume": volume, "gas_flow_used": flow, "space_velocity": flow / volume, **factors}
    if (v["activity"] is None) != (v["specific_surface"] is None):
        raise missing(CALC_ID, "the theoretical volume needs both.", "Give activity and specific_surface.")
    if v["activity"] is not None:
        if v["removal"] >= v["stoichiometric_ratio"]:
            raise scope_error(CALC_ID, "there is too little reagent for this removal.", "Raise stoichiometric_ratio.")
        share = math.log(1.0 - v["removal"] / v["stoichiometric_ratio"])
        out["volume_theory"] = -flow * share / (v["activity"] * v["specific_surface"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Catalyst volume of an SCR reactor for NOx removal",
        version="1.0.0",
        summary=(
            "Catalyst volume for selective catalytic reduction after the EPA cost manual: the empirical equation "
            "with its factors for removal, ammonia slip, inlet NOx, sulphur and temperature, and the theoretical "
            "volume from the activity of the catalyst."
        ),
        keywords=(
            "SCR catalyst volume",
            "selective catalytic reduction",
            "NOx removal",
            "denitrification catalyst",
            "DeNOx reactor",
            "space velocity SCR",
            "ammonia slip",
            "area velocity",
            "SCR脱硝",
            "催化剂体积",
            "脱硝反应器",
            "氨逃逸",
            "空速",
        ),
        inputs=(
            *BURNER,
            Param(
                "removal",
                "Share of the NOx to be removed.",
                unit="1",
                symbol="η_N",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99,
            ),
            Param(
                "slip",
                "Ammonia slip that is accepted, parts per million by volume.",
                unit="1",
                symbol="c_s",
                hard_min=2.0,
                hard_max=5.0,
            ),
            Param(
                "sulfur",
                "Sulphur in the fuel in percent by mass (1 for 1 %).",
                unit="1",
                symbol="S_f",
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param(
                "temperature",
                "Temperature of the gas at the inlet of the reactor.",
                unit="degC",
                symbol="t",
                hard_min=249.0,
                hard_max=430.0,
            ),
            Param(
                "reactors",
                "Number of equal reactors side by side.",
                unit="1",
                symbol="n_R",
                hard_min=1.0,
                hard_max=20.0,
                whole=True,
                required=False,
                default=1.0,
                default_reason="one reactor per boiler",
            ),
            positive(
                "gas_flow",
                "Gas flow through one reactor at its temperature.",
                "m**3/h",
                "q_g",
                required=False,
                default_reason="from the heat input with 484 ft³/min per MMBtu/h at 700 °F, the value for eastern bituminous coal",
            ),
            positive(
                "activity",
                "Activity constant of the catalyst from its maker, as volume of gas per area and time.",
                "m/h",
                "K_c",
                required=False,
            ),
            positive("specific_surface", "Surface of the catalyst per volume.", "m**2/m**3", "a_c", required=False),
            positive(
                "stoichiometric_ratio",
                "Reagent injected per NOx removed.",
                "1",
                "r_s",
                required=False,
                default=1.05,
                default_reason="typical value for ammonia in the manual",
            ),
        ),
        outputs=(
            Output("volume", "Catalyst volume of one reactor, empirical equation.", "m**3", "V_c"),
            Output("gas_flow_used", "Gas flow through one reactor.", "m**3/h", "q"),
            Output("space_velocity", "Gas flow over catalyst volume, at the temperature of the reactor.", "1/h", "S_v"),
            Output("factor_removal", "Factor for the removal.", "1", "f_η"),
            Output("factor_slip", "Factor for the ammonia slip.", "1", "f_s"),
            Output("factor_nox", "Factor for the inlet NOx.", "1", "f_N"),
            Output("factor_sulfur", "Factor for the sulphur.", "1", "f_S"),
            Output("factor_temperature", "Factor for the temperature.", "1", "f_t"),
            Output("volume_theory", "Volume from the activity of the catalyst.", "m**3", "V_a"),
        ),
        formulas=(
            "V_c = 2.81·Q_B·f_η·f_s·f_N·f_S·f_t/n_R in ft³, with Q_B in MMBtu/h, x_N in lb/MMBtu and T in °F",
            (
                "f_η = 0.2869 + 1.058·η_N, f_s = 1.2835 − 0.0567·c_s, f_N = 0.8524 + 0.3208·x_N, f_S = 0.9636 + "
                "0.0455·S_f"
            ),
            "f_t = 15.16 − 0.03937·T + 2.74·10⁻⁵·T²",
            "q_g = 484·Q_B·(460 + T)/[(460 + 700)·n_R] in ft³/min",
            "V_a = −q·ln(1 − η_N/r_s)/(K_c·a_c)",
        ),
        assumptions=("Boiler or furnace burning coal, oil or gas; NOx counted as NO2 on the gross heating value.",),
        limitations=(
            (
                "A study estimate with regression factors from supplier offers. The maker of the catalyst fixes the "
                "volume."
            ),
            (
                "The manual gives the factor for the slip between 2 and 5 ppm and temperatures from 250 to 430 °C "
                "(480 to 800 °F)."
            ),
            (
                "The manual writes sulphur as a mass fraction but uses percent in both of its examples; percent is "
                "used here."
            ),
        ),
        sources=(SCR_MANUAL,),
        related=(
            "mechanical/U-9202",
            "mechanical/U-9204",
            "mechanical/U-9206",
            "mechanical/U-2205",
        ),
        formula=_formula,
    )
)
