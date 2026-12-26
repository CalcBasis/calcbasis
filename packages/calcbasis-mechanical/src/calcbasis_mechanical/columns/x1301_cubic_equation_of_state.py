"""mechanical/X-1301 — cubic equations of state."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import R_GAS, ZERO, fraction, positive, scope_error, temperature, value_error
from ._cubic import MODELS, PR, SRK, factors, log_fugacity, mix, residual_enthalpy

CALC_ID = "mechanical/X-1301"


WILSON = Source(
    title="A modified Redlich-Kwong equation of state, application to general physical data calculations",
    publisher="G. M. Wilson, 65th National AIChE Meeting, Cleveland",
    year=1969,
    license_status="method_cited",
    note="Estimate of the equilibrium constants; checked against the documentation of the open-source library chemicals.",
)


def _formula(v, ctx):
    rows, t, pressure = v["components"], v["temperature"] + ZERO, v["pressure"]
    whole, n = sum(row["fraction"] for row in rows), len(rows)
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    parts = [
        (row["fraction"] / whole, row["critical_temperature"], row["critical_pressure"], row["acentric_factor"])
        for row in rows
    ]
    if t < 0.2 * min(part[1] for part in parts):
        raise scope_error(
            CALC_ID, "the temperature is below a fifth of a critical temperature.", "The substance is solid there."
        )
    k = [[0.0] * n for _ in rows]
    for row in v["interactions"] or ():
        i, j = round(row["first"]) - 1, round(row["second"]) - 1
        if i == j or max(i, j) >= n:
            raise value_error(
                CALC_ID,
                f"the pair {i + 1}-{j + 1} does not fit the table of components.",
                "first and second are the row numbers of two different components.",
            )
        k[i][j] = k[j][i] = row["parameter"]
    mixture = mix(MODELS[v["model"]], parts, k, t)
    if mixture.a <= 0.0:
        raise scope_error(CALC_ID, "the interaction parameters leave no attraction.", "Check their values.")
    roots = factors(mixture, pressure)
    if not roots:
        raise scope_error(CALC_ID, "the equation has no volume at this state.", "Check temperature and pressure.")
    ends = (roots[0], roots[-1]) if len(roots) > 2 else (roots[-1],)
    logs = [log_fugacity(mixture, pressure, z) for z in ends]
    energy = [sum(part[0] * log for part, log in zip(parts, log, strict=True)) for log in logs]
    best = energy.index(min(energy))
    z = ends[best]
    volume = z * R_GAS * t / pressure * 1000.0
    mass = sum(part[0] * row["molar_mass"] for part, row in zip(parts, rows, strict=True))
    out = {
        "phases": float(len(ends)),
        "compressibility": z,
        "density": mass / volume * 1000.0,
        "molar_volume": volume,
        "residual_enthalpy": residual_enthalpy(mixture, pressure, z) / 1000.0,
    }
    if len(ends) == 2:
        out["liquid_compressibility"], out["vapor_compressibility"] = ends
        out["liquid_enthalpy"], out["vapor_enthalpy"] = (residual_enthalpy(mixture, pressure, x) / 1000.0 for x in ends)
    for i, (log, (_, tc, pc, omega)) in enumerate(zip(logs[best], parts, strict=True), 1):
        out[f"fugacity_{i}"] = math.exp(log)
        out[f"k_wilson_{i}"] = pc / pressure * math.exp(5.37 * (1.0 + omega) * (1.0 - tc / t))
    if any(part[1] < 50.0 for part in parts):
        ctx.warn("quantum_gas", "Hydrogen and helium do not follow the usual constants of these equations.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Peng-Robinson and Soave-Redlich-Kwong: density, fugacity coefficients and residual enthalpy of a gas "
            "or liquid"
        ),
        version="1.0.0",
        summary=(
            "Compressibility factor, density, fugacity coefficients and residual enthalpy of a pure substance or "
            "a mixture of up to six components by the cubic equations of state of Peng and Robinson or of Soave, "
            "with the more stable phase and first equilibrium constants."
        ),
        keywords=(
            "Peng-Robinson equation of state",
            "Soave-Redlich-Kwong equation",
            "cubic equation of state",
            "compressibility factor of a gas mixture",
            "fugacity coefficient",
            "residual enthalpy",
            "enthalpy departure",
            "binary interaction parameter",
            "Wilson K value",
            "PR 状态方程",
            "SRK 状态方程",
            "压缩因子",
            "逸度系数",
            "剩余焓",
            "真实气体密度",
            "立方型状态方程",
            "平衡常数估算",
        ),
        inputs=(
            Param("model", "Equation of state.", kind="choice", choices=tuple(MODELS)),
            temperature("temperature", "Temperature.", "t"),
            positive("pressure", "Absolute pressure.", "kPa", "P", hard_max=200000.0),
            Param(
                "components",
                "The components of the mixture; one row for a pure substance.",
                kind="table",
                min_rows=1,
                max_rows=6,
                fields=(
                    fraction("fraction", "Mole fraction.", "z_i"),
                    Param(
                        "critical_temperature",
                        "Critical temperature.",
                        unit="K",
                        symbol="T_c",
                        hard_min=1.0,
                        hard_max=5000.0,
                    ),
                    positive("critical_pressure", "Critical pressure.", "kPa", "P_c"),
                    Param("acentric_factor", "Acentric factor.", symbol="ω_i", hard_min=-0.5, hard_max=2.0),
                    positive("molar_mass", "Molar mass.", "g/mol", "M_i"),
                ),
            ),
            Param(
                "interactions",
                "Binary interaction parameters; a pair that is missing has zero.",
                kind="table",
                min_rows=1,
                max_rows=15,
                required=False,
                fields=(
                    positive("first", "Number i of the first component.", "1", "i", whole=True, hard_max=6.0),
                    positive("second", "Number j of the second component.", "1", "j", whole=True, hard_max=6.0),
                    Param("parameter", "Interaction parameter.", symbol="k_ij", hard_min=-1.0, hard_max=1.0),
                ),
            ),
        ),
        outputs=(
            Output("phases", "Number of roots of the equation that belong to a phase: 1 or 2.", "1", "n_p"),
            Output("compressibility", "Compressibility factor of the more stable phase.", "1", "Z"),
            Output("density", "Density of the more stable phase.", "kg/m**3", "ρ"),
            Output("molar_volume", "Molar volume of the more stable phase.", "cm**3/mol", "v"),
            Output(
                "residual_enthalpy", "Enthalpy less that of the ideal gas at the same temperature.", "kJ/mol", "H_r"
            ),
            Output("vapor_compressibility", "Compressibility factor of the vapour root.", "1", "Z_V"),
            Output("liquid_compressibility", "Compressibility factor of the liquid root.", "1", "Z_L"),
            Output("vapor_enthalpy", "Residual enthalpy of the vapour root.", "kJ/mol", "H_V"),
            Output("liquid_enthalpy", "Residual enthalpy of the liquid root.", "kJ/mol", "H_L"),
            *(
                Output(
                    f"fugacity_{i}", f"Fugacity coefficient of component {i} in the more stable phase.", "1", f"φ_{i}"
                )
                for i in range(1, 7)
            ),
            *(
                Output(f"k_wilson_{i}", f"First estimate of y/x of component {i} (Wilson).", "1", f"K_{i}")
                for i in range(1, 7)
            ),
        ),
        formulas=(
            "P = R·T/(v − b) − a/[(v + ε·b)·(v + σ·b)]",
            (
                "Peng-Robinson: ε = 1 − 2^(1/2), σ = 1 + 2^(1/2), Ω_a = 0.45724, Ω_b = 0.07780, m = 0.37464 + "
                "1.54226·ω − 0.26992·ω^2"
            ),
            "Soave: ε = 0, σ = 1, Ω_a = 0.42748, Ω_b = 0.08664, m = 0.480 + 1.574·ω − 0.176·ω^2",
            "a_i = Ω_a·R^2·T_c^2/P_c·[1 + m·(1 − (T/T_c)^(1/2))]^2, b_i = Ω_b·R·T_c/P_c",
            "a = Σ Σ z_i·z_j·(a_i·a_j)^(1/2)·(1 − k_ij), b = Σ z_i·b_i",
            "B = b·P/(R·T), I = ln[(Z + σ·B)/(Z + ε·B)]/(σ − ε)",
            "ln φ_i = b_i/b·(Z − 1) − ln(Z − B) − a/(b·R·T)·[2·Σ z_j·a_ij/a − b_i/b]·I",
            "H_r = R·T·(Z − 1) + (T·da/dT − a)/b·I",
            "K_i = P_c/P·exp[5.37·(1 + ω)·(1 − T_c/T)]",
        ),
        assumptions=(
            "Classical mixing rules with one interaction parameter for each pair.",
            "The more stable of two roots is the one with the lower Gibbs energy at the given composition.",
        ),
        limitations=(
            (
                "Densities of liquids are 5 to 15 % off, more for Soave than for Peng-Robinson; for liquids take "
                "mechanical/X-1008."
            ),
            "Hydrogen, helium and strongly polar mixtures need other constants or another model.",
            (
                "Two roots do not show that the mixture splits into two phases, and one root does not exclude it; "
                "that takes a flash."
            ),
            "The estimate of Wilson is a starting value for hydrocarbons below about 35 bar, no result.",
        ),
        sources=(
            PR,
            SRK,
            WILSON,
        ),
        related=(
            "mechanical/X-1003",
            "mechanical/X-1008",
            "mechanical/X-1403",
            "mechanical/Q-7006",
        ),
        formula=_formula,
    )
)
