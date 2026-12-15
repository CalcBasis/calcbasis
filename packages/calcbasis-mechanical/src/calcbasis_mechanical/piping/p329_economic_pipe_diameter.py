"""mechanical/P-329 — economic pipe diameter (least total yearly cost of pumping and pipe)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p303_friction_factor import COLEBROOK, RE_LAMINAR, colebrook
from .p304_darcy_weisbach import DARCY_WEISBACH, DENSITY, FLOW, ROUGHNESS, VISCOSITY

CALC_ID = "mechanical/P-329"
D_MIN, D_MAX = 0.003, 6.0  # m, search limits
GOLDEN = (math.sqrt(5.0) - 1.0) / 2.0

ECONOMIC = Source(
    title="Economic pipe diameter: least sum of the yearly pumping energy cost and the yearly charge on the "
    "installed pipe",
    license_status="own_derivation",
    note="The principle behind the Genereaux equation and the economic diameter charts of the handbooks and of "
    "AWWA M11. Those give closed forms with built-in cost data of their time and were not read; here the pipe "
    "cost is the user's own power law C = C_ref·(d/d_ref)^n, the friction loss is Darcy-Weisbach with the "
    "Colebrook friction factor, and the total is minimised numerically. For a constant friction factor the "
    "minimum has the closed form d = (5·A/(n·B))^(1/(5+n)) with pumping cost A·d⁻⁵ and pipe cost B·dⁿ, which "
    "the unit tests use as a check.",
)


def _formula(v, ctx):
    q = v["volumetric_flow"] / 3600.0
    rho, mu, eps = v["density"], v["dynamic_viscosity"] * 1e-3, v["roughness"] * 1e-3
    energy = v["operating_hours"] * v["energy_price"] / 1000.0 / v["pump_efficiency"]  # currency per W and year
    d_ref, c_ref, n, rate = (
        v["reference_diameter"] * 1e-3,
        v["reference_pipe_cost"],
        v["cost_exponent"],
        v["annual_charge_rate"],
    )

    def hydraulics(d: float) -> tuple[float, float, float]:
        velocity = q / (math.pi / 4.0 * d * d)
        re = rho * velocity * d / mu
        f = 64.0 / re if re < RE_LAMINAR else colebrook(re, min(eps / d, 0.05))
        return f, velocity, f * rho * velocity**2 / (2.0 * d)

    def costs(d: float) -> tuple[float, float]:
        _, _, gradient = hydraulics(d)
        return gradient * q * energy, rate * c_ref * (d / d_ref) ** n

    def total(log_d: float) -> float:
        return sum(costs(math.exp(log_d)))

    lo, hi = math.log(D_MIN), math.log(D_MAX)
    a, b = hi - GOLDEN * (hi - lo), lo + GOLDEN * (hi - lo)
    fa, fb = total(a), total(b)
    for _ in range(70):
        if fa < fb:
            hi, b, fb = b, a, fa
            a = hi - GOLDEN * (hi - lo)
            fa = total(a)
        else:
            lo, a, fa = a, b, fb
            b = lo + GOLDEN * (hi - lo)
            fb = total(b)
    d = math.exp(0.5 * (lo + hi))
    if d < 1.02 * D_MIN or d > 0.98 * D_MAX:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the least-cost diameter lies outside {D_MIN * 1e3:g} mm "
            f"to {D_MAX:g} m. No result is returned.",
            hint="Check the units of the flow, the energy price and the pipe cost.",
        )
    f, velocity, gradient = hydraulics(d)
    pumping, pipe = costs(d)
    re = rho * velocity * d / mu
    if re < 4000.0:
        ctx.warn(
            "not_turbulent",
            f"Re = {re:.0f} at the economic diameter: the flow is laminar or transitional, and the friction "
            "factor, and with it the optimum, is uncertain.",
        )
    if velocity > 3.0 and rho > 500.0:
        ctx.warn(
            "velocity_high",
            f"The economic velocity ({velocity:.1f} m/s) is above the 3 m/s usually accepted for liquids; "
            "erosion, noise or surge may set the size instead (mechanical/P-328).",
        )
    return {
        "economic_diameter": d * 1e3,
        "velocity": velocity,
        "pressure_gradient": gradient,
        "total_annual_cost": pumping + pipe,
        "annual_pumping_cost": pumping,
        "annual_pipe_cost": pipe,
        "friction_factor": f,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Economic pipe diameter",
        version="1.0.0",
        summary=(
            "Inside diameter of a pumped line with the lowest total yearly cost per metre: the energy to "
            "overcome friction (Darcy-Weisbach with the Colebrook friction factor, operating hours, energy "
            "price and pump efficiency) plus the yearly charge on the installed pipe, whose cost follows a "
            "power law of the diameter given by the user."
        ),
        keywords=(
            "economic pipe diameter",
            "optimum pipe size",
            "least cost pipe diameter",
            "economic velocity",
            "pumping cost pipe sizing",
            "经济管径",
            "最佳管径",
            "经济流速",
        ),
        inputs=(
            FLOW,
            DENSITY,
            VISCOSITY,
            ROUGHNESS,
            Param(
                "operating_hours",
                "Hours per year the line runs at this flow.",
                unit="h",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=8784.0,
            ),
            Param(
                "energy_price",
                "Price of the energy that drives the pump or compressor, per kilowatt-hour, in any currency; "
                "all prices must use the same one. No default.",
                unit="1/(kW*h)",
                symbol="c_E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pump_efficiency",
                "Overall efficiency of pump and driver, from energy bought to hydraulic power. No default.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "reference_diameter",
                "Inside diameter for which the pipe cost is known.",
                unit="mm",
                symbol="d_ref",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reference_pipe_cost",
                "Installed cost per metre of the line at the reference diameter, with fittings, supports and "
                "insulation as far as they scale with the size.",
                unit="1/m",
                symbol="C_ref",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cost_exponent",
                "Exponent n of the cost law C = C_ref·(d/d_ref)^n, from two quotations: n = ln(C_2/C_1)/"
                "ln(d_2/d_1). Usually between 1 and 1.5. No default.",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.5,
                soft_max=2.5,
                range_reason="installed pipe cost rarely rises slower than d^0.5 or faster than d^2.5.",
            ),
            Param(
                "annual_charge_rate",
                "Share of the pipe investment charged to each year: capital recovery plus maintenance. 0.15 means "
                "15 % per year. No default.",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=1.0,
                range_reason="a charge above 100 % per year writes the pipe off in under a year.",
            ),
        ),
        outputs=(
            Output(
                "economic_diameter", "Inside diameter with the lowest total yearly cost, before rounding.", "mm", "d_ec"
            ),
            Output("velocity", "Velocity at the economic diameter.", "m/s", "v"),
            Output("pressure_gradient", "Friction pressure drop per metre at the economic diameter.", "Pa/m"),
            Output("total_annual_cost", "Pumping plus pipe charge per metre and year.", "1/m", "K"),
            Output("annual_pumping_cost", "Cost of the friction energy per metre and year.", "1/m", "K_E"),
            Output("annual_pipe_cost", "Yearly charge on the pipe per metre.", "1/m", "K_P"),
            Output("friction_factor", "Darcy friction factor at the economic diameter.", "1", "f", intermediate=True),
        ),
        formulas=(
            "Δp/L = f·ρ·v²/(2·d), v = 4·Q/(π·d²)",
            "K_E = (Δp/L)·Q·τ·c_E/(1000·η)",
            "K_P = b·C_ref·(d/d_ref)^n",
            "K(d) = K_E + K_P → minimum at d = d_ec",
        ),
        assumptions=(
            "Incompressible flow at constant rate for all operating hours; friction in straight pipe only.",
            "Installed cost follows one power law of the diameter over the range of interest; constant prices.",
        ),
        limitations=(
            "The minimum is flat: the next standard size either side costs almost the same, so velocity limits, "
            "NPSH, surge and available pressure often decide (mechanical/P-328).",
            "No cost of the pump itself, no static head (it does not depend on the diameter) and no fittings "
            "unless included in the cost law and an equivalent length.",
            "For gases with a large pressure drop the density changes along the line and the result is only a "
            "first estimate.",
        ),
        sources=(ECONOMIC, DARCY_WEISBACH, COLEBROOK),
        related=("mechanical/P-304", "mechanical/P-328", "mechanical/P-338", "mechanical/P-303"),
        formula=_formula,
    )
)
