"""mechanical/Q-7007 — molar mass, heat capacity ratio and pseudocritical point of a gas mixture."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GAS_MIXTURE, IDEAL_GAS, KELVIN, R_GAS, scope_error

CALC_ID = "mechanical/Q-7007"


def _formula(v, ctx):
    rows = v["components"]
    total = sum(r["fraction"] for r in rows)
    if total <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: all fractions are zero.", hint="Give the composition.")
    if abs(total - 1.0) > 0.02:
        ctx.warn(
            "fractions_scaled", "The fractions do not add up to one: they were scaled. Check for a missing component."
        )
    amounts = [r["fraction"] / (r["molar_mass"] if v["basis"] == "mass" else 1.0) for r in rows]
    y = [a / sum(amounts) for a in amounts]

    def mean(f):
        return sum(yi * f(r) for yi, r in zip(y, rows, strict=True))

    for r in rows:
        if r["specific_heat"] * r["molar_mass"] < 2.49 * R_GAS:
            raise scope_error(
                CALC_ID,
                f"no gas of {r['molar_mass']:.6g} g/mol has a specific heat of only {r['specific_heat']:.6g} kJ/(kg·K).",
                "Give the value at constant pressure per kg.",
            )
    molar = mean(lambda r: r["molar_mass"])
    heat = mean(lambda r: r["molar_mass"] * r["specific_heat"])  # kJ/(kmol·K)
    t_pc, p_pc = mean(lambda r: r["critical_temperature"]), mean(lambda r: r["critical_pressure"])
    out = {
        "molar_mass": molar,
        "gas_constant": R_GAS / molar,
        "specific_heat": heat / molar,
        "heat_capacity_ratio": heat / (heat - R_GAS),
        "pseudocritical_temperature": t_pc,
        "pseudocritical_pressure": p_pc,
    }
    t, p = v["temperature"], v["pressure"]
    if t is not None:
        out["reduced_temperature"] = (t + KELVIN) / t_pc
    if p is not None:
        out["reduced_pressure"] = p / p_pc
    if v["compressibility"] is not None:
        if t is None or p is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: the density needs temperature and pressure.", hint="Give both."
            )
        out["density"] = p * molar / (v["compressibility"] * R_GAS * (t + KELVIN))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Molar mass, heat capacity ratio and pseudocritical point of a gas mixture",
        version="1.0.0",
        summary="Molar mass, gas constant, specific heat, ratio of the specific heats and pseudocritical temperature and pressure of a gas mixture from its composition, with the reduced values and the density at a given state.",
        keywords=(
            "gas mixture molecular weight",
            "mixture heat capacity ratio",
            "Kay's rule",
            "pseudocritical pressure",
            "gas composition",
            "混合气体分子量",
            "混合气体比热比",
            "绝热指数",
            "视临界压力",
            "气体组成",
        ),
        inputs=(
            Param(
                "components",
                "Components of the gas. The fractions are scaled to a sum of one.",
                kind="table",
                fields=(
                    Param("fraction", "Share of the component.", hard_min=0.0),
                    Param("molar_mass", "Molar mass.", unit="g/mol", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "specific_heat",
                        "Specific heat of the ideal gas at constant pressure.",
                        unit="kJ/(kg*K)",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "critical_temperature", "Critical temperature.", unit="K", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param("critical_pressure", "Critical pressure.", unit="kPa", hard_min=0.0, hard_min_exclusive=True),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "basis",
                "Meaning of the fractions: mole (equal to volume) or mass.",
                kind="choice",
                choices=("mole", "mass"),
                required=False,
                default="mole",
                default_reason="usual gas analysis",
            ),
            Param(
                "temperature",
                "Temperature of the state.",
                unit="degC",
                symbol="t",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure",
                "Absolute pressure of the state.",
                unit="kPa",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressibility",
                "Compressibility factor at the state, for the density.",
                symbol="Z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("molar_mass", "Molar mass of the mixture.", "g/mol", "M"),
            Output("gas_constant", "Gas constant of the mixture.", "kJ/(kg*K)", "R_m"),
            Output("specific_heat", "Specific heat at constant pressure.", "kJ/(kg*K)", "c_p"),
            Output("heat_capacity_ratio", "Ratio of the specific heats.", "1", "k"),
            Output("pseudocritical_temperature", "Mole average of the critical temperatures.", "K", "T_pc"),
            Output("pseudocritical_pressure", "Mole average of the critical pressures.", "kPa", "p_pc"),
            Output("reduced_temperature", "Temperature over the pseudocritical one.", "1", "T_r"),
            Output("reduced_pressure", "Pressure over the pseudocritical one.", "1", "p_r"),
            Output("density", "Density at the state.", "kg/m**3", "ρ"),
        ),
        formulas=(
            "M = Σ y_i·M_i, y_i = (w_i/M_i)/Σ(w_j/M_j)",
            "c_p = Σ y_i·M_i·c_pi/M, k = c_p/(c_p − R/M)",
            "T_pc = Σ y_i·T_ci, p_pc = Σ y_i·p_ci",
            "ρ = p·M/(Z·R·T)",
        ),
        assumptions=(
            "The heat capacities are those of the ideal gas and add without mixing effects.",
            "The specific heats belong to one temperature, best the mean of the compression.",
        ),
        limitations=(
            "Near the dew point and at high pressure the real ratio of specific heats departs from this one.",
            "The mole average of the critical values is poor for mixtures of very unlike gases, such as hydrogen with heavy hydrocarbons, and for sour gas without a correction.",
        ),
        sources=(
            GAS_MIXTURE,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/P-402",
            "mechanical/Q-7001",
            "mechanical/Q-7008",
        ),
        formula=_formula,
    )
)
