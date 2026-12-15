"""mechanical/P-901 — required relief valve area for gas or vapour (API 520 Part I form)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p401_gas_density_flow import COMPRESSIBILITY, HEAT_CAPACITY_RATIO, MOLAR_MASS, gas_constant_term
from .p404_speed_of_sound import critical_pressure_ratio

CALC_ID = "mechanical/P-901"

API_520 = Source(
    title="API Standard 520 Part I, Sizing, Selection and Installation of Pressure-relieving Devices: sizing "
    "for gas or vapour relief, critical and subcritical flow",
    license_status="method_cited",
    note="The equations are the isentropic nozzle relations for an ideal gas with the coefficients K_d, K_b and "
    "K_c of API 520. Written in SI base form here; with kg/h, kPa, K and mm² they reduce to the API constants "
    "0.03948 (coefficient C) and 17.9 (subcritical flow). The constants and the F_2 expression were compared "
    "with the MIT-licensed 'fluids' library (fluids.safety_valve), which cites API 520; the standard itself was "
    "not read, and the default K_d is quoted from that library.",
)
ISENTROPIC_NOZZLE = Source(
    title="Isentropic flow of an ideal gas through a nozzle, choked and unchoked",
    license_status="public_domain",
    note="Standard compressible flow result; the same relations as P-408.",
)

MASS_FLOW = Param(
    "mass_flow",
    "Required relieving rate, from the governing relief scenario.",
    unit="kg/h",
    symbol="W",
    hard_min=0.0,
    hard_min_exclusive=True,
)
RELIEVING_PRESSURE = Param(
    "relieving_pressure",
    "Absolute pressure at the valve inlet while relieving: set pressure plus allowable overpressure plus "
    "atmospheric pressure. For example a 1000 kPa gauge set pressure with 10 % overpressure gives 1100 + 101.3 = "
    "1201.3 kPa.",
    unit="kPa",
    symbol="P_1",
    hard_min=0.0,
    hard_min_exclusive=True,
)
DISCHARGE_COEFFICIENT_GAS = Param(
    "discharge_coefficient",
    "Effective coefficient of discharge K_d.",
    symbol="K_d",
    default=0.975,
    default_reason="the API 520 value for preliminary sizing of a relief valve on gas, vapour or steam; use 0.62 "
    "for a rupture disk sized this way, or the maker's certified value with the actual orifice area",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)
BACK_PRESSURE_FACTOR = Param(
    "back_pressure_factor",
    "Capacity correction for back pressure K_b. It applies to balanced bellows valves and comes from the maker's "
    "curve.",
    symbol="K_b",
    default=1.0,
    default_reason="conventional and pilot-operated valves in critical flow need no correction; a balanced "
    "bellows valve with back pressure above about 30 % of set pressure does",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)
COMBINATION_FACTOR = Param(
    "combination_factor",
    "Combination correction K_c for a rupture disk installed upstream of the valve.",
    symbol="K_c",
    default=1.0,
    default_reason="no rupture disk upstream; use 0.9 with a disk when no certified combination value exists",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)


def _formula(v, ctx):
    k = v["heat_capacity_ratio"]
    p1 = v["relieving_pressure"] * 1e3
    p2 = v["back_pressure"] * 1e3
    if p2 >= p1:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the back pressure ({v['back_pressure']:g} kPa) is not "
            f"below the relieving pressure ({v['relieving_pressure']:g} kPa), so there is no flow. No result is "
            "returned.",
            hint="Both pressures are absolute; the relieving pressure includes overpressure and atmospheric pressure.",
        )
    w = v["mass_flow"] / 3600.0
    zrt_m = gas_constant_term(v["compressibility_factor"], v["temperature"], v["molar_mass"])
    kd, kb, kc = v["discharge_coefficient"], v["back_pressure_factor"], v["combination_factor"]
    r_crit = critical_pressure_ratio(k)
    r = p2 / p1
    out = {"critical_flow_pressure": r_crit * p1 / 1e3}
    if r <= r_crit:
        flux = p1 * math.sqrt(k / zrt_m) * (2.0 / (k + 1.0)) ** ((k + 1.0) / (2.0 * (k - 1.0)))
        area = w / (kd * kb * kc * flux)
        out["flow_is_critical"] = 1.0
    else:
        f2 = math.sqrt(k / (k - 1.0) * r ** (2.0 / k) * (1.0 - r ** ((k - 1.0) / k)) / (1.0 - r))
        area = w / (f2 * kd * kc) * math.sqrt(zrt_m / (2.0 * p1 * (p1 - p2)))
        out["flow_is_critical"] = 0.0
        out["subcritical_coefficient"] = f2
        ctx.warn(
            "subcritical_flow",
            f"The back pressure is above the critical flow pressure ({out['critical_flow_pressure']:.0f} kPa), so "
            "the flow is subcritical and depends on the back pressure. K_b is not applied in this case; balanced "
            "bellows valves in subcritical flow need the maker's sizing.",
        )
    out["required_area"] = area * 1e6
    out["mass_flux"] = w / area
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Relief valve sizing for gas or vapour",
        version="1.0.0",
        summary=(
            "Required effective discharge area of a pressure relief valve for a given gas or vapour relieving "
            "rate, in the form of API 520 Part I. Detects whether the flow is critical (choked) and uses the "
            "subcritical equation when the back pressure is above the critical flow pressure."
        ),
        keywords=(
            "relief valve sizing",
            "PSV sizing gas",
            "safety valve area",
            "API 520 vapour",
            "critical flow relief",
            "安全阀计算",
            "泄放面积",
            "气体安全阀",
        ),
        inputs=(
            MASS_FLOW,
            RELIEVING_PRESSURE,
            Param(
                "temperature",
                "Gas temperature at the valve inlet while relieving.",
                unit="degC",
                symbol="T",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            MOLAR_MASS,
            HEAT_CAPACITY_RATIO,
            COMPRESSIBILITY,
            Param(
                "back_pressure",
                "Absolute pressure at the valve outlet while relieving (superimposed plus built-up back pressure).",
                unit="kPa",
                symbol="P_2",
                default=101.325,
                default_reason="discharge to atmosphere through a short tail pipe; give the real value for a "
                "flare header or a long discharge line",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            DISCHARGE_COEFFICIENT_GAS,
            BACK_PRESSURE_FACTOR,
            COMBINATION_FACTOR,
        ),
        outputs=(
            Output("required_area", "Required effective discharge area.", "mm**2", "A"),
            Output("flow_is_critical", "1 if the flow is critical (choked), 0 if subcritical.", "1"),
            Output("critical_flow_pressure", "Outlet pressure below which the flow is choked.", "kPa", "P_cf"),
            Output(
                "subcritical_coefficient", "Coefficient F_2 (subcritical flow only).", "1", "F_2", intermediate=True
            ),
            Output("mass_flux", "Relieving rate per unit of required area.", "kg/(m**2*s)", "G", intermediate=True),
        ),
        formulas=(
            "P_cf = P_1·(2/(k + 1))^(k/(k − 1))",
            "A = W/(K_d·K_b·K_c·P_1)·√(Z·R·T/(k·M))·((k + 1)/2)^((k + 1)/(2·(k − 1)))   (P_2 ≤ P_cf)",
            "A = W/(F_2·K_d·K_c)·√(Z·R·T/(2·M·P_1·(P_1 − P_2)))   (P_2 > P_cf)",
            "F_2 = √((k/(k − 1))·r^(2/k)·(1 − r^((k − 1)/k))/(1 − r));  r = P_2/P_1",
        ),
        assumptions=(
            "Single-phase gas or vapour that behaves as an ideal gas with constant k, corrected by Z at the inlet.",
            "The area is the API effective area, to be used with the API effective coefficient of discharge and "
            "the lettered orifice sizes (P-905).",
        ),
        limitations=(
            "Does not find the relieving rate: that comes from the scenario analysis (fire, blocked outlet, "
            "control valve failure and so on).",
            "Not for two-phase or flashing flow, nor for gases close to the critical point where k and Z change "
            "strongly through the nozzle.",
            "Steam is sized with P-902. Inlet pressure loss, built-up back pressure and reaction force need "
            "their own checks.",
            "Final selection uses the maker's certified capacity and actual area.",
        ),
        sources=(API_520, ISENTROPIC_NOZZLE),
        related=("mechanical/P-902", "mechanical/P-905", "mechanical/P-909", "mechanical/P-408"),
        formula=_formula,
    )
)
