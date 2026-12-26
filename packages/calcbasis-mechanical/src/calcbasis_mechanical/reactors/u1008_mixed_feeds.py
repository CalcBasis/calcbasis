"""mechanical/U-1008 — composition of mixed feeds."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import nonnegative, own, positive, temperature

CALC_ID = "mechanical/U-1008"


def _formula(v, ctx):
    rows = v["streams"]
    flow = sum(r["flow"] for r in rows)
    a, b = (sum(r["flow"] * r[name] for r in rows) for name in ("concentration_a", "concentration_b"))
    if a <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: no stream contains A.", hint="Give concentration_a.")
    out = {
        "flow": flow,
        "concentration_a": a / flow,
        "concentration_b": b / flow,
        "molar_a": a,
        "molar_b": b,
        "ratio": b / a,
        "temperature": sum(r["flow"] * r["temperature"] for r in rows) / flow,
    }
    if b > 0.0:
        out["highest_conversion"] = min(1.0, b / a / v["reactant_coefficient"])
        if out["highest_conversion"] < 1.0:
            ctx.warn("b_limits", "There is not enough B to use up A.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Composition of a reactor feed from several streams",
        version="1.0.0",
        summary=(
            "Concentrations, molar flows, ratio of the reactants and temperature of a feed mixed from several "
            "liquid streams, and the highest conversion that the second reactant allows."
        ),
        keywords=(
            "mixed feed concentration",
            "feed streams mixing",
            "inlet concentration reactor",
            "dilution of feed",
            "molar flow of feed",
            "混合进料浓度",
            "多股进料",
            "反应器入口浓度",
            "稀释",
            "进料摩尔比",
        ),
        inputs=(
            Param(
                "streams",
                "Streams that are mixed. For a batch give volumes in m³ as flows in m³/h.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    positive("flow", "Volume flow of the stream.", "m**3/h", "q_i"),
                    nonnegative("concentration_a", "Concentration of reactant A.", "mol/L", "C_Ai"),
                    nonnegative(
                        "concentration_b",
                        "Concentration of reactant B.",
                        "mol/L",
                        "C_Bi",
                        required=False,
                        default=0.0,
                        default_reason="no B in the stream",
                    ),
                    temperature(
                        "temperature",
                        "Temperature of the stream.",
                        "t_i",
                        required=False,
                        default=25.0,
                        default_reason="room temperature",
                    ),
                ),
            ),
            positive(
                "reactant_coefficient",
                "Moles of B used per mole of A.",
                "1",
                "b",
                required=False,
                default=1.0,
                default_reason="one to one",
            ),
        ),
        outputs=(
            Output("flow", "Total volume flow.", "m**3/h", "q"),
            Output("concentration_a", "Concentration of A in the mixture.", "mol/L", "C_A0"),
            Output("concentration_b", "Concentration of B in the mixture.", "mol/L", "C_B0"),
            Output("molar_a", "Molar flow of A.", "kmol/h", "F_A0"),
            Output("molar_b", "Molar flow of B.", "kmol/h", "F_B0"),
            Output("ratio", "Moles of B per mole of A.", "1", "M_B"),
            Output("highest_conversion", "Conversion of A when B is used up, or 1.", "1", "X_m"),
            Output("temperature", "Temperature of the mixture.", "degC", "t_0"),
        ),
        formulas=(
            "q = Σq_i, C_A0 = Σ(q_i·C_Ai)/q, C_B0 = Σ(q_i·C_Bi)/q",
            "F_A0 = q·C_A0, F_B0 = q·C_B0, M_B = C_B0/C_A0, X_m = min(1, M_B/b)",
            "t_0 = Σ(q_i·t_i)/q",
        ),
        assumptions=(
            "The volumes add up. All streams have the same heat capacity per volume.",
            "No reaction and no heat of mixing before the reactor.",
        ),
        limitations=(
            "Strong acids, alkalis and alcohol with water shrink and warm up on mixing.",
            "Not for gases of different temperature or pressure.",
        ),
        sources=(
            own(
                "Balance of the mixed streams",
                "Moles, volume and heat of the streams added up; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-1002",
            "mechanical/U-1003",
            "mechanical/U-3101",
            "mechanical/U-3201",
        ),
        formula=_formula,
    )
)
