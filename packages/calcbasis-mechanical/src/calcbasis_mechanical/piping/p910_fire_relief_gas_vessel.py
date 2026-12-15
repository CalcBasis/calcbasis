"""mechanical/P-910 — fire relief load of a vessel that holds only gas or vapour."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p401_gas_density_flow import MOLAR_MASS, T0
from .p901_relief_valve_gas import RELIEVING_PRESSURE

CALC_ID = "mechanical/P-910"

API_521_GAS = Source(
    title="API Standard 521, Pressure-relieving and Depressuring Systems: fire exposure of unwetted vessels",
    license_status="method_cited",
    note="Relief load W = 0.2772·√(M·P_1)·A'·(T_w − T_1)^1.25/T_1^1.1506 in kg/h with kPa abs, m² and K, and "
    "the relieving temperature T_1 = T_n·P_1/P_n. The SI constant was checked against the US customary form "
    "(0.1406 with lb/h, psia, ft² and °R) by unit conversion, which gives 0.2772. The recommended wall "
    "temperature of 593 °C (1100 °F) for carbon steel is from the same clause. Quoted from general knowledge "
    "of the standard, not read.",
)


def _formula(v, ctx):
    p1, pn = v["relieving_pressure"], v["normal_pressure"]
    if pn > p1:
        raise CalcError(
            "invalid_value",
            "The normal operating pressure must not be above the relieving pressure.",
            hint="Both pressures are absolute.",
        )
    t1 = (v["normal_temperature"] + T0) * p1 / pn
    tw = v["wall_temperature"] + T0
    if t1 >= tw:
        raise CalcError(
            "out_of_scope",
            f"The gas reaches the relieving pressure at {t1 - T0:.0f} °C, which is not below the wall "
            "temperature, so this model gives no relief flow.",
            hint="The vessel wall overheats before the relief device opens; protect it by depressuring, "
            "water spray or insulation instead.",
        )
    load = 0.2772 * math.sqrt(v["molar_mass"] * p1) * v["exposed_area"] * (tw - t1) ** 1.25 / t1**1.1506
    ctx.warn(
        "wall_may_fail_before_relief",
        "A relief device does not keep an unwetted wall cool. The vessel can rupture from overheating below "
        "the set pressure, so consider depressuring, water spray or fireproofing as well.",
    )
    return {"relief_load": load, "relieving_temperature": t1 - T0}


register(
    Calculation(
        id=CALC_ID,
        name="Fire relief load of a gas-filled vessel",
        version="1.0.0",
        summary=(
            "Relieving rate for a vessel holding only gas or vapour (no liquid to boil) exposed to fire, by "
            "the API 521 unwetted vessel equation, from the exposed area, relieving pressure, molar mass and "
            "wall temperature, with the gas temperature at relief from T_1 = T_n·P_1/P_n."
        ),
        keywords=(
            "fire case gas vessel",
            "unwetted vessel fire relief",
            "API 521 gas expansion fire",
            "relief load gas filled vessel",
            "vapour vessel fire exposure",
            "气体容器火灾泄放量",
            "无湿润面积火灾工况",
            "火灾工况安全阀",
        ),
        inputs=(
            Param(
                "exposed_area",
                "Surface of the vessel exposed to the fire, usually the area within 7.6 m (25 ft) of grade.",
                unit="m**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            RELIEVING_PRESSURE,
            Param(
                "normal_pressure",
                "Absolute normal operating pressure of the gas.",
                unit="kPa",
                symbol="P_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "normal_temperature",
                "Normal operating temperature of the gas.",
                unit="degC",
                symbol="T_n",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            MOLAR_MASS,
            Param(
                "wall_temperature",
                "Highest wall temperature the vessel material is allowed to reach in the fire.",
                unit="degC",
                symbol="T_w",
                default=593.0,
                default_reason="593 °C (1100 °F) is the API 521 recommendation for carbon steel plate; alloy "
                "steels may justify a higher value",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("relief_load", "Required relieving rate.", "kg/h", "W"),
            Output("relieving_temperature", "Gas temperature at the relieving pressure.", "degC", "T_1"),
        ),
        formulas=(
            "T_1 = T_n·P_1/P_n",
            "W = 0.2772·√(M·P_1)·A_s·(T_w − T_1)^1.25/T_1^1.1506",
        ),
        assumptions=(
            "The vessel holds gas or vapour only; there is no liquid to absorb heat by boiling.",
            "The gas behaves as an ideal gas heated at constant volume up to the relieving pressure (Z = 1).",
            "Temperatures in the equations are absolute (K) and P_1 is in kPa absolute; the vessel is "
            "uninsulated and the relief device has K_d = 0.975 and no back pressure effect, as in the API "
            "derivation.",
        ),
        limitations=(
            "The result is a peak rate at the moment the device opens; it is not a steady flow.",
            "Vessels with liquid use the wetted area method of mechanical/P-909; supercritical fluids need a "
            "step-by-step heat-up calculation.",
            "The equation is empirical and tied to its units; it is not valid for insulated or jacketed "
            "vessels without the environment factor treatment of API 521.",
            "Size the device for this load with mechanical/P-901 at T_1.",
        ),
        sources=(API_521_GAS,),
        related=("mechanical/P-909", "mechanical/P-901", "mechanical/P-911"),
        formula=_formula,
    )
)
