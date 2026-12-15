"""mechanical/P-405 — isothermal compressible flow of a gas in a pipe."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p303_friction_factor import COLEBROOK, METHOD_PARAM, friction_factor
from .p304_darcy_weisbach import DIAMETER, LENGTH, ROUGHNESS, VISCOSITY, warn_rough
from .p401_gas_density_flow import COMPRESSIBILITY, MOLAR_MASS, TEMPERATURE, gas_constant_term

CALC_ID = "mechanical/P-405"

ISOTHERMAL = Source(
    title="Isothermal flow of a perfect gas in a pipe with friction (complete isothermal equation)",
    license_status="method_cited",
    note="ṁ² = A²·(p_1² − p_2²)/((Z·R·T/M)·(f·L/d + ΣK + 2·ln(p_1/p_2))), the integrated momentum equation at "
    "constant temperature; given in Crane Technical Paper 410 and in fluid mechanics texts. The maximum "
    "(limiting) flow is reached when the outlet velocity equals √(Z·R·T/M).",
)


class _Quiet:
    def warn(self, *args, **kwargs) -> None:
        pass


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    area = math.pi / 4.0 * d**2
    rr = v["roughness"] / v["inside_diameter"]
    mu = v["dynamic_viscosity"] * 1e-3
    a = gas_constant_term(v["compressibility_factor"], v["temperature"], v["molar_mass"])  # p/ρ, J/kg
    p1 = v["inlet_pressure"] * 1e3
    length_term = v["length"] / d
    k_sum = v["fittings_k"]
    mass, p2 = v["mass_flow"], v["outlet_pressure"]
    if (mass is None) == (p2 is None):
        raise CalcError(
            "missing_input" if mass is None else "invalid_value",
            f"{CALC_ID}: give either mass_flow (to get the outlet pressure) or outlet_pressure (to get the "
            "flow), " + ("neither was given." if mass is None else "not both."),
            hint="Leave out the quantity you want calculated.",
        )
    if mass is not None:
        flux = mass / area
        re = flux * d / mu
        f = friction_factor(re, rr, v["method"], ctx)
        resistance = f * length_term + k_sum
        p_limit = flux * math.sqrt(a)  # outlet pressure at which the outlet velocity reaches √(p/ρ)

        def residual(p: float) -> float:
            return p1**2 - p**2 - flux**2 * a * (resistance + 2.0 * math.log(p1 / p))

        if p_limit >= p1 or residual(p_limit) < 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: this pipe cannot pass {mass:g} kg/s from "
                f"{p1 / 1e3:g} kPa; the flow is above the limiting (choked) isothermal flow. No result is "
                "returned.",
                hint="Lower the flow, raise the inlet pressure or use a larger pipe. Give outlet_pressure "
                "instead to get the flow the pipe does pass.",
            )
        low, high = p_limit, p1
        for _ in range(200):
            mid = 0.5 * (low + high)
            if residual(mid) > 0.0:
                low = mid
            else:
                high = mid
            if high - low <= 1e-12 * p1:
                break
        p2 = 0.5 * (low + high)
    else:
        p2 *= 1e3
        if p2 >= p1:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the outlet pressure ({p2 / 1e3:g} kPa) must be below the inlet pressure "
                f"({p1 / 1e3:g} kPa).",
                hint="Both are absolute pressures.",
            )
        quiet = _Quiet()
        f = friction_factor(1.0e8, rr, v["method"], quiet) if rr > 0.0 else 0.015
        flux = 0.0
        for _ in range(200):
            new_flux = math.sqrt((p1**2 - p2**2) / (a * (f * length_term + k_sum + 2.0 * math.log(p1 / p2))))
            re = new_flux * d / mu
            f = friction_factor(re, rr, v["method"], quiet)
            if abs(new_flux - flux) <= 1e-12 * new_flux:
                flux = new_flux
                break
            flux = new_flux
        re = flux * d / mu
        f = friction_factor(re, rr, v["method"], ctx)
        if flux * math.sqrt(a) > p2 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: with an outlet pressure of {p2 / 1e3:g} kPa the "
                "outlet velocity would exceed the isothermal limit √(Z·R·T/M); the flow is choked and the "
                "pressure at the pipe end stays above the given outlet pressure. No result is returned.",
                hint="Raise outlet_pressure until the calculation returns; the flow no longer increases below "
                "that pressure.",
            )
        mass = flux * area
    warn_rough(rr, ctx)
    rho1, rho2 = p1 / a, p2 / a
    v1, v2 = flux / rho1, flux / rho2
    drop_fraction = (p1 - p2) / p1
    # the same line treated as incompressible with the inlet density
    incompressible = (f * length_term + k_sum) * flux**2 / (2.0 * rho1)
    if drop_fraction < 0.1:
        ctx.warn(
            "small_pressure_drop",
            f"The pressure drop is {drop_fraction:.1%} of the inlet pressure. Below about 10 % the "
            "incompressible Darcy-Weisbach calculation with the inlet density gives nearly the same result.",
        )
    return {
        "outlet_pressure": p2 / 1e3,
        "pressure_drop": (p1 - p2) / 1e3,
        "mass_flow": mass,
        "inlet_velocity": v1,
        "outlet_velocity": v2,
        "limiting_velocity_ratio": v2 / math.sqrt(a),
        "reynolds_number": re,
        "friction_factor": f,
        "inlet_density": rho1,
        "incompressible_pressure_drop": incompressible / 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Isothermal compressible gas flow in a pipe",
        version="1.0.0",
        summary=(
            "Pressure drop or mass flow of a gas in a pipe at constant temperature, allowing for the expansion "
            "of the gas along the line: ṁ² = A²·(p_1² − p_2²)/((Z·R·T/M)·(f·L/d + ΣK + 2·ln(p_1/p_2))). Give the "
            "mass flow to get the outlet pressure, or the outlet pressure to get the flow. Flows above the "
            "limiting (choked) isothermal flow are refused."
        ),
        keywords=(
            "compressible flow pressure drop",
            "isothermal gas flow",
            "gas pipe pressure drop",
            "compressed air line pressure drop",
            "Crane isothermal equation",
            "气体管道压降",
            "等温流动",
            "可压缩流",
        ),
        inputs=(
            DIAMETER,
            LENGTH,
            ROUGHNESS,
            Param(
                "inlet_pressure",
                "Absolute pressure at the pipe inlet.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            TEMPERATURE,
            MOLAR_MASS,
            VISCOSITY,
            Param(
                "mass_flow",
                "Mass flow of gas (mechanical/P-401 converts from standard volume flow). Give this to get "
                "the outlet pressure.",
                unit="kg/s",
                symbol="ṁ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure at the pipe outlet. Give this to get the flow.",
                unit="kPa",
                symbol="p_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fittings_k",
                "Sum of the resistance coefficients K of fittings and valves, referred to this bore.",
                symbol="ΣK",
                default=0.0,
                default_reason="straight pipe without fittings",
                hard_min=0.0,
            ),
            COMPRESSIBILITY,
            METHOD_PARAM,
        ),
        outputs=(
            Output("outlet_pressure", "Absolute outlet pressure, calculated or as given.", "kPa", "p_2"),
            Output("pressure_drop", "p_1 − p_2.", "kPa", "Δp"),
            Output("mass_flow", "Mass flow, calculated or as given.", "kg/s", "ṁ"),
            Output("outlet_velocity", "Velocity at the outlet, the highest in the line.", "m/s", "v_2"),
            Output("inlet_velocity", "Velocity at the inlet.", "m/s", "v_1"),
            Output(
                "limiting_velocity_ratio",
                "Outlet velocity over the isothermal limiting velocity √(Z·R·T/M); 1 means choked.",
                "1",
            ),
            Output("reynolds_number", "Reynolds number (constant along the line).", "1", "Re", intermediate=True),
            Output("friction_factor", "Darcy friction factor.", "1", "f", intermediate=True),
            Output("inlet_density", "Gas density at the inlet.", "kg/m**3", "ρ_1", intermediate=True),
            Output(
                "incompressible_pressure_drop",
                "Pressure drop if the gas kept its inlet density, for comparison.",
                "kPa",
                intermediate=True,
            ),
        ),
        formulas=(
            "ṁ² = A²·(p_1² − p_2²)/((Z·R·T/M)·(f·L/d + ΣK + 2·ln(p_1/p_2)))",
            "Re = 4·ṁ/(π·d·μ)",
            "v_2 = ṁ·Z·R·T/(A·M·p_2)",
            "v_2 ≤ √(Z·R·T/M)",
        ),
        assumptions=(
            "Constant temperature, Z and viscosity along the line; horizontal pipe of constant bore.",
            "Steady flow of a single-phase gas; the friction factor is constant because the Reynolds number is.",
        ),
        limitations=(
            "Short, uninsulated or fast lines are closer to adiabatic than isothermal; the difference in "
            "pressure drop is small except near choking.",
            "No elevation term; it is negligible for gases except in very tall risers.",
            "Long transmission lines usually use the general flow equation with an average Z and efficiency factor.",
        ),
        sources=(ISOTHERMAL, COLEBROOK),
        related=("mechanical/P-401", "mechanical/P-404", "mechanical/P-304", "mechanical/P-303"),
        formula=_formula,
    )
)
