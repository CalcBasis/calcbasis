"""mechanical/P-407 — compressible flow through a line of total resistance K with a net expansion factor Y."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER
from .p401_gas_density_flow import COMPRESSIBILITY, HEAT_CAPACITY_RATIO, MOLAR_MASS, TEMPERATURE, gas_constant_term
from .p406_adiabatic_gas_flow import FANNO, mach_from_parameter, outlet_state

CALC_ID = "mechanical/P-407"

Y_METHOD = Source(
    title="Net expansion factor Y for compressible flow through a pipe system of resistance K (the form used "
    "in Crane Technical Paper 410)",
    license_status="own_derivation",
    note="ṁ = Y·A·√(2·ρ_1·Δp/K), with a limiting Δp/p_1 and Y at sonic outlet velocity. Crane TP-410 gives Y "
    "and the sonic limits as charts and tables; they are not reproduced here and the publication was not read "
    "for this entry. Y is instead calculated from the exact adiabatic (Fanno) solution for a perfect gas with "
    "the whole of K treated as friction, which is what such charts plot. As a plausibility check, the limiting "
    "values calculated this way for k = 1.4 and 1.3 and K from 1.2 to 100 were compared with the Crane table "
    "values as remembered: Δp/p_1 agrees within about 1 % and Y within about 2 %.",
)


def sonic_limit(resistance: float, k: float) -> tuple[float, float, float]:
    """Inlet Mach number, Δp/p_1 and Y when the outlet is sonic."""
    mach_1 = mach_from_parameter(resistance, k)
    ratio = 1.0 - mach_1 * math.sqrt((2.0 + (k - 1.0) * mach_1**2) / (k + 1.0))
    return mach_1, ratio, expansion_factor(mach_1, ratio, resistance, k)


def expansion_factor(mach_1: float, drop_ratio: float, resistance: float, k: float) -> float:
    # G² = k·p_1·ρ_1·Ma_1² and Y² = G²·K/(2·ρ_1·Δp)
    return mach_1 * math.sqrt(k * resistance / (2.0 * drop_ratio))


def _formula(v, ctx):
    k, resistance = v["heat_capacity_ratio"], v["resistance_coefficient"]
    p1, p2 = v["inlet_pressure"] * 1e3, v["outlet_pressure"] * 1e3
    if p2 >= p1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outlet pressure ({p2 / 1e3:g} kPa) must be below the inlet pressure ({p1 / 1e3:g} kPa).",
            hint="Both are absolute pressures.",
        )
    a = gas_constant_term(v["compressibility_factor"], v["temperature"], v["molar_mass"])  # p_1/ρ_1
    rho1 = p1 / a
    area = math.pi / 4.0 * (v["inside_diameter"] * 1e-3) ** 2
    mach_s, ratio_s, y_s = sonic_limit(resistance, k)
    ratio = (p1 - p2) / p1
    choked = ratio >= ratio_s
    if choked:
        mach_1, ratio_used, y = mach_s, ratio_s, y_s
        ctx.warn(
            "choked_flow",
            f"The flow is choked: the available pressure drop is {ratio:.1%} of the inlet pressure, above the "
            f"sonic limit of {ratio_s:.1%} for K = {resistance:g}. The flow shown is the maximum; the rest of "
            "the drop takes place in shock waves beyond the pipe end.",
        )
    else:
        low, high = 1.0e-9, mach_s
        for _ in range(200):
            mid = 0.5 * (low + high)
            if outlet_state(mid, resistance, k)[1] > p2 / p1:
                low = mid
            else:
                high = mid
        mach_1, ratio_used = 0.5 * (low + high), ratio
        y = expansion_factor(mach_1, ratio_used, resistance, k)
    drop = ratio_used * p1
    mass = y * area * math.sqrt(2.0 * rho1 * drop / resistance)
    return {
        "expansion_factor": y,
        "mass_flow": mass,
        "pressure_drop_used": drop / 1e3,
        "flow_is_choked": 1.0 if choked else 0.0,
        "sonic_pressure_drop_ratio": ratio_s,
        "sonic_expansion_factor": y_s,
        "inlet_density": rho1,
        "inlet_mach": mach_1,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compressible flow with net expansion factor Y and sonic limit",
        version="1.0.0",
        summary=(
            "Mass flow of a gas through a line whose total resistance coefficient K is known, in the form "
            "ṁ = Y·A·√(2·ρ_1·Δp/K). The net expansion factor Y and the limiting pressure drop at sonic outlet "
            "velocity are calculated from the adiabatic (Fanno) solution rather than read from charts."
        ),
        keywords=(
            "net expansion factor Y",
            "Crane compressible flow",
            "sonic velocity limit pipe",
            "gas discharge through pipe K",
            "choked pipe flow",
            "膨胀系数 Y",
            "可压缩流动 阻力系数",
            "音速极限",
        ),
        inputs=(
            Param(
                "inlet_pressure",
                "Absolute pressure upstream of the resistance.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure at the discharge (atmosphere or the downstream vessel).",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
            ),
            Param(
                "resistance_coefficient",
                "Total resistance coefficient of the line, f·L/d plus the K of all fittings, entrance and exit, "
                "referred to the inside diameter given (mechanical/P-309 and P-303 give the parts).",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=1.0,
                range_reason="below K of about 1 the line behaves as a nozzle or orifice; use mechanical/P-408.",
            ),
            DIAMETER,
            TEMPERATURE,
            MOLAR_MASS,
            HEAT_CAPACITY_RATIO,
            COMPRESSIBILITY,
        ),
        outputs=(
            Output("mass_flow", "Mass flow through the line; the maximum when the flow is choked.", "kg/s", "ṁ"),
            Output("expansion_factor", "Net expansion factor at the pressure drop used.", "1", "Y"),
            Output(
                "pressure_drop_used",
                "Pressure drop used in the flow formula: the available drop, or the sonic limit when choked.",
                "kPa",
                "Δp",
            ),
            Output("flow_is_choked", "1 when the outlet velocity is sonic, otherwise 0.", "1"),
            Output(
                "sonic_pressure_drop_ratio",
                "Pressure drop over inlet pressure at which the outlet becomes sonic.",
                "1",
                "x_s",
            ),
            Output("sonic_expansion_factor", "Net expansion factor at the sonic limit.", "1", "Y_s"),
            Output("inlet_density", "Gas density at the inlet.", "kg/m**3", "ρ_1", intermediate=True),
            Output("inlet_mach", "Mach number at the inlet.", "1", "Ma_1", intermediate=True),
        ),
        formulas=(
            "ṁ = Y·A·√(2·ρ_1·Δp/K)",
            "K = (1 − Ma_1²)/(k·Ma_1²) − (1 − Ma_2²)/(k·Ma_2²) + ((k + 1)/(2k))·ln(Ma_1²·(2 + (k − 1)·Ma_2²)/"
            "(Ma_2²·(2 + (k − 1)·Ma_1²)))",
            "p_2/p_1 = (Ma_1/Ma_2)·√((2 + (k − 1)·Ma_1²)/(2 + (k − 1)·Ma_2²))",
            "Y = Ma_1·√(k·K·p_1/(2·Δp))",
            "x_s = 1 − Ma_1s·√((2 + (k − 1)·Ma_1s²)/(k + 1))  (Ma_2 = 1)",
        ),
        assumptions=(
            "Perfect gas, adiabatic flow, constant bore; the whole of K acts as distributed friction.",
            "The inlet pressure, temperature and density are the state at the start of the resistance.",
            "K does not change with the flow (fully turbulent friction factor).",
        ),
        limitations=(
            "Not for K below about 1 (nozzles and orifices: mechanical/P-408) or for lines of changing bore.",
            "Long, uninsulated lines are closer to isothermal: mechanical/P-405.",
            "When the friction factor must follow the Reynolds number, use mechanical/P-406.",
        ),
        sources=(Y_METHOD, FANNO),
        related=("mechanical/P-406", "mechanical/P-405", "mechanical/P-408", "mechanical/P-309"),
        formula=_formula,
    )
)
