"""mechanical/P-408 — isentropic gas flow through a nozzle or orifice, subcritical and choked."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p401_gas_density_flow import COMPRESSIBILITY, HEAT_CAPACITY_RATIO, MOLAR_MASS, TEMPERATURE, gas_constant_term
from .p404_speed_of_sound import ISENTROPIC, critical_pressure_ratio

CALC_ID = "mechanical/P-408"

NOZZLE = Source(
    title="Isentropic mass flow of a perfect gas through a nozzle (Saint-Venant and Wantzel equation) with a "
    "discharge coefficient",
    license_status="public_domain",
    note="Subcritical: ṁ = C_d·A·p_1·√((2·M/(Z·R·T_1))·(k/(k−1))·(r^(2/k) − r^((k+1)/k))) with r = p_2/p_1. "
    "Choked (r at or below the critical ratio): ṁ = C_d·A·p_1·√(k·M/(Z·R·T_1))·(2/(k+1))^((k+1)/(2·(k−1))). "
    "Standard compressible flow results.",
)


def _formula(v, ctx):
    k, cd = v["heat_capacity_ratio"], v["discharge_coefficient"]
    p1, p2 = v["upstream_pressure"] * 1e3, v["downstream_pressure"] * 1e3
    if p2 >= p1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the downstream pressure ({p2 / 1e3:g} kPa) must be below the upstream pressure "
            f"({p1 / 1e3:g} kPa).",
            hint="Both are absolute pressures.",
        )
    a = gas_constant_term(v["compressibility_factor"], v["temperature"], v["molar_mass"])  # Z·R·T/M
    area = math.pi / 4.0 * (v["throat_diameter"] * 1e-3) ** 2
    r, rc = p2 / p1, critical_pressure_ratio(k)
    choked = r <= rc
    r_throat = rc if choked else r
    flux = p1 * math.sqrt(2.0 / a * k / (k - 1.0) * (r_throat ** (2.0 / k) - r_throat ** ((k + 1.0) / k)))
    throat_temp_ratio = r_throat ** ((k - 1.0) / k)
    throat_velocity = math.sqrt(2.0 * k / (k - 1.0) * a * (1.0 - throat_temp_ratio))
    if choked:
        ctx.warn(
            "choked_flow",
            f"p_2/p_1 = {r:.3f} is at or below the critical ratio {rc:.3f}: the flow is choked. It depends "
            "only on the upstream pressure and does not rise if the downstream pressure falls further.",
        )
    return {
        "mass_flow": cd * area * flux,
        "pressure_ratio": r,
        "critical_pressure_ratio": rc,
        "throat_pressure": p1 * r_throat / 1e3,
        "throat_velocity": throat_velocity,
        "choked": 1.0 if choked else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gas flow through a nozzle or orifice (subcritical and choked)",
        version="1.0.0",
        summary=(
            "Mass flow of a gas through a nozzle, orifice, leak or restriction from the isentropic flow "
            "equations with a discharge coefficient. The calculation finds whether the flow is subcritical or "
            "choked from the pressure ratio and uses the matching equation."
        ),
        keywords=(
            "choked flow",
            "gas flow through orifice",
            "critical flow nozzle",
            "gas leak rate through hole",
            "restriction orifice gas",
            "气体孔口流量",
            "喷嘴流量",
            "壅塞流",
            "临界流",
        ),
        inputs=(
            Param(
                "throat_diameter",
                "Diameter of the nozzle throat or orifice bore.",
                unit="mm",
                symbol="d_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient C_d: about 0.95 to 0.99 for a well-rounded nozzle, about 0.6 for a "
                "sharp-edged orifice at low pressure ratio, rising towards 0.85 when choked. No default.",
                symbol="C_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "upstream_pressure",
                "Absolute stagnation pressure upstream.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "downstream_pressure",
                "Absolute pressure downstream (back pressure).",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            TEMPERATURE,
            MOLAR_MASS,
            HEAT_CAPACITY_RATIO,
            COMPRESSIBILITY,
        ),
        outputs=(
            Output("mass_flow", "Mass flow through the restriction.", "kg/s", "ṁ"),
            Output("choked", "1 if the flow is choked, 0 if subcritical.", "1"),
            Output("pressure_ratio", "p_2/p_1.", "1", "r"),
            Output("critical_pressure_ratio", "Pressure ratio at which the flow chokes.", "1", "r_c"),
            Output("throat_pressure", "Absolute pressure at the throat.", "kPa", "p_t", intermediate=True),
            Output(
                "throat_velocity", "Ideal velocity at the throat (sonic when choked).", "m/s", "v_t", intermediate=True
            ),
        ),
        formulas=(
            "r = p_2/p_1; r_c = (2/(k + 1))^(k/(k − 1))",
            "ṁ = C_d·A·p_1·√((2·M/(Z·R·T_1))·(k/(k − 1))·(r^(2/k) − r^((k + 1)/k))) (r > r_c)",
            "ṁ = C_d·A·p_1·√(k·M/(Z·R·T_1))·(2/(k + 1))^((k + 1)/(2·(k − 1))) (r ≤ r_c)",
        ),
        assumptions=(
            "Perfect gas with constant k, isentropic up to the throat; all losses are in C_d.",
            "The upstream velocity is negligible (throat much smaller than the pipe), so the upstream "
            "pressure and temperature are stagnation values.",
        ),
        limitations=(
            "Not a flow-meter calculation: metering orifices follow ISO 5167 with its own discharge "
            "coefficient and expansibility factor.",
            "A sharp-edged orifice does not choke cleanly; its flow keeps rising slowly below the critical "
            "ratio, which the constant C_d does not show.",
            "Not for relief valve sizing (API 520 adds its own coefficients), flashing liquids or two-phase flow.",
        ),
        sources=(NOZZLE, ISENTROPIC),
        related=("mechanical/P-404", "mechanical/P-401", "mechanical/P-405"),
        formula=_formula,
    )
)
