"""mechanical/U-1003 — concentrations from the conversion."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    GAS_CONSTANT,
    LECTURE_STOICHIOMETRY,
    MOLE_BALANCE,
    ZERO,
    fraction,
    missing,
    nonnegative,
    positive,
    scope_error,
    temperature,
)

CALC_ID = "mechanical/U-1003"


def _formula(v, ctx):
    x, b = v["conversion"], v["coefficient_b"]
    if b * x > v["ratio_b"] * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: B runs out at a conversion of {v['ratio_b'] / b:.4g}.",
            hint="Give ratio_b, the moles of B per mole of A in the feed, or a lower conversion.",
        )
    delta = v["coefficient_c"] + v["coefficient_d"] - b - 1.0
    feed, ratio = v["concentration"], 1.0
    out = {"mole_change": delta}
    if v["phase"] == "liquid":
        if feed is None:
            raise missing(CALC_ID, "a liquid needs the concentration of A in the feed.", "Give concentration.")
        epsilon = 0.0
    else:
        y, t0, p0 = v["feed_fraction"], v["feed_temperature"], v["feed_pressure"]
        if y is None:
            raise missing(CALC_ID, "a gas needs feed_fraction, the mole fraction of A.", "Count the inert gas in.")
        if y * (1.0 + v["ratio_b"] + v["ratio_c"] + v["ratio_d"]) > 1.0 + 1e-6:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: feed_fraction is too high for the other gases in the feed.",
                hint="The mole fractions of A, B, C and D together cannot pass 1.",
            )
        epsilon = y * delta
        if feed is None:
            if t0 is None or p0 is None:
                raise missing(
                    CALC_ID, "the feed needs its concentration, or its temperature and pressure.", "Give one or both."
                )
            feed = y * p0 / (GAS_CONSTANT * (t0 + ZERO))
        ratio = 1.0 + epsilon * x
        for name, start, power in (("temperature", t0, 1), ("pressure", p0, -1)):
            if v[name] is not None:
                if start is None:
                    raise missing(CALC_ID, f"a new {name} needs feed_{name}.", f"Give feed_{name}.")
                shift = ZERO if name == "temperature" else 0.0
                ratio *= ((v[name] + shift) / (start + shift)) ** power
        out["fraction_a"] = y * (1.0 - x) / (1.0 + epsilon * x) if 1.0 + epsilon * x > 0.0 else 0.0
    if ratio <= 0.0:
        raise scope_error(CALC_ID, "no gas is left at this conversion.", "Lower the conversion.")
    scale = feed / ratio
    return out | {
        "concentration_a": scale * (1.0 - x),
        "concentration_b": scale * max(v["ratio_b"] - b * x, 0.0),
        "concentration_c": scale * (v["ratio_c"] + v["coefficient_c"] * x),
        "concentration_d": scale * (v["ratio_d"] + v["coefficient_d"] * x),
        "volume_ratio": ratio,
        "expansion": epsilon,
        "feed_concentration": feed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Concentrations of all species from the conversion",
        version="1.0.0",
        summary=(
            "Concentrations of A, B, C, D in the reaction A + b B → c C + d D at a given conversion of A, for a "
            "liquid or a gas whose volume changes with the moles, the temperature and the pressure."
        ),
        keywords=(
            "stoichiometric table",
            "concentration in terms of conversion",
            "volume change factor epsilon",
            "variable volume gas reaction",
            "expansion factor",
            "组分浓度与转化率",
            "化学计量表",
            "膨胀因子",
            "变体积气相反应",
            "体积变化",
        ),
        inputs=(
            Param(
                "phase",
                "Liquid of constant density, or ideal gas.",
                kind="choice",
                choices=("liquid", "gas"),
                default="liquid",
                default_reason="no change of volume",
            ),
            positive(
                "concentration",
                "Concentration of A in the feed. For a gas give this or the share of A with pressure and temperature.",
                "mol/L",
                "C_A0",
                required=False,
            ),
            fraction("conversion", "Conversion of A.", "X"),
            Param(
                "feed_fraction",
                "Mole fraction of A in the whole feed, inert gas included, for a gas.",
                unit="1",
                symbol="y_A0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            temperature("feed_temperature", "Temperature of the feed, for a gas.", "t_0", required=False),
            positive("feed_pressure", "Absolute pressure of the feed, for a gas.", "kPa", "p_0", required=False),
            temperature(
                "temperature", "Temperature at this conversion; the feed temperature if left out.", "t", required=False
            ),
            positive(
                "pressure",
                "Absolute pressure at this conversion; the feed pressure if left out.",
                "kPa",
                "p",
                required=False,
            ),
            nonnegative(
                "coefficient_b",
                "Moles of B used per mole of A.",
                "1",
                "b",
                required=False,
                default=0.0,
                default_reason="no second reactant",
            ),
            nonnegative(
                "coefficient_c",
                "Moles of C formed per mole of A.",
                "1",
                "c",
                required=False,
                default=1.0,
                default_reason="one mole of product",
            ),
            nonnegative(
                "coefficient_d",
                "Moles of D formed per mole of A.",
                "1",
                "d",
                required=False,
                default=0.0,
                default_reason="no second product",
            ),
            nonnegative(
                "ratio_b",
                "Moles of B per mole of A in the feed.",
                "1",
                "θ_B",
                required=False,
                default=0.0,
                default_reason="none in the feed",
            ),
            nonnegative(
                "ratio_c",
                "Moles of C per mole of A in the feed.",
                "1",
                "θ_C",
                required=False,
                default=0.0,
                default_reason="none in the feed",
            ),
            nonnegative(
                "ratio_d",
                "Moles of D per mole of A in the feed.",
                "1",
                "θ_D",
                required=False,
                default=0.0,
                default_reason="none in the feed",
            ),
        ),
        outputs=(
            Output("concentration_a", "Concentration of A.", "mol/L", "C_A"),
            Output("concentration_b", "Concentration of B.", "mol/L", "C_B"),
            Output("concentration_c", "Concentration of C.", "mol/L", "C_C"),
            Output("concentration_d", "Concentration of D.", "mol/L", "C_D"),
            Output("volume_ratio", "Volume, or volume flow, over that of the feed.", "1", "R_v"),
            Output("expansion", "Relative change of the moles at full conversion.", "1", "ε"),
            Output("mole_change", "Change of the moles per mole of A.", "1", "δ"),
            Output("feed_concentration", "Concentration of A in the feed.", "mol/L", "C_f"),
            Output("fraction_a", "Mole fraction of A, for a gas.", "1", "y_A"),
        ),
        formulas=(
            "δ = c + d − b − 1, ε = y_A0·δ (gas), ε = 0 (liquid)",
            "C_f = C_A0 or y_A0·p_0/(R·T_0)",
            "R_v = (1 + ε·X)·(T/T_0)·(p_0/p) (gas), R_v = 1 (liquid)",
            "C_A = C_f·(1 − X)/R_v, C_B = C_f·(θ_B − b·X)/R_v",
            "C_C = C_f·(θ_C + c·X)/R_v, C_D = C_f·(θ_D + d·X)/R_v",
            "y_A = y_A0·(1 − X)/(1 + ε·X)",
        ),
        assumptions=(
            "The gas is ideal and stays a gas.",
            "The density of a liquid does not change with the reaction.",
        ),
        limitations=(
            "A gas in a closed vessel of fixed volume keeps its volume: enter it as a liquid.",
            "At high pressure the gas is not ideal; the compressibility is left out.",
        ),
        sources=(
            LECTURE_STOICHIOMETRY,
            MOLE_BALANCE,
        ),
        related=(
            "mechanical/U-1002",
            "mechanical/U-3202",
            "mechanical/P-401",
        ),
        formula=_formula,
    )
)
