"""mechanical/P-412 — control valve sizing for gases and vapours: Kv/Cv with expansion factor and choking."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p315_control_valve_liquid import KV_PER_CV, N2, piping_losses
from .p401_gas_density_flow import COMPRESSIBILITY, HEAT_CAPACITY_RATIO, MOLAR_MASS, T0, TEMPERATURE

CALC_ID = "mechanical/P-412"

N5 = 1.8e-3  # Kv with mm
N9 = 24.6  # Kv with m³/h at 0 °C and 101.325 kPa, kPa, K
NORMAL_MOLAR_VOLUME = 22.41396  # m³/kmol at 0 °C and 101.325 kPa

IEC_GAS = Source(
    title="Sizing equations for control valves, compressible turbulent flow (form of IEC 60534-2-1 / ISA-75.01.01)",
    license_status="method_cited",
    note="Kv = Q_n/(N9·F_P·p₁·Y)·√(M·T·Z/x), with Y = 1 − x/(3·F_γ·x_TP), F_γ = k/1.4, the pressure ratio x "
    "limited to F_γ·x_TP (choked flow, Y = 2/3), and x_TP = x_T/F_P²/(1 + x_T·ζ₁/N5·(Kv/d²)²). N9 = 24.6 for "
    "Kv with the flow in m³/h at 0 °C and 101.325 kPa; N5 = 0.0018 and N2 = 0.0016 for mm. Written from the "
    "equations as implemented in the open-source fluids library (MIT licence) and equal to it without reducers. "
    "With reducers this calculation puts x_TP into the expansion factor and solves the implicit equation to "
    "convergence; the library keeps x_T in Y and stops within 1 %, so for the service of the standard's example "
    "3 it returns Kv 72.6 where this calculation returns 70.9. The standard itself was not read, so which of the "
    "two it prints is not confirmed.",
    url="https://fluids.readthedocs.io/fluids.control_valve.html",
)


def capacity(kv: float, x: float, f_gamma: float, xt: float, d, inlet: float, total: float) -> dict:
    """Flow group Q_n·√(M·T·Z)/(N9·p₁) that a valve of this Kv passes, with the factors used."""
    if d is None:
        fp, xtp = 1.0, xt
    else:
        rel = (kv / d**2) ** 2
        fp = 1.0 / math.sqrt(1.0 + total / N2 * rel)
        xtp = xt / fp**2 / (1.0 + xt * inlet / N5 * rel)
    limit = f_gamma * xtp
    x_eff = min(x, limit)
    y = 1.0 - x_eff / (3.0 * limit)
    return {"group": kv * fp * y * math.sqrt(x_eff), "fp": fp, "xtp": xtp, "y": y, "limit": limit}


def _formula(v, ctx):
    mass = v["mass_flow"] * 3600.0
    p1, p2 = v["inlet_pressure"], v["outlet_pressure"]
    temp, mm, z, k = v["temperature"] + T0, v["molar_mass"], v["compressibility_factor"], v["heat_capacity_ratio"]
    xt = v["pressure_differential_ratio_factor"]
    sizes = (v["valve_size"], v["inlet_pipe_diameter"], v["outlet_pipe_diameter"])
    if p2 >= p1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outlet pressure ({p2:g} kPa) must be below the inlet pressure ({p1:g} kPa).",
            hint="Both are absolute pressures at the valve.",
        )
    given = [s is not None for s in sizes]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give valve_size, inlet_pipe_diameter and outlet_pipe_diameter together, or none of them.",
            hint="Without the three sizes the valve is taken as line size (F_P = 1).",
        )
    d, inlet, total = None, 0.0, 0.0
    if all(given):
        d, d1, d2 = sizes
        if d > d1 or d > d2:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the valve size ({d:g} mm) cannot be larger than the pipe ({d1:g} mm inlet, {d2:g} mm "
                "outlet).",
                hint="The piping factors are for a valve between reducers.",
            )
        inlet, total = piping_losses(d, d1, d2)
    normal_flow = mass / mm * NORMAL_MOLAR_VOLUME
    target = normal_flow * math.sqrt(mm * temp * z) / (N9 * p1)
    x, f_gamma = (p1 - p2) / p1, k / 1.4
    high = target
    while capacity(high, x, f_gamma, xt, d, inlet, total)["group"] < target:
        high *= 2.0
        if high > 1e12 * target:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: no valve of {d:g} mm between these reducers can pass the flow: the reducers alone "
                "limit it.",
                hint="Use a larger valve size or check the flow and pressures.",
            )
    low = 0.0
    for _ in range(200):
        mid = 0.5 * (low + high)
        if capacity(mid, x, f_gamma, xt, d, inlet, total)["group"] < target:
            low = mid
        else:
            high = mid
        if high - low <= 1e-14 * high:
            break
    kv = 0.5 * (low + high)
    state = capacity(kv, x, f_gamma, xt, d, inlet, total)
    if x >= state["limit"]:
        ctx.warn(
            "choked_flow",
            f"The flow is choked: x = Δp/p₁ = {x:.3f} is at or above F_γ·x_TP = {state['limit']:.3f}, so lowering "
            "the outlet pressure further gives no more flow. Expect sonic velocity in the trim and high noise; "
            "check the outlet velocity and consider low-noise trim.",
        )
    return {
        "kv": kv,
        "cv": kv / KV_PER_CV,
        "expansion_factor": state["y"],
        "pressure_drop_ratio": x,
        "choked_pressure_drop_ratio": state["limit"],
        "piping_geometry_factor": state["fp"],
        "ratio_factor_with_fittings": state["xtp"],
        "normal_volumetric_flow": normal_flow,
        "specific_heat_ratio_factor": f_gamma,
    }


def _pressure(name: str, description: str, symbol: str) -> Param:
    return Param(name, description, unit="kPa", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


def _size(name: str, description: str, symbol: str) -> Param:
    return Param(name, description, unit="mm", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Control valve sizing for gases",
        version="1.0.0",
        summary=(
            "Required flow coefficient Kv (and Cv) of a control valve for a gas or vapour in turbulent flow: "
            "Kv = Q_n/(N9·F_P·p₁·Y)·√(M·T·Z/x), with the expansion factor Y = 1 − x/(3·F_γ·x_TP) and choked flow "
            "when x = Δp/p₁ reaches F_γ·x_TP. Reducers on either side of a valve smaller than the line are "
            "covered by F_P and x_TP."
        ),
        keywords=(
            "control valve sizing gas",
            "gas Kv Cv calculation",
            "expansion factor Y control valve",
            "pressure differential ratio factor xT",
            "choked gas flow valve",
            "气体调节阀口径",
            "膨胀系数 Y",
            "压差比系数 xT",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Mass flow of gas or vapour through the valve.",
                unit="kg/s",
                symbol="ṁ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _pressure("inlet_pressure", "Absolute pressure at the valve inlet.", "p_1"),
            _pressure("outlet_pressure", "Absolute pressure at the valve outlet.", "p_2"),
            TEMPERATURE,
            MOLAR_MASS,
            COMPRESSIBILITY,
            HEAT_CAPACITY_RATIO,
            Param(
                "pressure_differential_ratio_factor",
                "Pressure differential ratio factor x_T of the valve without fittings at choked flow, from the "
                "valve maker at the sizing travel. No default: it sets both the expansion factor and the choking "
                "point, and it varies widely between valve styles.",
                symbol="x_T",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.1,
                range_reason="published x_T values lie between about 0.1 and 0.85.",
            ),
            _size(
                "valve_size",
                "Nominal valve size (inside diameter of the valve ends). Give it with both pipe diameters when the "
                "valve is smaller than the line.",
                "d",
            ),
            _size("inlet_pipe_diameter", "Inside diameter of the upstream pipe.", "D_1"),
            _size("outlet_pipe_diameter", "Inside diameter of the downstream pipe.", "D_2"),
        ),
        outputs=(
            Output("kv", "Required Kv (m³/h of water at 1 bar drop).", "1", "K_v"),
            Output("cv", "Required Cv (US gal/min of water at 1 psi drop), Kv/0.865.", "1", "C_v"),
            Output("expansion_factor", "Expansion factor (2/3 when choked).", "1", "Y"),
            Output("pressure_drop_ratio", "Pressure drop over absolute inlet pressure.", "1", "x"),
            Output("choked_pressure_drop_ratio", "Ratio at which the flow chokes, F_γ·x_TP.", "1", "x_choked"),
            Output("piping_geometry_factor", "Piping geometry factor (1 without reducers).", "1", "F_P"),
            Output("ratio_factor_with_fittings", "x_T corrected for the reducers (x_T without them).", "1", "x_TP"),
            Output(
                "normal_volumetric_flow",
                "Flow as volume at 0 °C and 101.325 kPa, the basis of the constant N9.",
                "m**3/h",
                "Q_n",
                intermediate=True,
            ),
            Output("specific_heat_ratio_factor", "F_γ = k/1.4.", "1", "F_γ", intermediate=True),
        ),
        formulas=(
            "x = (p₁ − p₂)/p₁, F_γ = k/1.4",
            "Y = 1 − x/(3·F_γ·x_TP), with x not above F_γ·x_TP",
            "Kv = Q_n/(N9·F_P·p₁·Y)·√(M·T·Z/x)",
            "F_P = 1/√(1 + Σζ/N2·(Kv/d²)²), x_TP = x_T/F_P²/(1 + x_T·ζ₁/N5·(Kv/d²)²)",
        ),
        assumptions=(
            "Single-phase gas or vapour in fully turbulent flow through the valve (valve Reynolds number above "
            "10 000), so the Reynolds number factor is 1.",
            "Density follows the gas law with the given Z at inlet conditions.",
            "Reducers are short concentric reducers directly on the valve, with the same loss coefficients as "
            "in mechanical/P-315.",
            "With reducers, Kv is found by bisection as the value at which the valve passes the required flow.",
        ),
        limitations=(
            "Small-flow trims and laminar or transitional flow need the Reynolds number factor F_R and are not "
            "covered.",
            "This is the required Kv at one operating point. Selecting a valve also needs the maker's Kv "
            "against travel and the x_T at that travel.",
            "No noise prediction and no outlet velocity check, both of which often govern gas valve selection.",
            "Not for two-phase flow or for vapours that condense in the valve.",
        ),
        sources=(IEC_GAS,),
        related=("mechanical/P-315", "mechanical/P-401", "mechanical/P-404", "mechanical/P-408"),
        formula=_formula,
    )
)
