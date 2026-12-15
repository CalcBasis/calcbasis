"""mechanical/P-912 — relief load from a heat exchanger tube rupture (single-phase liquid or gas)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p401_gas_density_flow import COMPRESSIBILITY, HEAT_CAPACITY_RATIO, MOLAR_MASS, gas_constant_term
from .p404_speed_of_sound import critical_pressure_ratio

CALC_ID = "mechanical/P-912"

ORIFICE_MODEL = Source(
    title="Flow through the two open ends of a severed tube treated as orifices",
    license_status="own_derivation",
    note="Area A = 2·π·d²/4 for one tube broken clean across. Liquid that does not flash: "
    "ṁ = C_d·A·√(2·ρ·(p_h − p_l)). Gas: isentropic nozzle flow ṁ = C_d·A·p_h·√((2·M/(Z·R·T))·(k/(k − 1))·"
    "(r^(2/k) − r^((k+1)/k))) with r = p_l/p_h held at the critical ratio when choked.",
)
API_521 = Source(
    title="API Standard 521, Pressure-relieving and Depressuring Systems, heat exchanger tube rupture",
    license_status="method_cited",
    note="The standard describes this scenario: one tube severed, flow from the high-pressure side through "
    "both ends into the low-pressure side at its relieving pressure, and no relief device needed for this "
    "case where the low-pressure side test pressure covers the high-pressure design pressure. The standard "
    "was not consulted; the statements are from memory of it. The discharge coefficient is an input, and "
    "the other overpressure cases the standard lists (blocked outlet, control valve failure) are flow "
    "balances that need no formula of their own.",
)


def _formula(v, ctx):
    p_h, p_l = v["high_side_pressure"] * 1e3, v["low_side_relieving_pressure"] * 1e3
    if p_l >= p_h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the low-pressure side relieving pressure ({p_l / 1e3:g} kPa) must be below the "
            f"high-pressure side pressure ({p_h / 1e3:g} kPa).",
            hint="Both are absolute pressures. If the low side can stand the high side pressure there is no "
            "relief load from this case.",
        )
    d = v["tube_inside_diameter"] * 1e-3
    area = 2.0 * math.pi / 4.0 * d**2
    cd = v["discharge_coefficient"]
    out = {"flow_area": area * 1e6, "pressure_ratio": p_l / p_h}
    if v["fluid"] == "liquid":
        rho = v["liquid_density"]
        if rho is None:
            raise CalcError("missing_input", f"{CALC_ID}: give liquid_density for a liquid.", hint="In kg/m³.")
        mass = cd * area * math.sqrt(2.0 * rho * (p_h - p_l))
        out["volumetric_flow"] = mass / rho * 3600.0
        out["choked"] = 0.0
    else:
        missing = [n for n in ("molar_mass", "temperature", "heat_capacity_ratio") if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a gas needs {', '.join(missing)}.",
                hint="Properties of the high-pressure side gas at its conditions.",
            )
        k = v["heat_capacity_ratio"]
        a = gas_constant_term(v["compressibility_factor"], v["temperature"], v["molar_mass"])
        r, rc = p_l / p_h, critical_pressure_ratio(k)
        choked = r <= rc
        rt = rc if choked else r
        mass = cd * area * p_h * math.sqrt(2.0 / a * k / (k - 1.0) * (rt ** (2.0 / k) - rt ** ((k + 1.0) / k)))
        out["choked"] = 1.0 if choked else 0.0
        out["critical_pressure_ratio"] = rc
    out["mass_flow"] = mass * 3600.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Relief load from a heat exchanger tube rupture",
        version="1.0.0",
        summary=(
            "Flow from the high-pressure side of a heat exchanger into the low-pressure side through both "
            "ends of one severed tube, for a liquid that does not flash or for a gas, as the relief load of "
            "the tube rupture case."
        ),
        keywords=(
            "tube rupture relief load",
            "heat exchanger tube failure",
            "API 521 tube rupture",
            "relief scenario tube break",
            "overpressure heat exchanger low pressure side",
            "换热管破裂",
            "泄放量",
            "换热器管破裂工况",
            "安全阀工况",
        ),
        inputs=(
            Param(
                "fluid",
                "State of the high-pressure side fluid as it passes the break: liquid (no flashing) or gas. "
                "No default.",
                kind="choice",
                choices=("liquid", "gas"),
            ),
            Param(
                "tube_inside_diameter",
                "Inside diameter of one tube.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "high_side_pressure",
                "Absolute pressure on the high-pressure side, normally its maximum operating pressure.",
                unit="kPa",
                symbol="p_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "low_side_relieving_pressure",
                "Absolute relieving pressure of the low-pressure side: set pressure plus allowed "
                "overpressure plus atmospheric pressure.",
                unit="kPa",
                symbol="p_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the broken tube ends. No default.",
                symbol="C_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.55,
                range_reason="A sharp-edged opening is near 0.6; a short tube stub flowing full approaches "
                "0.8 or more. Lower values understate the load.",
            ),
            Param(
                "liquid_density",
                "Density of the high-pressure side liquid. Needed for a liquid.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass",
                MOLAR_MASS.description + " Needed for a gas.",
                unit="g/mol",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Temperature of the high-pressure side gas. Needed for a gas.",
                unit="degC",
                symbol="T",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_capacity_ratio",
                HEAT_CAPACITY_RATIO.description + " Needed for a gas.",
                symbol="k",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
            ),
            COMPRESSIBILITY,
        ),
        outputs=(
            Output("mass_flow", "Flow into the low-pressure side, the relief load of this case.", "kg/h", "ṁ"),
            Output("volumetric_flow", "Liquid volume flow at high-pressure side density.", "m**3/h", "Q"),
            Output("choked", "1 if the gas flow is sonic, 0 otherwise.", "1"),
            Output("flow_area", "Area of both tube ends.", "mm**2", "A", intermediate=True),
            Output("pressure_ratio", "p_l/p_h.", "1", "r", intermediate=True),
            Output("critical_pressure_ratio", "Ratio at which the gas flow chokes.", "1", "r_c", intermediate=True),
        ),
        formulas=(
            "A = 2·π·d²/4",
            "Liquid: ṁ = C_d·A·√(2·ρ·(p_h − p_l))",
            "Gas: ṁ = C_d·A·p_h·√((2·M/(Z·R·T))·(k/(k − 1))·(r^(2/k) − r^((k+1)/k))), r = p_l/p_h not below (2/(k+1))^(k/(k−1))",
        ),
        assumptions=(
            "One tube is severed completely and both ends discharge freely into the low-pressure side.",
            "The high-pressure side stays at its pressure; the supply does not limit the flow.",
            "Steady flow. The pressure spike in a liquid-filled low-pressure side in the first milliseconds "
            "is a separate, dynamic question.",
        ),
        limitations=(
            "Liquids that flash across the break and two-phase mixtures are outside the scope and need a "
            "two-phase method.",
            "The load is the flow entering. The relief device is then sized for what must leave the "
            "low-pressure side, which can be this fluid, displaced low-pressure side liquid, or both, less "
            "any credit for normal outflow that the project allows.",
            "Whether the case needs a relief device at all follows from the test and design pressures of "
            "the two sides under the governing code; that judgement is not made here.",
        ),
        sources=(ORIFICE_MODEL, API_521),
        related=("mechanical/P-901", "mechanical/P-903", "mechanical/P-408", "mechanical/P-335"),
        formula=_formula,
    )
)
