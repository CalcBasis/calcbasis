"""mechanical/X-4002 — loading and flooding of a packed column (Billet and Schultes)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._billet import HANDBOOK, G, flows, packing, velocity
from ._common import bisect, positive, value_error

CALC_ID = "mechanical/X-4002"


def _formula(v, ctx):
    gas_rho, rho = v["gas_density"], v["liquid_density"]
    if gas_rho >= rho:
        raise value_error(CALC_ID, "the gas is denser than the liquid.", "Check the densities.")
    ratio = v["liquid_flow"] / v["gas_flow"]
    parameter = ratio * math.sqrt(gas_rho / rho)
    thick = v["liquid_viscosity"] / v["gas_viscosity"]
    constant, power = v["loading_constant"], -0.326
    if parameter > 0.4:
        constant, power = 0.695 * thick**0.1588 * constant, -0.723
    # (g/ψ)^0.5 = C·[F_LV·(μ_L/μ_V)^0.4]^n
    front = constant * (parameter * thick**0.4) ** power * math.sqrt(rho / gas_rho)
    a, void = v["packing_area"], v["void_share"]
    film = 12.0 * v["liquid_viscosity"] / 1000.0 / (G * rho) * ratio * gas_rho / rho  # ξ over the gas velocity

    def excess(u):
        xi = film * u
        return u - front * (void / a ** (1.0 / 6.0) - math.sqrt(a) * xi ** (1.0 / 3.0)) * xi ** (1.0 / 6.0)

    limit = void**3 / a**2 / film  # velocity at which the films would fill the free volume
    loading = bisect(excess, 0.0, limit, 200)
    flooding = loading / 0.7
    flow = v["gas_flow"] / 3600.0 / gas_rho
    out = {
        "flow_parameter": parameter,
        "loading_velocity": loading,
        "loading_liquid": loading * ratio * gas_rho / rho,
        "flooding_velocity": flooding,
        "design_diameter": 1000.0 * math.sqrt(4.0 * flow / (math.pi * v["flooding_share"] * flooding)),
    }
    if v["column_diameter"] is not None:
        out["gas_velocity"] = velocity(v["gas_flow"], gas_rho, v["column_diameter"])
        out["actual_share"] = out["gas_velocity"] / flooding
        if out["actual_share"] >= 1.0:
            ctx.warn("flooding", "The given column floods with these flows.")
        elif out["actual_share"] > 0.7:
            ctx.warn("loading", "The given column runs above its loading point.")
    if 0.3 < parameter < 0.55:
        ctx.warn("change_of_regime", "The flow parameter is close to 0.4, where the constants of the method change.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Loading and flooding velocity of a packed column (Billet and Schultes)",
        version="1.0.0",
        summary=(
            "Gas velocity at which the gas begins to hold back the liquid in a packing, the velocity at flooding, "
            "and the diameter for a chosen distance from flooding."
        ),
        keywords=(
            "loading point packed column",
            "flooding velocity packing",
            "Billet Schultes loading",
            "packed column diameter",
            "loading velocity",
            "载点气速",
            "泛点气速",
            "填料塔塔径",
            "填料塔液泛",
            "比利特 舒尔特斯",
        ),
        inputs=(
            *flows(),
            *packing(holdup_constant=False),
            positive("loading_constant", "Constant of the packing for the loading point.", "1", "C_S", hard_max=20.0),
            Param(
                "flooding_share",
                "Gas velocity of the design over the one at flooding.",
                symbol="f",
                default=0.7,
                default_reason="at the loading point",
                hard_min=0.05,
                hard_max=0.95,
            ),
            positive("column_diameter", "Inside diameter of a given column, to check it.", "mm", "D", required=False),
        ),
        outputs=(
            Output("flow_parameter", "Flow parameter.", "1", "F_LV"),
            Output("loading_velocity", "Gas velocity at the loading point.", "m/s", "u_S"),
            Output("loading_liquid", "Liquid velocity there.", "m/s", "u_SL"),
            Output("flooding_velocity", "Gas velocity at flooding.", "m/s", "u_F"),
            Output("design_diameter", "Diameter for the chosen share.", "mm", "D_f"),
            Output("gas_velocity", "Gas velocity in the given column.", "m/s", "u_V"),
            Output("actual_share", "The same over the one at flooding.", "1", "f_a"),
        ),
        formulas=(
            "F_LV = (m_L/m_V)·(ρ_V/ρ_L)^0.5",
            "ψ_S = (g/C²)·[F_LV·(μ_L/μ_V)^0.4]^(−2·n)",
            "F_LV ≤ 0.4: C = C_S, n = −0.326",
            "F_LV > 0.4: C = 0.695·(μ_L/μ_V)^0.1588·C_S, n = −0.723",
            "ξ = 12·μ_L·u_SL/(g·ρ_L), u_SL = u_S·(m_L/m_V)·ρ_V/ρ_L",
            "u_S = (g/ψ_S)^0.5·(ε/a^(1/6) − a^0.5·ξ^(1/3))·ξ^(1/6)·(ρ_L/ρ_V)^0.5",
            "u_F = u_S/0.7",
            "D_f = [4·m_V/(π·f·u_F·ρ_V)]^0.5",
        ),
        assumptions=(
            "The flooding point follows from the loading point with the fixed ratio 0.7.",
            "Gas and liquid flow keep their ratio when the load changes.",
            "The equations are not free of dimensions; they need SI units, which the calculation uses inside.",
        ),
        limitations=(
            "The constant C_S belongs to the shape, size and material of the packing. It is not included here.",
            (
                "The authors of the method also published a constant for the flooding point itself; the ratio 0.7 is "
                "simpler and less exact."
            ),
            "Foaming liquids flood earlier.",
            "At F_LV = 0.4 the two sets of constants do not join smoothly.",
        ),
        sources=(HANDBOOK,),
        related=(
            "mechanical/S-4101",
            "mechanical/S-4102",
            "mechanical/S-4103",
            "mechanical/X-4001",
            "mechanical/X-4003",
            "mechanical/X-4011",
        ),
        formula=_formula,
    )
)
