"""mechanical/X-6205 — ideal stages of a glycol contactor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import own, positive, scope_error, value_error
from ._water import BUKACEK, FULL, GLYCOL_MASS, WATER_MASS, WATER_PER_GAS, water_content, water_fraction

CALC_ID = "mechanical/X-6205"


STAGES = own(
    "Stages of an absorber with a straight equilibrium line",
    "The equation known by the name of Kremser with the water content of the gas in place of mole fractions.",
)
SNU_TRAYS = Source(
    title="Dehydration process (lecture slides)",
    publisher="Seoul National University Open Courseware",
    license_status="method_cited",
    url="https://ocw.snu.ac.kr/sites/default/files/NOTE/9%20Dehydration%20process_slides.pdf",
    note="Real trays for an ideal one.",
)


def _formula(v, ctx):
    lean, gamma = v["lean_fraction"], v["activity_coefficient"]
    full = FULL * WATER_PER_GAS
    saturated = water_content(CALC_ID, v["temperature"], v["pressure"])[0] * WATER_PER_GAS
    wet = v["inlet_water"] if v["inlet_water"] is not None else saturated
    if wet > saturated * (1.0 + 1e-6):
        raise value_error(CALC_ID, f"the gas holds at most {saturated:.5g} mg/m³ here.", "Check inlet_water.")
    dry, floor = v["outlet_water"], gamma * water_fraction(lean) * saturated
    if not dry < wet:
        raise value_error(CALC_ID, "the dry gas must hold less water than the wet one.", "Check outlet_water.")
    if dry <= floor * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, f"with this glycol the gas keeps at least {floor:.4g} mg/m³.", "Regenerate the glycol further."
        )
    moles = v["glycol_flow"] * ((1.0 - lean) / WATER_MASS + lean / GLYCOL_MASS)
    factor = moles * full / (gamma * saturated * v["gas_flow"])
    ratio = (wet - floor) / (dry - floor)
    least = v["glycol_flow"] * (wet - dry) / ((wet - floor) * factor)
    inner = ratio * (1.0 - 1.0 / factor) + 1.0 / factor
    if inner <= 0.0:
        raise scope_error(CALC_ID, f"at least {least:.4g} kg/h of glycol are needed.", "Circulate more glycol.")
    stages = ratio - 1.0 if abs(factor - 1.0) < 1e-6 else math.log(inner) / math.log(factor)
    return {
        "saturated_water": saturated,
        "equilibrium_water": floor,
        "absorption_factor": factor,
        "ideal_stages": stages,
        "real_trays": stages / v["tray_efficiency"],
        "least_glycol": least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Glycol contactor: ideal stages and trays for a dry gas",
        version="1.0.0",
        summary=(
            "Ideal stages and real trays that a contactor with triethylene glycol needs for the water allowed in "
            "the dry gas, from the absorption factor and the water in equilibrium with the lean glycol."
        ),
        keywords=(
            "glycol contactor trays",
            "TEG absorber stages",
            "Kremser glycol dehydration",
            "number of trays TEG contactor",
            "gas dryer absorption factor",
            "甘醇吸收塔",
            "三甘醇吸收塔 塔板数",
            "甘醇塔理论级数",
            "脱水吸收塔",
        ),
        inputs=(
            positive("gas_flow", "Gas flow.", "kmol/h", "G"),
            positive("glycol_flow", "Lean glycol with its water.", "kg/h", "m_G"),
            Param(
                "lean_fraction",
                "Mass fraction of glycol in the lean solution.",
                symbol="w",
                hard_min=0.9,
                hard_max=0.99999,
            ),
            Param("temperature", "Temperature in the contactor.", unit="degC", symbol="t", hard_min=0.0, hard_max=80.0),
            positive("pressure", "Absolute pressure.", "kPa", "P"),
            Param(
                "activity_coefficient",
                "Activity coefficient of water in the glycol, see mechanical/X-6203.",
                symbol="γ",
                hard_min=0.05,
                hard_max=3.0,
            ),
            positive(
                "outlet_water", "Water allowed in the dry gas per volume at 60 °F and 14.7 psia.", "mg/m**3", "W_2"
            ),
            positive(
                "inlet_water",
                "Water in the wet gas; without it the gas is saturated.",
                "mg/m**3",
                "W_1",
                required=False,
            ),
            Param(
                "tray_efficiency",
                "Ideal over real trays.",
                symbol="E",
                default=0.25,
                default_reason="four real trays for an ideal one (source)",
                hard_min=0.02,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("saturated_water", "Water in the saturated gas.", "mg/m**3", "W_s"),
            Output("equilibrium_water", "Water in gas that is in equilibrium with the lean glycol.", "mg/m**3", "W_e"),
            Output("absorption_factor", "Absorption factor.", "1", "A"),
            Output("ideal_stages", "Ideal stages.", "1", "N"),
            Output("real_trays", "Real trays, not rounded.", "1", "N_R"),
            Output("least_glycol", "Least glycol, with endless stages.", "kg/h", "m_m"),
        ),
        formulas=(
            "K = γ·W_s/760,620, W_s after mechanical/X-6201",
            "x_0 = [(1 − w)/18.015]/[(1 − w)/18.015 + w/150.17]",
            "W_e = γ·x_0·W_s",
            "L = m_G·[(1 − w)/18.015 + w/150.17], A = L/(K·G)",
            "N = ln[(W_1 − W_e)/(W_2 − W_e)·(1 − 1/A) + 1/A]/ln A",
            "N_R = N/E",
            "m_m = m_G·(W_1 − W_2)/[(W_1 − W_e)·A]",
        ),
        assumptions=(
            "Constant temperature, flow of glycol and activity coefficient along the tower.",
            (
                "The gas over glycol departs from an ideal gas as much as the gas over water, so that the content "
                "after Bukacek is scaled with the activity."
            ),
        ),
        limitations=(
            "Range of temperature and pressure as in mechanical/X-6201; sweet gas.",
            ("The rich end is computed with the same activity coefficient, though the glycol there holds more water."),
        ),
        sources=(
            STAGES,
            BUKACEK,
            SNU_TRAYS,
        ),
        related=(
            "mechanical/X-6201",
            "mechanical/X-6203",
            "mechanical/X-6204",
            "mechanical/S-4108",
        ),
        formula=_formula,
    )
)
