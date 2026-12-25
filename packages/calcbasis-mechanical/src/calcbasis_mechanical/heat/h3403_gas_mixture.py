"""mechanical/H-3403 — transport properties of a gas mixture."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import _ahtt, own, positive, scope_error, temperature

CALC_ID = "mechanical/H-3403"


AHTT_MIXTURE = _ahtt(
    "Section 11.10, equations 11.119a to 11.119c, example 11.17",
    "Read for the equations of Wilke and of Mason and Saxena; the example for air is used as a verification case.",
)
IDEAL = own(
    "Mean molar mass, specific heat and density of an ideal mixture",
    "Derived from the balances of mass and energy and the gas law.",
)
GAS_CONSTANT = 8.31446261815324


def _formula(v, ctx):
    rows = v["gases"]
    total = sum(r["share"] for r in rows)
    if abs(total - 1.0) > 0.002:
        raise scope_error(CALC_ID, f"the shares add up to {total:.4g}, not 1.", "Give the share of every gas.")
    rows = [{**r, "share": r["share"] / total} for r in rows if r["share"] > 0.0]
    mu = k = 0.0
    for a in rows:
        part = 0.0
        for b in rows:
            root = 1.0 + math.sqrt(a["viscosity"] / b["viscosity"]) * (b["molar_mass"] / a["molar_mass"]) ** 0.25
            part += b["share"] * root * root / math.sqrt(8.0 * (1.0 + a["molar_mass"] / b["molar_mass"]))
        mu += a["share"] * a["viscosity"] / part
        k += a["share"] * a["conductivity"] / part
    mass = sum(r["share"] * r["molar_mass"] for r in rows)
    out = {
        "viscosity": mu,
        "conductivity": k,
        "molar_mass": mass,
        "mean_viscosity": sum(r["share"] * r["viscosity"] for r in rows),
    }
    if all(r["specific_heat"] > 0.0 for r in rows):
        out["specific_heat"] = heat = sum(r["share"] * r["molar_mass"] * r["specific_heat"] for r in rows) / mass
        out["prandtl"] = mu * 1e-6 * heat / k
    if (v["temperature"] is None) != (v["pressure"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the density needs temperature and pressure.", hint="Give both or none."
        )
    if v["temperature"] is not None:
        kelvin = v["temperature"] + 273.15
        if kelvin <= 0.0:
            raise scope_error(CALC_ID, "the gas is at absolute zero.", "Check the temperature.")
        out["density"] = density = v["pressure"] * mass / (GAS_CONSTANT * kelvin)
        out["kinematic_viscosity"] = mu / density
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas mixture: viscosity, thermal conductivity and Prandtl number",
        version="1.0.0",
        summary=(
            "Viscosity and thermal conductivity of a mixture of up to eight gases at low pressure from those of "
            "the pure gases, with its molar mass, specific heat, Prandtl number, density and kinematic viscosity."
        ),
        keywords=(
            "gas mixture viscosity",
            "gas mixture thermal conductivity",
            "Wilke equation",
            "Mason Saxena equation",
            "flue gas viscosity",
            "Prandtl number of gas mixture",
            "混合气体粘度",
            "混合气体导热系数",
            "烟气物性",
            "威尔克公式",
            "混合气体普朗特数",
        ),
        inputs=(
            Param(
                "gases",
                "The gases of the mixture, each with its properties at the temperature of the mixture. The shares have to add up to 1.",
                kind="table",
                fields=(
                    Param("share", "Share by moles or volume.", unit="1", symbol="x_i", hard_min=0.0, hard_max=1.0),
                    positive("molar_mass", "Molar mass.", "g/mol", "M_i"),
                    positive("viscosity", "Dynamic viscosity of the pure gas.", "uPa*s", "μ_i"),
                    positive("conductivity", "Thermal conductivity of the pure gas.", "W/(m*K)", "k_i"),
                    Param(
                        "specific_heat",
                        "Specific heat at constant pressure; 0 if not known.",
                        unit="J/(kg*K)",
                        symbol="c_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="not given: no Prandtl number",
                    ),
                ),
                min_rows=1,
                max_rows=8,
            ),
            temperature("temperature", "Temperature of the mixture, for the density.", "t", required=False),
            positive("pressure", "Absolute pressure of the mixture, for the density.", "kPa", "p", required=False),
        ),
        outputs=(
            Output("viscosity", "Dynamic viscosity of the mixture.", "uPa*s", "μ_m"),
            Output("conductivity", "Thermal conductivity of the mixture.", "W/(m*K)", "k_m"),
            Output("molar_mass", "Molar mass of the mixture.", "g/mol", "M_m"),
            Output("specific_heat", "Specific heat of the mixture.", "J/(kg*K)", "c_m"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output(
                "mean_viscosity", "Mean of the viscosities weighted with the shares, for comparison.", "uPa*s", "μ_x"
            ),
            Output("density", "Density as an ideal gas.", "kg/m**3", "ρ"),
            Output("kinematic_viscosity", "Kinematic viscosity.", "mm**2/s", "ν"),
        ),
        formulas=(
            "f_ij = [1 + (μ_i/μ_j)^(1/2)·(M_j/M_i)^(1/4)]²/{2·2^(1/2)·[1 + M_i/M_j]^(1/2)}",
            "μ_m = Σ_i x_i·μ_i/(Σ_j x_j·f_ij)",
            "k_m = Σ_i x_i·k_i/(Σ_j x_j·f_ij)",
            "M_m = Σ x_i·M_i, c_m = Σ x_i·M_i·c_i/M_m, μ_x = Σ x_i·μ_i",
            "Pr = μ_m·c_m/k_m",
            "ρ = p·M_m/(R·T), ν = μ_m/ρ",
        ),
        assumptions=(
            "The gases are at low to moderate pressure and do not react with each other.",
            "The properties of the pure gases are those at the temperature of the mixture.",
        ),
        limitations=(
            (
                "For gases without a dipole the source gives an accuracy of about 2 % for the viscosity and 4 % for "
                "the conductivity. With much water vapour or ammonia the error is larger."
            ),
            "At high pressure, near the critical point, the properties depend on the pressure as well.",
        ),
        sources=(
            AHTT_MIXTURE,
            IDEAL,
        ),
        related=(
            "mechanical/Q-7007",
            "mechanical/P-403",
            "mechanical/H-3001",
        ),
        formula=_formula,
    )
)
