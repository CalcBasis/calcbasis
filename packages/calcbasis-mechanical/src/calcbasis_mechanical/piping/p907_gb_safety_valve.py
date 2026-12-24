"""mechanical/P-907 — required safety valve discharge area in the form of GB/T 150.1 Annex B."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p404_speed_of_sound import critical_pressure_ratio
from .p901_relief_valve_gas import MASS_FLOW, RELIEVING_PRESSURE
from .p906_iso4126_safety_valve import flow_function

CALC_ID = "mechanical/P-907"

GB_150 = Source(
    title="GB/T 150.1-2024, Pressure vessels, Part 1: General requirements, Annex B (overpressure relief devices)",
    license_status="method_cited",
    section="B.7.2, B.8.1 to B.8.4, equations (B.1), (B.2) and (B.11) to (B.15)",
    note="Read from the page images of the standard on 2026-12-23. The viscosity factor K_V, the back pressure "
    "factors K_b and K_w and the superheat factor K_SH come from a figure, the maker and a table; they are inputs. "
    "The caption of the K_V figure is B.1, while B.8.3 calls it B.2.",
)

MEDIA = ("gas", "saturated_steam", "superheated_steam", "liquid")
DEVICES = ("conventional_valve", "pilot_valve", "balanced_valve", "bursting_disc")


def gas_characteristic(k: float) -> float:
    """Gas characteristic coefficient C_g, equation (B.1); flow_function is √(k·(2/(k+1))^((k+1)/(k−1)))."""
    return 0.03948 * flow_function(k)


def subcritical_characteristic(k: float, r: float) -> float:
    """Gas characteristic coefficient C_s of subcritical flow, equation (B.2)."""
    return math.sqrt(k / (k - 1.0) * r ** (2.0 / k) * (1.0 - r ** ((k - 1.0) / k)) / (1.0 - r))


def steam_pressure_factor(p_mpa: float) -> float:
    """Correction K_N for steam above 10.34 MPa: (27.64·p − 1000)/(33.24·p − 1061)."""
    return 1.0 if p_mpa <= 10.34 else (27.64 * p_mpa - 1000.0) / (33.24 * p_mpa - 1061.0)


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


def _factors(v):
    """Back pressure factor (K_b or K_w) and combination factor K_c."""
    device, factor = v["device"], v["back_pressure_factor"]
    if device == "balanced_valve":
        _need(v, ("back_pressure_factor",), "with a balanced valve")
    elif factor is not None and factor != 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: back_pressure_factor is 1 for a {device.replace('_', ' ')}.",
            hint="Remove it, or choose balanced_valve.",
        )
    if v["disc_upstream"] == "yes" and device == "bursting_disc":
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: disc_upstream belongs to a safety valve with a bursting disc before it.",
            hint="Use disc_upstream = no for a bursting disc alone.",
        )
    return 1.0 if factor is None else factor, 0.9 if v["disc_upstream"] == "yes" else 1.0


def _formula(v, ctx):
    medium = v["medium"]
    w = v["mass_flow"]
    pf = v["relieving_pressure"] / 1e3
    po = v["back_pressure"] / 1e3
    coeff = v["discharge_coefficient"]
    gas_inputs = ("heat_capacity_ratio", "molar_mass", "temperature", "compressibility_factor")
    liquid_inputs = ("density", "viscosity_correction", "viscosity")
    kb, kc = _factors(v)
    out = {"combination_factor": kc}
    if medium != "superheated_steam":
        _reject_extra(v, ("superheat_factor",), medium)
    if medium in ("saturated_steam", "superheated_steam"):
        _reject_extra(v, gas_inputs + liquid_inputs, medium)
        if pf > 22.06:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the relieving pressure {pf:g} MPa is above 22.06 MPa, "
                "the end of the steam equation. No result is returned.",
                hint="Above the critical pressure size the valve as a gas with real properties, or ask the maker.",
            )
        superheat = 1.0
        if medium == "superheated_steam":
            _need(v, ("superheat_factor",), medium)
            superheat = v["superheat_factor"]
        factor = steam_pressure_factor(pf)
        out["required_area"] = 0.19 * w / (pf * coeff * kb * kc * factor * superheat)
        out["steam_pressure_factor"] = factor
        if po / pf > 0.55:
            ctx.warn(
                "back_pressure_not_considered",
                f"The back pressure is {po / pf * 100:.0f} % of the relieving pressure. The steam equation "
                "assumes critical flow (back pressure below about 55 %), so the area may be too small.",
            )
        return _check_area(v, out, ctx)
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
        kv = 1.0 if v["viscosity_correction"] is None else v["viscosity_correction"]
        root = math.sqrt(v["density"] * (pf - po))
        out["required_area"] = 0.196 * w / (coeff * kb * kc * kv * root)
        area, flow = out["required_area"], w
        if v["selected_area"] is not None:
            area = v["selected_area"]
            flow = 5.102 * area * coeff * kb * kc * root
            out["capacity"] = flow * kv
        if v["viscosity"] is not None:
            reynolds = 0.313 * flow / (v["viscosity"] * 1e-3 * math.sqrt(area))
            out["reynolds_number"] = reynolds
            if v["viscosity"] > 1.1 and v["viscosity_correction"] is None:
                ctx.warn(
                    "viscosity_correction_needed",
                    f"The liquid is more viscous than water at 20 °C (Re = {reynolds:.0f}). Read K_V for this Re from "
                    "figure B.1 of GB/T 150.1 and enter it; the result has K_V = 1.",
                )
        return _check_area(v, out, ctx)
    _reject_extra(v, liquid_inputs, medium)
    _need(v, ("heat_capacity_ratio", "molar_mass", "temperature"), medium)
    k = v["heat_capacity_ratio"]
    z = 1.0 if v["compressibility_factor"] is None else v["compressibility_factor"]
    root = math.sqrt(z * (v["temperature"] + 273.0) / v["molar_mass"])
    ratio = po / pf
    critical = critical_pressure_ratio(k)
    out["critical_pressure_ratio"] = critical
    if ratio <= critical or v["device"] == "balanced_valve":
        out["gas_characteristic"] = gas_characteristic(k)
        out["required_area"] = w * root / (1000.0 * out["gas_characteristic"] * coeff * kb * kc * pf)
    else:
        out["subcritical_characteristic"] = subcritical_characteristic(k, ratio)
        out["required_area"] = (
            1.79e-2 * w * root / (out["subcritical_characteristic"] * coeff * kc * math.sqrt((pf - po) * pf))
        )
    if ratio > critical:
        equation = (
            "K_b must come from the maker for this back pressure"
            if v["device"] == "balanced_valve"
            else "the subcritical equation is used"
        )
        ctx.warn(
            "subcritical_flow",
            f"The back pressure ratio {ratio:.3f} is above the critical ratio {critical:.3f}: {equation}.",
        )
    return _check_area(v, out, ctx)


def _check_area(v, out, ctx):
    area = v["selected_area"]
    if area is not None and area < out["required_area"] * (1.0 - 1.0e-9):
        ctx.warn(
            "selected_area_too_small",
            f"The selected area ({area:.4g} mm²) is below the required area ({out['required_area']:.4g} mm²).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Safety valve sizing to GB/T 150.1 Annex B",
        version="2.0.0",
        summary=(
            "Required discharge area of a safety valve or bursting disc in the form of GB/T 150.1 Annex B: gas "
            "in critical or subcritical flow, saturated or superheated steam up to 22.06 MPa and liquid, with the "
            "back pressure factor and a bursting disc before the valve."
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
                "saturated_steam: at least 98 % dry, needs nothing more. superheated_steam: needs superheat_factor. "
                "liquid: needs density. No default.",
                kind="choice",
                choices=MEDIA,
            ),
            MASS_FLOW,
            RELIEVING_PRESSURE,
            Param(
                "discharge_coefficient",
                "Effective discharge coefficient K. For a first selection the standard gives 0.975 (gas and steam) "
                "and 0.65 (liquid) for a safety valve, and 0.62 for a bursting disc, or for gas 0.68, 0.73 or 0.80 by "
                "the inlet shape of table B.8. No default.",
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
                "device",
                "Relief device. A balanced valve needs back_pressure_factor.",
                kind="choice",
                choices=DEVICES,
                default="conventional_valve",
                default_reason="the usual device; its back pressure factor is 1",
            ),
            Param(
                "back_pressure_factor",
                "Back pressure factor of a balanced valve from its maker: K_b for gas and steam, K_w for liquid. It is 1 "
                "for the other devices.",
                symbol="K_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "disc_upstream",
                "Bursting disc installed before the safety valve: the combination factor K_c is then 0.9, else 1.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a valve or disc alone",
            ),
            Param(
                "superheat_factor",
                "Superheat factor K_SH from table B.9 of the standard (superheated_steam only).",
                symbol="K_SH",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "selected_area",
                "Discharge area of the device you selected. Optional. For a liquid it gives the capacity and the "
                "Reynolds number at this area.",
                unit="mm**2",
                symbol="A'",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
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
                "Viscosity correction K_V from figure B.1 of the standard (liquid only). Taken as 1 when not "
                "given, which is right for liquids no more viscous than water at 20 °C.",
                symbol="K_V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "viscosity",
                "Dynamic viscosity (liquid only). Optional, for the Reynolds number used to read K_V.",
                unit="mPa*s",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("required_area", "Minimum discharge area.", "mm**2", "A"),
            Output("gas_characteristic", "Gas characteristic coefficient of critical flow (gas).", "1", "C_g"),
            Output("subcritical_characteristic", "Gas characteristic coefficient of subcritical flow.", "1", "C_s"),
            Output(
                "critical_pressure_ratio",
                "Back pressure ratio below which gas flow is critical.",
                "1",
                "r_c",
                intermediate=True,
            ),
            Output("steam_pressure_factor", "Correction for steam above 10.34 MPa (1 below).", "1", "K_N"),
            Output("capacity", "Capacity of the selected area (liquid).", "kg/h", "W"),
            Output(
                "reynolds_number",
                "Reynolds number at the selected or required area (liquid with viscosity).",
                "1",
                "Re",
            ),
            Output("combination_factor", "Factor for a bursting disc before the valve.", "1", "K_c", intermediate=True),
        ),
        formulas=(
            "A = W_s/(1000·C_g·K·K_b·K_c·p_f)·√(Z·(273 + T_f)/M)",
            "C_g = 0.03948·√(k·(2/(k+1))^((k+1)/(k−1)))",
            "A = 1.79×10⁻²·W_s/(C_s·K·K_c)·√(Z·(273 + T_f)/(M·(p_f − p_o)·p_f))",
            "C_s = √(k/(k−1)·r^(2/k)·(1 − r^((k−1)/k))/(1 − r)), r = p_o/p_f",
            "r_c = (2/(k+1))^(k/(k−1))",
            "A = 0.19·W_s/(p_f·K·K_b·K_c·K_N·K_SH)",
            "K_N = (27.64·p_f − 1000)/(33.24·p_f − 1061) for p_f > 10.34 MPa",
            "A = 0.196·W_s/(K·K_w·K_c·K_V·√(ρ·(p_f − p_o)))",
            "W = 5.102·A'·K·K_w·K_c·K_V·√(ρ·(p_f − p_o))",
            "Re = 0.313·W/(μ·√A'), W with K_V = 1",
        ),
        assumptions=(
            "Units inside the formulas are those of the standard: W_s in kg/h, pressures in MPa absolute, T_f in "
            "°C, M in kg/kmol, ρ in kg/m³, μ in Pa·s, A in mm².",
            "Single-phase flow. Gas follows the ideal gas equations with constant k, corrected by Z.",
            "Steam flow is critical.",
        ),
        limitations=(
            "The required relieving rate itself (fire, blocked outlet, heat input) is not calculated here; "
            "see P-909 and P-911 for API-based rates.",
            "Wet steam and two-phase flow are not covered. Size steam above 649 °C as a gas.",
            "K_V, K_SH and the factors of a balanced valve are inputs, not calculated.",
        ),
        sources=(GB_150,),
        related=("mechanical/P-906", "mechanical/P-901", "mechanical/P-902", "mechanical/P-903"),
        formula=_formula,
    )
)
