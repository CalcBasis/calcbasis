"""mechanical/P-907 — required safety valve discharge area in the form of GB/T 150.1 Annex B."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p404_speed_of_sound import critical_pressure_ratio
from .p901_relief_valve_gas import MASS_FLOW, RELIEVING_PRESSURE
from .p906_iso4126_safety_valve import flow_function

CALC_ID = "mechanical/P-907"

GB_150 = Source(
    title="GB/T 150.1-2011, Pressure vessels, Part 1: General requirements, Annex B (overpressure relief "
    "devices), B.8.3 discharge area; GB/T 12241 gives the same relations for safety valves",
    license_status="method_cited",
    note="Read 2026-12-15 from the copy published by Public.Resource.Org. Its text extraction loses some "
    "roots and exponents, so each equation was rebuilt from the nozzle relations and matched to the "
    "constants that are legible: 13.16 (critical gas), 1.79×10⁻² (subcritical gas, read as 1.79 with a "
    "damaged exponent), 5.25 (saturated steam, printed as its reciprocal 0.19), 27.6, 33.2, 1000 and 1061 "
    "(steam above 10 MPa), 0.196 (liquid), 0.3134 (Reynolds number) and C = 520·√(k·(2/(k+1))^((k+1)/(k−1))) "
    "with C = 356 at k = 1.40. The constants are used as printed, so results differ from the exact SI "
    "form of P-906 by up to 0.2 %. The viscosity factor ζ comes from a figure and is an input. GB/T 12241 "
    "was not read.",
    url="https://law.resource.org/pub/cn/ibr/gb.150.1.c.2011.pdf",
)

MEDIA = ("gas", "saturated_steam", "liquid")


def gas_characteristic(k: float) -> float:
    """GB coefficient C = 520·√(k·(2/(k+1))^((k+1)/(k−1)))."""
    return 520.0 * flow_function(k)


def steam_pressure_factor(p_mpa: float) -> float:
    """Capacity factor for saturated steam above 10 MPa: (27.6·p − 1000)/(33.2·p − 1061)."""
    return (27.6 * p_mpa - 1000.0) / (33.2 * p_mpa - 1061.0)


def _need(v, names, medium):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: medium {medium} needs {', '.join(missing)}.",
            hint="See the description of medium for the inputs each case uses.",
        )


def _reject_extra(v, names, medium):
    extra = [n for n in names if v[n] is not None]
    if extra:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {', '.join(extra)} is not used with medium {medium}.",
            hint="Remove it, or choose the medium it belongs to.",
        )


def _formula(v, ctx):
    medium = v["medium"]
    w = v["mass_flow"]
    pf = v["relieving_pressure"] / 1e3
    po = v["back_pressure"] / 1e3
    coeff = v["discharge_coefficient"]
    gas_inputs = ("heat_capacity_ratio", "molar_mass", "temperature", "compressibility_factor")
    liquid_inputs = ("density", "viscosity_correction", "viscosity")
    out = {}
    if medium == "saturated_steam":
        _reject_extra(v, gas_inputs + liquid_inputs, medium)
        if pf > 22.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the relieving pressure {pf:g} MPa is above 22 MPa, "
                "the end of the saturated steam equation. No result is returned.",
                hint="Above the critical pressure size the valve as a gas with real properties, or ask the maker.",
            )
        factor = 1.0 if pf <= 10.0 else steam_pressure_factor(pf)
        out["required_area"] = w / (5.25 * coeff * pf * factor)
        out["steam_pressure_factor"] = factor
        if po / pf > 0.55:
            ctx.warn(
                "back_pressure_not_considered",
                f"The back pressure is {po / pf * 100:.0f} % of the relieving pressure. The steam equation "
                "assumes critical flow (back pressure below about 55 %), so the area may be too small.",
            )
        return out
    if po >= pf:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the back pressure ({v['back_pressure']:g} kPa) is not "
            f"below the relieving pressure ({v['relieving_pressure']:g} kPa), so there is no flow. No result is "
            "returned.",
            hint="Both pressures are absolute. The relieving pressure includes the overpressure and "
            "atmospheric pressure.",
        )
    if medium == "liquid":
        _need(v, ("density",), medium)
        _reject_extra(v, gas_inputs, medium)
        zeta = 1.0 if v["viscosity_correction"] is None else v["viscosity_correction"]
        area = 0.196 * w / (zeta * coeff * math.sqrt(v["density"] * (pf - po)))
        out["required_area"] = area
        if v["viscosity"] is not None:
            reynolds = 0.3134 * w / (v["viscosity"] * 1e-3 * math.sqrt(area))
            out["reynolds_number"] = reynolds
            if v["viscosity"] > 1.1 and v["viscosity_correction"] is None:
                ctx.warn(
                    "viscosity_correction_needed",
                    f"The liquid is more viscous than water at 20 °C (Re = {reynolds:.0f}). GB/T 150.1 then "
                    "takes ζ below 1 from its figure B.2 and repeats the calculation; the area returned has "
                    "ζ = 1.",
                )
        return out
    _reject_extra(v, liquid_inputs, medium)
    _need(v, ("heat_capacity_ratio", "molar_mass", "temperature"), medium)
    k = v["heat_capacity_ratio"]
    z = 1.0 if v["compressibility_factor"] is None else v["compressibility_factor"]
    root = math.sqrt(z * (v["temperature"] + 273.15) / v["molar_mass"])
    ratio = po / pf
    critical = critical_pressure_ratio(k)
    out["critical_pressure_ratio"] = critical
    out["gas_characteristic"] = gas_characteristic(k)
    if ratio <= critical:
        out["required_area"] = 13.16 * w * root / (out["gas_characteristic"] * coeff * pf)
    else:
        term = k / (k - 1.0) * (ratio ** (2.0 / k) - ratio ** ((k + 1.0) / k))
        out["required_area"] = 1.79e-2 * w * root / (coeff * pf * math.sqrt(term))
        ctx.warn(
            "subcritical_flow",
            f"The back pressure ratio {ratio:.3f} is above the critical ratio {critical:.3f}: the subcritical "
            "equation is used.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Safety valve sizing to GB/T 150.1 Annex B",
        version="1.0.0",
        summary=(
            "Required discharge area of a safety valve or bursting disc in the form of GB/T 150.1 Annex B: gas "
            "in critical or subcritical flow, saturated steam up to 22 MPa and liquid, with the rated "
            "discharge coefficient K."
        ),
        keywords=(
            "GB/T 150.1 附录B",
            "安全阀排放面积",
            "安全阀口径计算",
            "泄放面积",
            "GB/T 12241",
            "气体特性系数",
            "safety valve GB 150",
            "China pressure vessel relief",
        ),
        inputs=(
            Param(
                "medium",
                "gas: needs heat_capacity_ratio, molar_mass, temperature (and compressibility_factor). "
                "saturated_steam: dry steam (at least 98 %) with at most 11 °C superheat, needs nothing more. "
                "liquid: needs density. No default.",
                kind="choice",
                choices=MEDIA,
            ),
            MASS_FLOW,
            RELIEVING_PRESSURE,
            Param(
                "discharge_coefficient",
                "Discharge coefficient K: the rated value of the valve from its maker. For a bursting disc "
                "0.62 unless the inlet shape qualifies for 0.68, 0.73 or 0.80. No default.",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "back_pressure",
                "Absolute pressure at the outlet side while relieving.",
                unit="kPa",
                symbol="p_o",
                default=101.325,
                default_reason="discharge to atmosphere at sea level",
                hard_min=0.0,
            ),
            Param(
                "heat_capacity_ratio",
                "Adiabatic exponent k of the gas (gas only): 1.40 for air, 1.30 for carbon dioxide.",
                symbol="k",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
                soft_max=1.67,
                range_reason="1.67 is the value of a monatomic ideal gas, the highest that occurs.",
            ),
            Param(
                "molar_mass",
                "Molar mass (gas only).",
                unit="g/mol",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Relieving temperature (gas only).",
                unit="degC",
                symbol="T_f",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "compressibility_factor",
                "Compressibility factor Z (gas only). Taken as 1 when not given, as the standard does for air.",
                symbol="Z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Liquid density at relieving conditions (liquid only).",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "viscosity_correction",
                "Viscosity correction ζ from figure B.2 of the standard (liquid only). Taken as 1 when not "
                "given, which is right for liquids no more viscous than water at 20 °C.",
                symbol="ζ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "viscosity",
                "Dynamic viscosity (liquid only). Optional, for the Reynolds number used to read ζ.",
                unit="mPa*s",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("required_area", "Minimum discharge area.", "mm**2", "A"),
            Output("gas_characteristic", "Gas characteristic coefficient C (gas).", "1", "C"),
            Output(
                "critical_pressure_ratio",
                "Back pressure ratio below which gas flow is critical.",
                "1",
                "r_c",
                intermediate=True,
            ),
            Output("steam_pressure_factor", "Capacity factor for steam above 10 MPa (1 below).", "1", "K_p"),
            Output("reynolds_number", "Reynolds number at the required area (liquid with viscosity).", "1", "Re"),
        ),
        formulas=(
            "A = 13.16·W·√(Z·T_f/M) / (C·K·p_f)",
            "C = 520·√(k·(2/(k+1))^((k+1)/(k−1)))",
            "A = 1.79×10⁻²·W·√(Z·T_f/M) / (K·p_f·√(k/(k−1)·((p_o/p_f)^(2/k) − (p_o/p_f)^((k+1)/k))))",
            "r_c = (2/(k+1))^(k/(k−1))",
            "A = W / (5.25·K·p_f·K_p)",
            "K_p = (27.6·p_f − 1000)/(33.2·p_f − 1061)",
            "A = 0.196·W / (ζ·K·√(ρ·(p_f − p_o)))",
            "Re = 0.3134·W / (μ·√A)",
        ),
        assumptions=(
            "Units inside the formulas are those of the standard: W in kg/h, pressures in MPa absolute, T_f in "
            "K, M in kg/kmol, ρ in kg/m³, μ in Pa·s, A in mm².",
            "K_p applies between 10 MPa and 22 MPa and is 1 at or below 10 MPa.",
            "Gas behaves as an ideal gas with constant k, corrected by Z.",
        ),
        limitations=(
            "The required relieving rate itself (fire, blocked outlet, heat input) is not calculated here; "
            "see P-909 and P-911 for API-based rates.",
            "Superheated steam beyond 11 °C superheat, wet steam and two-phase flow are not covered; size "
            "superheated steam as a gas.",
            "ζ is not computed, because its figure was not available.",
        ),
        sources=(GB_150,),
        related=("mechanical/P-906", "mechanical/P-901", "mechanical/P-902", "mechanical/P-903"),
        formula=_formula,
    )
)
