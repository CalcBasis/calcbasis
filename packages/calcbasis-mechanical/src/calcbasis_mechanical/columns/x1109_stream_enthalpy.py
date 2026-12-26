"""mechanical/X-1109 — enthalpy of a stream."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-1109"


ENTHALPY = own(
    "Enthalpy of ideal mixtures",
    "Liquids are heated from the reference temperature; vapours are evaporated there and then heated.",
)


def _formula(v, ctx):
    rows, warm = v["components"], v["temperature"] - v["reference_temperature"]
    sums = [sum(row[name] for row in rows) for name in ("liquid_fraction", "vapor_fraction")]
    if max(abs(whole - 1.0) for whole in sums) > 0.005:
        raise value_error(
            CALC_ID,
            f"the mole fractions add up to {sums[0]:.4g} and {sums[1]:.4g}, not to 1.",
            "Give both columns; without vapour repeat the liquid.",
        )
    liquid = sum(row["liquid_fraction"] * row["liquid_heat_capacity"] for row in rows) / sums[0] * warm / 1000.0
    liquid += v["heat_of_mixing"]
    vapor = (
        sum(
            row["vapor_fraction"] * (row["heat_of_vaporization"] + row["vapor_heat_capacity"] * warm / 1000.0)
            for row in rows
        )
        / sums[1]
    )
    if vapor <= liquid:
        raise scope_error(
            CALC_ID, "the vapour would hold no more heat than the liquid.", "The data do not reach to this temperature."
        )
    if abs(warm) > 150.0:
        ctx.warn("far_reference", "More than 150 K from the reference: mean heat capacities become rough.")
    share = v["vapor_share"]
    out = {
        "liquid_enthalpy": liquid,
        "vapor_enthalpy": vapor,
        "difference": vapor - liquid,
        "stream_enthalpy": (1.0 - share) * liquid + share * vapor,
    }
    if v["flow"] is not None:
        out["heat_flow"] = v["flow"] * out["stream_enthalpy"] / 3.6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Enthalpy of a liquid or vapour stream for a column heat balance",
        version="1.0.0",
        summary=(
            "Molar enthalpy of a mixture as liquid, as vapour or partly evaporated, from heat capacities and "
            "heats of vaporization at one reference temperature, with the heat content of a stream."
        ),
        keywords=(
            "enthalpy of a mixture",
            "stream enthalpy distillation",
            "ideal liquid enthalpy",
            "vapour enthalpy from heat capacity",
            "heat of mixing",
            "混合物焓",
            "物流焓 计算",
            "液体焓 气体焓",
            "塔的热量平衡 焓",
            "混合热",
        ),
        inputs=(
            Param(
                "components",
                "The components of the stream.",
                kind="table",
                min_rows=1,
                max_rows=10,
                fields=(
                    fraction("liquid_fraction", "Mole fraction in the liquid.", "x_i"),
                    fraction("vapor_fraction", "Mole fraction in the vapour.", "y_i"),
                    positive(
                        "liquid_heat_capacity", "Heat capacity of the liquid, mean over the range.", "J/(mol*K)", "c_Li"
                    ),
                    positive(
                        "vapor_heat_capacity", "Heat capacity of the vapour, mean over the range.", "J/(mol*K)", "c_Vi"
                    ),
                    positive(
                        "heat_of_vaporization", "Heat of vaporization at the reference temperature.", "kJ/mol", "h_i"
                    ),
                ),
            ),
            temperature("temperature", "Temperature of the stream.", "t"),
            temperature(
                "reference_temperature",
                "Temperature at which the pure liquids have the enthalpy 0.",
                "t_0",
                default=25.0,
                default_reason="usual reference",
            ),
            fraction(
                "vapor_share",
                "Share of the stream that is vapour, in moles.",
                "ψ",
                default=0.0,
                default_reason="liquid",
            ),
            Param(
                "heat_of_mixing",
                "Heat taken up when the liquids are mixed, per mole of mixture; negative when the mixture warms.",
                unit="kJ/mol",
                symbol="h_E",
                default=0.0,
                default_reason="ideal liquid",
                hard_min=-50.0,
                hard_max=50.0,
            ),
            positive("flow", "Flow of the stream.", "kmol/h", "F", required=False),
        ),
        outputs=(
            Output("liquid_enthalpy", "Molar enthalpy of the liquid.", "kJ/mol", "h_L"),
            Output("vapor_enthalpy", "Molar enthalpy of the vapour.", "kJ/mol", "h_V"),
            Output("difference", "Vapour less liquid.", "kJ/mol", "Δh"),
            Output("stream_enthalpy", "Molar enthalpy of the stream.", "kJ/mol", "h_S"),
            Output("heat_flow", "Heat content of the stream.", "kW", "Q_S"),
        ),
        formulas=(
            "h_L = Σ x_i·c_Li·(t − t_0) + h_E",
            "h_V = Σ y_i·[h_i + c_Vi·(t − t_0)]",
            "Δh = h_V − h_L",
            "h_S = (1 − ψ)·h_L + ψ·h_V",
            "Q_S = F·h_S",
        ),
        assumptions=(
            "Ideal vapour, so its enthalpy does not depend on the pressure.",
            "Mean heat capacities hold over the whole range from the reference temperature.",
        ),
        limitations=(
            (
                "All streams of one balance need the same reference temperature. Only differences of enthalpies have "
                "a meaning."
            ),
            (
                "The heat of vaporization belongs to the reference temperature, not to the boiling point. "
                "mechanical/X-1005 converts it."
            ),
            "Near the critical point and at high pressure the vapour is not ideal: see mechanical/X-1301.",
        ),
        sources=(ENTHALPY,),
        related=(
            "mechanical/X-1005",
            "mechanical/X-1405",
            "mechanical/X-7001",
            "mechanical/X-7006",
        ),
        formula=_formula,
    )
)
