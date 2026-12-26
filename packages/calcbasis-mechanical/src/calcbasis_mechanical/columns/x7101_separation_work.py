"""mechanical/X-7101 — least work of separation and thermodynamic efficiency of a column."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import R_GAS, ZERO, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-7101"


MIXING = own(
    "Free energy of mixing of an ideal solution and the Carnot factor",
    "Derived from the entropy of mixing of ideal mixtures and the work value of heat between two temperatures.",
)


def _formula(v, ctx):
    rows = v["components"]
    if any(row["distillate"] > row["feed"] * (1.0 + 1e-9) for row in rows):
        raise value_error(CALC_ID, "a product takes more of a component than the feed holds.", "Check the table.")
    feed = [row["feed"] for row in rows]
    top = [min(row["distillate"], row["feed"]) for row in rows]
    rest = [f - d for f, d in zip(feed, top, strict=True)]
    if sum(top) <= 0.0 or sum(rest) <= 0.0:
        raise value_error(CALC_ID, "one of the two products is empty.", "Check the table.")

    def order(flows):
        whole = sum(flows)
        return sum(n * math.log(n / whole) for n in flows if n > 0.0)

    kelvin = v["surroundings_temperature"] + ZERO
    if kelvin <= 0.0:
        raise value_error(CALC_ID, "the surroundings are at absolute zero.", "Check the temperature.")
    work = max(R_GAS * kelvin * (order(top) + order(rest) - order(feed)) / 3600.0, 0.0)
    out = {"least_work": work, "molar_work": work * 3.6 / sum(feed)}
    given = [v[name] is not None for name in ("reboiler_duty", "reboiler_temperature", "condenser_temperature")]
    if any(given) or v["condenser_duty"] is not None:
        if not all(given):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the efficiency needs reboiler_duty, reboiler_temperature and condenser_temperature.",
                hint="Leave out all of them for the least work alone.",
            )
        hot, cold = v["reboiler_temperature"] + ZERO, v["condenser_temperature"] + ZERO
        away = v["condenser_duty"] if v["condenser_duty"] is not None else v["reboiler_duty"]
        if not 0.0 < cold < hot:
            raise value_error(CALC_ID, "the condenser must be colder than the reboiler.", "Check the temperatures.")
        supplied = v["reboiler_duty"] * (1.0 - kelvin / hot) - away * (1.0 - kelvin / cold)
        if supplied <= work:
            raise scope_error(
                CALC_ID,
                "the heat has less work value than the separation needs.",
                "Such a column cannot exist; check duties, temperatures and flows.",
            )
        out.update(supplied_work=supplied, efficiency=work / supplied, lost_work=supplied - work)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least work of separation and thermodynamic efficiency of a column",
        version="1.0.0",
        summary=(
            "Least work that splits a feed into two products of given composition, and how much of the work value "
            "of the heat a distillation column uses for it."
        ),
        keywords=(
            "minimum work of separation",
            "thermodynamic efficiency of distillation",
            "second law efficiency column",
            "entropy of mixing separation",
            "exergy loss distillation column",
            "最小分离功",
            "精馏塔热力学效率",
            "分离过程㶲分析",
            "混合熵",
            "精馏能量效率",
        ),
        inputs=(
            Param(
                "components",
                "The components of the feed.",
                kind="table",
                min_rows=2,
                max_rows=12,
                fields=(
                    Param("feed", "Molar flow in the feed.", unit="kmol/h", symbol="f_i", hard_min=0.0),
                    Param(
                        "distillate",
                        "Molar flow that goes to the first product, such as the distillate.",
                        unit="kmol/h",
                        symbol="d_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            temperature(
                "surroundings_temperature",
                "Temperature of the surroundings.",
                "t_0",
                default=25.0,
                default_reason="usual reference",
            ),
            positive("reboiler_duty", "Heat flow into the reboiler.", "kW", "Q_R", required=False),
            temperature("reboiler_temperature", "Temperature at which this heat is taken up.", "t_R", required=False),
            positive(
                "condenser_duty",
                "Heat flow out of the condenser; without it that of the reboiler.",
                "kW",
                "Q_C",
                required=False,
            ),
            temperature("condenser_temperature", "Temperature at which this heat is given off.", "t_C", required=False),
        ),
        outputs=(
            Output("least_work", "Least power for the separation.", "kW", "W_m"),
            Output("molar_work", "Least work per mole of feed.", "kJ/mol", "w_m"),
            Output("supplied_work", "Work value of the heat that the column uses.", "kW", "W_s"),
            Output("efficiency", "Least work over the work value of the heat.", "1", "η"),
            Output("lost_work", "Work value that is lost in the column.", "kW", "W_l"),
        ),
        formulas=(
            "n_1 = Σ d_i, n_2 = Σ (f_i − d_i), n_F = Σ f_i",
            "W_m = R·T_0·[Σ d_i·ln(d_i/n_1) + Σ (f_i − d_i)·ln((f_i − d_i)/n_2) − Σ f_i·ln(f_i/n_F)]",
            "w_m = W_m/n_F",
            "W_s = Q_R·(1 − T_0/T_R) − Q_C·(1 − T_0/T_C)",
            "η = W_m/W_s, W_l = W_s − W_m",
        ),
        assumptions=(
            "Ideal mixture; feed and products at the temperature and pressure of the surroundings.",
            "The heat is taken up and given off at one temperature each.",
        ),
        limitations=(
            (
                "Even good columns reach only a small efficiency by this measure, because heat passes the column over "
                "a larger temperature span than needed."
            ),
            "For mixtures far from ideal the least work differs; an azeotrope can need more or less.",
            (
                "Temperature differences in reboiler and condenser are outside of the column; take the temperatures "
                "of steam and cooling water to include them."
            ),
        ),
        sources=(MIXING,),
        related=(
            "mechanical/S-4011",
            "mechanical/X-7301",
            "mechanical/X-2301",
        ),
        formula=_formula,
    )
)
