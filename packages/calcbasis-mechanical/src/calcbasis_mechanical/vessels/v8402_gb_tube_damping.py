"""mechanical/V-8402 — logarithmic decrement of exchanger tube damping (GB/T 151 annex C.3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8402"
SUPPORT = 0.314  # formulas (C-15) and (C-19)
VISCOUS = 5.57  # formulas (C-16) and (C-18)
SQUEEZE = 138.2  # formula (C-17)
LIQUID_FLOOR = 0.0377  # clause C.3.3

GB151_C3 = Source(
    title="GB/T 151-2026, Heat exchangers, annex C, clause C.3 (logarithmic decrement), formulas (C-15) to (C-23)",
    publisher="SAC (Standardization Administration of China)",
    license_status="method_cited",
    note="Read from the standard: the decrement of the first mode in a gas from the baffle thickness and the "
    "span (C-15); in a liquid the sum of a viscous part and a squeeze-film part at the supports, with the value "
    "0.0377 recommended when the sum is smaller (C-16, C-17); in two-phase flow the sum of a viscous part with "
    "the mixture density and viscosity, a two-phase part with the void fraction function and the surface "
    "tension ratio, and the gas value (C-18 to C-23). The confinement function C_e of table C-4 depends on the "
    "pitch ratio and layout and is an input here; the table is not reproduced. The formulas are estimates the "
    "standard gives for the first mode. Verification: separate arithmetic; the standard's worked example takes "
    "the decrement as given, so there is no published value to compare with.",
)


def _need(v, names):
    missing = [name for name in names if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {', '.join(missing)} {'is' if len(missing) == 1 else 'are'} needed for this fluid.",
            hint="A liquid needs the tube diameter, mass, frequency, density, viscosity and C_e; two-phase flow "
            "also the gas density and viscosity, the void fraction and the surface tension ratio.",
        )


def _refuse(v, names, fluid):
    extra = [name for name in names if v[name] is not None]
    if extra:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: {', '.join(extra)} "
            f"{'does' if len(extra) == 1 else 'do'} not enter the damping in a {fluid}.",
            hint="Leave them out, or choose the fluid they belong to.",
        )


LIQUID = ("tube_od", "mass_per_length", "natural_frequency", "density", "kinematic_viscosity", "confinement_function")
TWO_PHASE = ("gas_density", "gas_kinematic_viscosity", "void_fraction", "surface_tension_ratio")


def void_function(void: float) -> float:
    """f(ε_g) of clause C.3.4."""
    if void < 0.4:
        return void / 0.4
    if void <= 0.7:
        return 1.0
    return 1.0 - (void - 0.7) / 0.3


def _formula(v, ctx):
    n = v["span_count"]
    if abs(n - round(n)) > 1e-9:
        raise CalcError("invalid_value", f"{CALC_ID}: the number of spans must be a whole number.", hint="2, 3, …")
    share = (n - 1.0) / n
    slender = v["baffle_thickness"] / 1000.0 / v["mean_span"]
    fluid = v["shell_fluid"]
    gas_part = SUPPORT * share * math.sqrt(slender)
    if fluid == "gas":
        _refuse(v, LIQUID + TWO_PHASE, "gas")
        return {"log_decrement": gas_part, "support_part": gas_part}
    _need(v, LIQUID)
    d = v["tube_od"] / 1000.0
    mass, f_1, rho, nu, c_e = (
        v["mass_per_length"],
        v["natural_frequency"],
        v["density"],
        v["kinematic_viscosity"],
        v["confinement_function"],
    )
    if fluid == "liquid":
        _refuse(v, TWO_PHASE, "liquid")
        viscous = VISCOUS * (d / mass) * math.sqrt(rho * rho * nu / f_1) * c_e
        squeeze = SQUEEZE * share * (rho * d * d / (f_1 * mass)) * slender**0.6
        total = viscous + squeeze
        return {
            "log_decrement": max(total, LIQUID_FLOOR),
            "viscous_part": viscous,
            "support_part": squeeze,
            "computed_sum": total,
        }
    _need(v, TWO_PHASE)
    void = v["void_fraction"]
    rho_tp = rho * (1.0 - void) + v["gas_density"] * void
    nu_tp = 1.0 / ((1.0 - void) / nu + void / v["gas_kinematic_viscosity"])
    viscous = VISCOUS * (d / mass) * math.sqrt(rho_tp * rho_tp * nu_tp / f_1) * c_e
    function = void_function(void)
    two_phase = SUPPORT * (rho * d * d / mass) * function * c_e * v["surface_tension_ratio"]
    return {
        "log_decrement": viscous + two_phase + gas_part,
        "viscous_part": viscous,
        "two_phase_part": two_phase,
        "support_part": gas_part,
        "mixture_density": rho_tp,
        "mixture_viscosity": nu_tp,
        "void_function": function,
    }


def _positive(name: str, text: str, unit: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Logarithmic decrement of exchanger tube damping (GB/T 151)",
        version="1.0.0",
        summary=(
            "Logarithmic decrement of the first vibration mode of a heat exchanger tube to GB/T 151 annex C: in "
            "a gas from the baffle thickness and span, in a liquid from viscous and squeeze-film damping, and in "
            "two-phase flow with the void fraction."
        ),
        keywords=(
            "logarithmic decrement",
            "tube damping",
            "flow-induced vibration",
            "squeeze film damping",
            "viscous damping",
            "two-phase damping",
            "GB/T 151",
            "对数衰减率",
            "阻尼",
            "换热管振动",
            "流体诱发振动",
        ),
        inputs=(
            Param(
                "shell_fluid",
                "Shell-side fluid: gas (or vapour), liquid or two-phase mixture.",
                kind="choice",
                choices=("gas", "liquid", "two_phase"),
            ),
            Param(
                "span_count",
                "Number of spans of the tube between the tubesheets.",
                unit="1",
                symbol="n",
                hard_min=2.0,
                hard_max=100.0,
            ),
            _positive("baffle_thickness", "Baffle thickness.", "mm", "t_b"),
            _positive("mean_span", "Mean of the three longest spans of the tube.", "m", "l_m"),
            _positive("tube_od", "Tube outside diameter (liquid, two-phase).", "mm", "d_o", False),
            _positive(
                "mass_per_length",
                "Tube mass per length with the fluid inside and the added mass (liquid, two-phase; V-8401).",
                "kg/m",
                "m",
                False,
            ),
            _positive("natural_frequency", "First natural frequency (liquid, two-phase; V-8401).", "Hz", "f_1", False),
            _positive("density", "Density of the liquid (liquid, two-phase).", "kg/m**3", "ρ_l", False),
            _positive("kinematic_viscosity", "Kinematic viscosity of the liquid.", "m**2/s", "ν_l", False),
            Param(
                "confinement_function",
                "Confinement function C_e from table C-4 for the pitch ratio and layout (liquid, two-phase).",
                unit="1",
                symbol="C_e",
                required=False,
                hard_min=1.0,
                hard_max=3.0,
            ),
            _positive("gas_density", "Density of the gas phase (two-phase).", "kg/m**3", "ρ_g", False),
            _positive("gas_kinematic_viscosity", "Kinematic viscosity of the gas phase.", "m**2/s", "ν_g", False),
            Param(
                "void_fraction",
                "Volume fraction of gas in the flow, V_g/(V_g + V_l) (two-phase).",
                unit="1",
                symbol="ε_g",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "surface_tension_ratio",
                "Surface tension of the liquid at temperature over that at 20 °C (two-phase).",
                unit="1",
                symbol="σ_t/σ_20",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("log_decrement", "Logarithmic decrement to use.", "1", "δ"),
            Output("viscous_part", "Viscous part.", "1", "δ_1", intermediate=True),
            Output(
                "support_part", "Part from the supports (gas value, or squeeze film in a liquid).", "1", "δ_2", True
            ),
            Output("two_phase_part", "Two-phase part.", "1", "δ_TP2", intermediate=True),
            Output("computed_sum", "Sum of the two parts in a liquid before the lower value.", "1", "δ_Σ", True),
            Output("mixture_density", "Density of the two-phase mixture.", "kg/m**3", "ρ_TP", intermediate=True),
            Output("mixture_viscosity", "Kinematic viscosity of the mixture.", "m**2/s", "ν_TP", intermediate=True),
            Output("void_function", "Void fraction function f(ε_g).", "1", "f_ε", intermediate=True),
        ),
        formulas=(
            "δ_V = 0.314·(n − 1)/n·(t_b/l_m)^0.5 (gas)",
            "δ = 5.57·(d_o/m)·(ρ_l²·ν_l/f_1)^0.5·C_e + 138.2·(n − 1)/n·ρ_l·d_o²/(f_1·m)·(t_b/l_m)^0.6 ≥ 0.0377 (liquid)",
            "δ_TP = 5.57·(d_o/m)·(ρ_TP²·ν_TP/f_1)^0.5·C_e + 0.314·(ρ_l·d_o²/m)·f(ε_g)·C_e·σ_t/σ_20 + δ_V (two-phase)",
            "ρ_TP = ρ_l·(1 − ε_g) + ρ_g·ε_g; ν_TP = 1/[(1 − ε_g)/ν_l + ε_g/ν_g]",
        ),
        assumptions=(
            "First mode of a tube supported in baffles; the formulas are the standard's estimates.",
            "In a liquid the value 0.0377 is used when the computed sum is smaller, as the standard recommends.",
        ),
        limitations=(
            "The confinement function is read from the standard's table C-4.",
            "Units are fixed by the empirical constants: metres, kilograms per metre, hertz, m²/s.",
        ),
        sources=(GB151_C3,),
        related=("mechanical/V-8401", "mechanical/V-8404", "mechanical/V-8405", "mechanical/V-8406"),
        formula=_formula,
    )
)
