"""mechanical/P-413 — gas flow through an orifice plate with the expansibility factor (ISO 5167-2 form)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER
from .p317_orifice_flow_meter import (
    DIFFERENTIAL,
    ORIFICE_DIAMETER,
    READER_HARRIS,
    TAPPINGS,
    check_geometry,
    loss_ratio,
    solve_mass_flow,
    warn_limits,
)
from .p401_gas_density_flow import (
    COMPRESSIBILITY,
    HEAT_CAPACITY_RATIO,
    MOLAR_MASS,
    TEMPERATURE,
    gas_constant_term,
)

CALC_ID = "mechanical/P-413"

EXPANSIBILITY = Source(
    title="Expansibility factor for orifice plates (form of ISO 5167-2:2003)",
    license_status="method_cited",
    note="ε = 1 − (0.351 + 0.256·β⁴ + 0.93·β⁸)·(1 − (p₂/p₁)^(1/k)), stated for p₂/p₁ of 0.75 and above. Written "
    "from the equation as given in the open-source fluids library (MIT licence) and compared with it number "
    "for number; the standard itself was not read.",
    url="https://fluids.readthedocs.io/fluids.flow_meter.html",
)


def expansibility(beta: float, pressure_ratio: float, k: float) -> float:
    return 1.0 - (0.351 + 0.256 * beta**4 + 0.93 * beta**8) * (1.0 - pressure_ratio ** (1.0 / k))


def _formula(v, ctx):
    pipe_d = v["inside_diameter"] * 1e-3
    bore = v["orifice_diameter"] * 1e-3
    p1 = v["upstream_pressure"] * 1e3
    dp = v["differential_pressure"] * 1e3
    k = v["heat_capacity_ratio"]
    mu = v["dynamic_viscosity"] * 1e-3
    beta = check_geometry(CALC_ID, pipe_d, bore)
    if dp >= p1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the differential ({dp / 1e3:g} kPa) must be smaller than the absolute upstream pressure "
            f"({p1 / 1e3:g} kPa).",
            hint="Give the upstream pressure as absolute pressure.",
        )
    ratio = (p1 - dp) / p1
    rho = p1 / gas_constant_term(v["compressibility_factor"], v["temperature"], v["molar_mass"])
    eps = expansibility(beta, ratio, k)
    mass, c, reynolds = solve_mass_flow(pipe_d, bore, dp, rho, mu, v["tappings"], eps)
    warn_limits(ctx, pipe_d, bore, reynolds, v["tappings"], dp)
    if ratio < 0.75:
        ctx.warn(
            "pressure_ratio_below_expansibility_range",
            f"p₂/p₁ = {ratio:.3f} is below 0.75, the lowest ratio the expansibility equation is stated for. For a "
            "restriction orifice at a large pressure drop, compare with the critical-flow result of "
            "mechanical/P-408: a thin plate does not choke sharply, but the flow stops following this equation.",
        )
    return {
        "mass_flow": mass,
        "expansibility_factor": eps,
        "discharge_coefficient": c,
        "upstream_density": rho,
        "permanent_pressure_loss": dp * loss_ratio(beta, c) / 1e3,
        "pressure_ratio": ratio,
        "beta_ratio": beta,
        "reynolds_number": reynolds,
        "upstream_volumetric_flow": mass / rho * 3600.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Orifice plate gas flow",
        version="1.0.0",
        summary=(
            "Gas or vapour flow through a square-edged orifice plate from the upstream pressure and the "
            "differential: q_m = C/√(1 − β⁴)·ε·(π/4)·d_o²·√(2·Δp·ρ₁). The discharge coefficient is the "
            "Reader-Harris/Gallagher equation and the expansibility factor is "
            "ε = 1 − (0.351 + 0.256·β⁴ + 0.93·β⁸)·(1 − (p₂/p₁)^(1/k)). Covers metering plates and restriction "
            "orifices at moderate pressure drop."
        ),
        keywords=(
            "gas orifice flow",
            "orifice expansibility factor",
            "gas flow orifice plate",
            "restriction orifice gas",
            "ISO 5167 gas",
            "气体孔板",
            "可膨胀性系数",
            "气体限流孔板",
        ),
        inputs=(
            DIAMETER,
            ORIFICE_DIAMETER,
            Param(
                "upstream_pressure",
                "Absolute static pressure at the upstream tapping (gauge pressure plus atmospheric pressure).",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            DIFFERENTIAL,
            TEMPERATURE,
            MOLAR_MASS,
            COMPRESSIBILITY,
            HEAT_CAPACITY_RATIO,
            Param(
                "dynamic_viscosity",
                "Dynamic viscosity of the gas at upstream conditions (air at 20 °C about 0.0182 mPa·s, methane "
                "0.011, steam at 200 °C about 0.016). No default.",
                unit="mPa*s",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            TAPPINGS,
        ),
        outputs=(
            Output("mass_flow", "Mass flow.", "kg/s", "ṁ"),
            Output("expansibility_factor", "Expansibility factor.", "1", "ε"),
            Output("discharge_coefficient", "Discharge coefficient at the solved Reynolds number.", "1", "C"),
            Output("upstream_density", "Gas density at the upstream tapping.", "kg/m**3", "ρ_1"),
            Output("permanent_pressure_loss", "Unrecovered pressure loss across the plate.", "kPa", "Δϖ"),
            Output("pressure_ratio", "Downstream over upstream absolute pressure at the tappings.", "1", "p_2/p_1"),
            Output("beta_ratio", "Bore over pipe inside diameter.", "1", "β", intermediate=True),
            Output("reynolds_number", "Reynolds number on the pipe bore.", "1", "Re_D", intermediate=True),
            Output(
                "upstream_volumetric_flow",
                "Volumetric flow at upstream conditions (mechanical/P-401 converts to standard conditions).",
                "m**3/h",
                "Q_1",
                intermediate=True,
            ),
        ),
        formulas=(
            "ρ₁ = p₁·M/(Z·R·T)",
            "ε = 1 − (0.351 + 0.256·β⁴ + 0.93·β⁸)·(1 − (p₂/p₁)^(1/k))",
            "q_m = C/√(1 − β⁴)·ε·(π/4)·d_o²·√(2·Δp·ρ₁)",
            "Δϖ = Δp·(√(1 − β⁴·(1 − C²)) − C·β²)/(√(1 − β⁴·(1 − C²)) + C·β²)",
        ),
        assumptions=(
            "Square-edged concentric plate, single-phase gas, fully developed flow in a full pipe.",
            "Density from the gas law at upstream pressure and temperature with the given Z.",
            "k is the isentropic exponent at upstream conditions.",
        ),
        limitations=(
            "The expansibility equation is stated for p₂/p₁ of 0.75 and above; below that the calculation warns. "
            "Critical (choked) flow through nozzles and thick orifices is mechanical/P-408.",
            "The permanent-loss expression is the one for incompressible flow and is approximate for gases.",
            "No measurement uncertainty is calculated; wet gas and two-phase flow are not covered.",
        ),
        sources=(READER_HARRIS, EXPANSIBILITY),
        related=("mechanical/P-317", "mechanical/P-408", "mechanical/P-401", "mechanical/P-404"),
        formula=_formula,
    )
)
