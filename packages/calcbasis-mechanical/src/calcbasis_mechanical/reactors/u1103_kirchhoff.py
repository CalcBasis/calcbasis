"""mechanical/U-1103 — heat of reaction at another temperature."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ZERO, own, temperature

CALC_ID = "mechanical/U-1103"


def _formula(v, ctx):
    t0, t1 = v["reference_temperature"] + ZERO, v["temperature"] + ZERO
    total = mean = 0.0
    for i, r in enumerate(v["species"], 1):
        a, b, c = r["capacity_a"], r["capacity_b"], r["capacity_c"]
        if min(a + b * t + c * t * t for t in (t0, t1)) <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the heat capacity of species {i} is not above zero at both temperatures.",
                hint="T is in K in the polynomial; check the factors.",
            )
        average = a + b * (t1 + t0) / 2.0 + c * (t1 * t1 + t1 * t0 + t0 * t0) / 3.0
        mean += r["coefficient"] * average
    total = mean * (t1 - t0) / 1000.0
    return {"reaction_heat": v["reaction_enthalpy"] + total, "change": total, "capacity_change": mean}


register(
    Calculation(
        id=CALC_ID,
        name="Heat of reaction at another temperature (Kirchhoff's law)",
        version="1.0.0",
        summary=(
            "Carries a heat of reaction from the temperature at which it is known to the temperature of the "
            "reactor, with heat capacities that are constant or polynomials of the temperature."
        ),
        keywords=(
            "Kirchhoff law reaction enthalpy",
            "heat of reaction temperature",
            "heat capacity change of reaction",
            "reaction enthalpy correction",
            "基希霍夫公式",
            "反应热与温度",
            "热容差",
            "不同温度反应热",
        ),
        inputs=(
            Param(
                "reaction_enthalpy",
                "Known heat of reaction for the coefficients as given: negative if heat is released.",
                unit="kJ/mol",
                symbol="Δ H_R",
                hard_min=-20000.0,
                hard_max=20000.0,
            ),
            temperature(
                "reference_temperature",
                "Temperature of the known heat of reaction.",
                "t_R",
                required=False,
                default=25.0,
                default_reason="tables hold for 25 °C",
            ),
            temperature("temperature", "Wanted temperature.", "t"),
            Param(
                "species",
                "Species with the heat capacity C_p = a + b·T + c·T² with T in K.",
                kind="table",
                min_rows=1,
                max_rows=8,
                fields=(
                    Param(
                        "coefficient",
                        "Moles in the equation: negative if used, positive if formed.",
                        unit="1",
                        symbol="ν_i",
                        hard_min=-100.0,
                        hard_max=100.0,
                    ),
                    Param("capacity_a", "Constant part a, or the mean heat capacity.", unit="J/(mol*K)", symbol="a_i"),
                    Param(
                        "capacity_b",
                        "Factor b of the temperature.",
                        unit="J/(mol*K**2)",
                        symbol="b_i",
                        default=0.0,
                        default_reason="constant heat capacity",
                    ),
                    Param(
                        "capacity_c",
                        "Factor c of the square of the temperature.",
                        unit="J/(mol*K**3)",
                        symbol="c_i",
                        default=0.0,
                        default_reason="no square term",
                    ),
                ),
            ),
        ),
        outputs=(
            Output("reaction_heat", "Heat of reaction at the wanted temperature.", "kJ/mol", "Δ H"),
            Output("change", "Difference to the known heat of reaction.", "kJ/mol", "Δ H_c"),
            Output("capacity_change", "Mean change of the heat capacity by the reaction.", "J/(mol*K)", "Δ C_p"),
        ),
        formulas=(
            "ΔH = ΔH_R + ΔH_c, ΔH_c = ∫Σν_i·C_pi dT from T_R to T",
            "ΔH_c = Σν_i·[a_i·(T − T_R) + b_i·(T² − T_R²)/2 + c_i·(T³ − T_R³)/3]/1000",
            "ΔC_p = 1000·ΔH_c/(T − T_R)",
        ),
        assumptions=("No species melts, boils or condenses between the two temperatures.",),
        limitations=(
            (
                "A change of phase in between adds its own heat: go in steps or start from the heat of reaction with "
                "the right phase."
            ),
            "The polynomials must hold for the whole range.",
        ),
        sources=(
            own(
                "Kirchhoff's law",
                "The derivative of the heat of reaction with the temperature is the change of the heat capacity; integrated from there.",
            ),
        ),
        related=(
            "mechanical/U-1102",
            "mechanical/U-1101",
            "mechanical/U-1202",
            "mechanical/U-1105",
        ),
        formula=_formula,
    )
)
