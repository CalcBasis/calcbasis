"""mechanical/P-914 — built-up back pressure in a relief valve discharge pipe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p401_gas_density_flow import COMPRESSIBILITY, HEAT_CAPACITY_RATIO, MOLAR_MASS, TEMPERATURE, gas_constant_term

CALC_ID = "mechanical/P-914"

ISOTHERMAL = Source(
    title="Isothermal compressible flow in a pipe, solved backwards from the pipe exit",
    license_status="own_derivation",
    note="p_1² − p_2² = G²·(Z·R·T/M)·(f·L/D + ΣK + 2·ln(p_1/p_2)), the relation of mechanical/P-405, solved "
    "for the upstream pressure. The exit pressure cannot fall below G·√(Z·R·T/M), where the isothermal flow "
    "chokes; if the surroundings are at a lower pressure the exit stays at that value.",
)
API_521_OUTLET = Source(
    title="API Standard 521 and API Standard 520 Part II: discharge piping of pressure-relief valves",
    license_status="method_cited",
    note="Source of the practice of sizing tail pipes by isothermal flow working back from the outlet with "
    "the rated capacity of the valve, and of the customary limit on built-up back pressure of 10 % of set "
    "pressure for conventional valves at 10 % overpressure. Quoted from general knowledge of the standards, "
    "not read.",
)


def upstream_pressure(flux: float, a: float, resistance: float, p2: float) -> float:
    """Inlet pressure of an isothermal pipe section with exit pressure p2 (Pa), flux G and a = Z·R·T/M."""
    if resistance <= 0.0:
        return p2

    def residual(p: float) -> float:
        return p**2 - p2**2 - flux**2 * a * (resistance + 2.0 * math.log(p / p2))

    low = high = p2
    step = p2
    while True:
        high += step
        step *= 2.0
        if residual(high) >= 0.0:
            break
    for _ in range(200):
        mid = 0.5 * (low + high)
        if residual(mid) < 0.0:
            low = mid
        else:
            high = mid
        if high - low <= 1e-13 * high:
            break
    return 0.5 * (low + high)


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    flux = v["mass_flow"] / 3600.0 / (math.pi / 4.0 * d**2)
    a = gas_constant_term(v["compressibility_factor"], v["temperature"], v["molar_mass"])
    k = v["heat_capacity_ratio"]
    p_out = v["outlet_pressure"] * 1e3
    p_choke = flux * math.sqrt(a)
    p2 = max(p_out, p_choke)
    resistance = v["friction_factor"] * v["length"] / d + v["fittings_k"]
    p1 = upstream_pressure(flux, a, resistance, p2)
    out = {
        "valve_outlet_pressure": p1 / 1e3,
        "built_up_back_pressure": (p1 - p_out) / 1e3,
        "exit_pressure": p2 / 1e3,
        "exit_mach_number": flux / p2 * math.sqrt(a / k),
        "valve_outlet_mach_number": flux / p1 * math.sqrt(a / k),
    }
    if p_choke > p_out:
        ctx.warn(
            "exit_is_choked",
            f"The flow chokes at the pipe exit: the exit pressure stays at {p2 / 1e3:.0f} kPa abs, above the "
            "outlet pressure given. Expect high noise and reaction force; a larger pipe is usually needed.",
        )
    set_pressure = v["set_pressure"]
    if set_pressure is not None:
        ratio = (p1 - p_out) / 1e3 / set_pressure * 100.0
        out["back_pressure_ratio"] = ratio
        if ratio > 10.0:
            ctx.warn(
                "built_up_back_pressure_above_10_percent",
                f"Built-up back pressure is {ratio:.1f} % of set pressure. A conventional valve at 10 % "
                "overpressure is limited to 10 %; enlarge the pipe or use a balanced bellows or pilot valve.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Relief valve outlet pipe back pressure",
        version="1.0.0",
        summary=(
            "Built-up back pressure at a relief valve outlet for gas or vapour flow in the discharge pipe, "
            "by isothermal compressible flow worked back from the pipe exit, with the exit choking check, "
            "Mach numbers, and the ratio to set pressure against the 10 % limit for conventional valves."
        ),
        keywords=(
            "built-up back pressure",
            "relief valve tail pipe",
            "PSV outlet line sizing",
            "discharge pipe Mach number",
            "API 521 isothermal outlet",
            "安全阀出口背压",
            "排放管背压",
            "积聚背压",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Flow in the discharge pipe: the rated capacity of the valve, not the required relief load.",
                unit="kg/h",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inside_diameter",
                "Inside diameter of the discharge pipe.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the discharge pipe.",
                unit="m",
                symbol="L",
                hard_min=0.0,
            ),
            Param(
                "friction_factor",
                "Darcy friction factor of the pipe (mechanical/P-303). Discharge pipes run fully turbulent, so "
                "the fully rough value for the relative roughness applies. No default.",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.008,
                soft_max=0.06,
                range_reason="Darcy friction factors of commercial pipe in turbulent flow lie in this range; a "
                "value four times smaller suggests a Fanning factor was given.",
            ),
            Param(
                "fittings_k",
                "Sum of resistance coefficients of bends and fittings, without the exit loss. Give 0 if none; "
                "there is no default.",
                symbol="ΣK",
                hard_min=0.0,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure the pipe discharges into: atmospheric pressure for a vent, or the header "
                "pressure (the superimposed back pressure) for a closed system. No default.",
                unit="kPa",
                symbol="p_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            TEMPERATURE,
            MOLAR_MASS,
            COMPRESSIBILITY,
            HEAT_CAPACITY_RATIO,
            Param(
                "set_pressure",
                "Set pressure of the valve, gauge. Optional: when given, the built-up back pressure is "
                "returned as a percentage of it.",
                unit="kPa",
                symbol="P_set",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("built_up_back_pressure", "Pressure rise at the valve outlet caused by the flow.", "kPa", "Δp_b"),
            Output("back_pressure_ratio", "Built-up back pressure as a percentage of set pressure.", "percent", "r_b"),
            Output("valve_outlet_pressure", "Absolute pressure at the valve outlet flange.", "kPa", "p_1"),
            Output("exit_pressure", "Absolute pressure in the pipe at its exit.", "kPa", "p_2"),
            Output("exit_mach_number", "Mach number at the pipe exit.", "", "Ma_2"),
            Output("valve_outlet_mach_number", "Mach number at the valve outlet.", "", "Ma_1"),
        ),
        formulas=(
            "G = 4·W/(π·D²)",
            "p_2 = max(p_a, G·√(Z·R·T/M))",
            "p_1² − p_2² = G²·(Z·R·T/M)·(f·L/D + ΣK + 2·ln(p_1/p_2))",
            "Δp_b = p_1 − p_a",
            "Ma = (G/p)·√(Z·R·T/(k·M))",
        ),
        assumptions=(
            "Single-phase gas or vapour at constant temperature along the pipe, with constant Z.",
            "The temperature given is that in the discharge pipe, downstream of the valve.",
            "One pipe size from the valve outlet to the exit. For a pipe with size changes or a header that "
            "collects several flows, use mechanical/P-918.",
        ),
        limitations=(
            "Isothermal flow is the usual conservative simplification; an adiabatic (Fanno) calculation, "
            "mechanical/P-406, gives slightly lower back pressure.",
            "The exit choking pressure uses the isothermal limit G·√(Z·R·T/M), which is √k times the adiabatic "
            "sonic value, so the Mach number shown at a choked exit is 1/√k.",
            "Two-phase and flashing discharge are not covered.",
            "Total back pressure for a balanced valve also includes the superimposed pressure; the capacity "
            "correction K_b comes from the valve maker.",
        ),
        sources=(ISOTHERMAL, API_521_OUTLET),
        related=("mechanical/P-405", "mechanical/P-901", "mechanical/P-913", "mechanical/P-915", "mechanical/P-918"),
        formula=_formula,
    )
)
