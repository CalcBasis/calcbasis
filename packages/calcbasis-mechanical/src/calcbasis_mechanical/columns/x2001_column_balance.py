"""mechanical/X-2001 — balance of a column with two products."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, inner_fraction, one_of, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2001"


BALANCE = own(
    "Balance of a column", "Derived from the balances of both components over the column and over the feed stage."
)


def _formula(v, ctx):
    one, two = v["light_molar_mass"], v["heavy_molar_mass"]
    which = one_of(CALC_ID, v, "bottom_fraction", "recovery")

    def moles(w):
        return w if v["basis"] == "mole" else (w / one) / (w / one + (1.0 - w) / two)

    def mass(x):
        return x * one + (1.0 - x) * two

    xf, xd = moles(v["feed_fraction"]), moles(v["top_fraction"])
    feed = (
        v["feed_moles"] if one_of(CALC_ID, v, "feed_mass", "feed_moles") == "feed_moles" else v["feed_mass"] / mass(xf)
    )
    if xd <= xf:
        raise value_error(CALC_ID, "the distillate has to be richer than the feed.", "Check the fractions.")
    if which == "recovery":
        share = v["recovery"] * xf / xd
        xb = xf * (1.0 - v["recovery"]) / (1.0 - share)
    else:
        xb = moles(v["bottom_fraction"])
        if xb >= xf:
            raise value_error(CALC_ID, "the bottoms have to be poorer than the feed.", "Check the fractions.")
        share = (xf - xb) / (xd - xb)
    top, bottom = share * feed, (1.0 - share) * feed
    out = {
        "distillate_mass": top * mass(xd),
        "bottoms_mass": bottom * mass(xb),
        "distillate": top,
        "bottoms": bottom,
        "light_recovery": top * xd / (feed * xf),
        "heavy_recovery": bottom * (1.0 - xb) / (feed * (1.0 - xf)),
        "bottom_purity": xb if v["basis"] == "mole" else xb * one / mass(xb),
        "feed_mole_fraction": xf,
        "top_mole_fraction": xd,
        "bottom_mole_fraction": xb,
    }
    if v["reflux_ratio"] is not None:
        liquid, vapor, q = v["reflux_ratio"] * top, (v["reflux_ratio"] + 1.0) * top, v["feed_quality"]
        out.update(top_vapor=vapor, top_liquid=liquid)
        out.update(bottom_vapor=vapor - (1.0 - q) * feed, bottom_liquid=liquid + q * feed)
        if out["bottom_vapor"] <= 0.0 or out["bottom_liquid"] <= 0.0:
            raise scope_error(CALC_ID, "no vapour or no liquid is left below the feed.", "Raise the reflux ratio.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column balance: products, recovery and flows inside the column, by mass or by mole",
        version="1.0.0",
        summary=(
            "Top and bottom product of a column for two components from the feed and the purities or the "
            "recovery, in kilograms and in moles, and with a reflux ratio the flows of vapour and liquid above "
            "and below the feed."
        ),
        keywords=(
            "distillation column mass balance",
            "distillate and bottoms flow",
            "recovery of light component",
            "mass fraction to mole fraction distillation",
            "internal flows of a column",
            "boil-up from reflux ratio",
            "精馏塔物料衡算",
            "塔顶塔底产品流量",
            "回收率",
            "质量分数换算摩尔分数",
            "精馏段提馏段流量",
            "塔内汽液流量",
        ),
        inputs=(
            Param(
                "basis",
                "Whether the fractions are shares of the mass or of the moles.",
                kind="choice",
                choices=("mass", "mole"),
            ),
            positive("light_molar_mass", "Molar mass of the light component.", "g/mol", "M_1"),
            positive("heavy_molar_mass", "Molar mass of the heavy component.", "g/mol", "M_2"),
            positive("feed_mass", "Mass flow of the feed.", "kg/h", "m_F", required=False),
            positive("feed_moles", "Molar flow of the feed.", "kmol/h", "F", required=False),
            inner_fraction("feed_fraction", "Light component in the feed.", "w_F"),
            fraction("top_fraction", "Light component in the distillate.", "w_D"),
            fraction("bottom_fraction", "Light component in the bottoms.", "w_B", required=False),
            inner_fraction(
                "recovery", "Share of the light component that reaches the distillate.", "φ", required=False
            ),
            positive("reflux_ratio", "Reflux over distillate, in moles.", "1", "R", required=False),
            Param(
                "feed_quality",
                "Thermal condition of the feed: 1 boiling liquid, 0 saturated vapour.",
                symbol="q",
                hard_min=-10.0,
                hard_max=10.0,
                default=1.0,
                default_reason="feed at its boiling point",
            ),
        ),
        outputs=(
            Output("distillate_mass", "Mass flow of the distillate.", "kg/h", "m_D"),
            Output("bottoms_mass", "Mass flow of the bottoms.", "kg/h", "m_B"),
            Output("distillate", "Molar flow of the distillate.", "kmol/h", "D"),
            Output("bottoms", "Molar flow of the bottoms.", "kmol/h", "B"),
            Output("light_recovery", "Share of the light component in the distillate.", "1", "φ_1"),
            Output("heavy_recovery", "Share of the heavy component in the bottoms.", "1", "φ_2"),
            Output("bottom_purity", "Light component in the bottoms, on the basis of the inputs.", "1", "w_b"),
            Output("feed_mole_fraction", "Mole fraction of the light component in the feed.", "1", "x_F"),
            Output("top_mole_fraction", "Mole fraction of the light component in the distillate.", "1", "x_D"),
            Output("bottom_mole_fraction", "Mole fraction of the light component in the bottoms.", "1", "x_B"),
            Output("top_vapor", "Vapour above the feed.", "kmol/h", "V_1"),
            Output("top_liquid", "Liquid above the feed.", "kmol/h", "L_1"),
            Output("bottom_vapor", "Vapour below the feed, the boil-up.", "kmol/h", "V_2"),
            Output("bottom_liquid", "Liquid below the feed.", "kmol/h", "L_2"),
        ),
        formulas=(
            "x = (w/M_1)/[w/M_1 + (1 − w)/M_2] for shares of the mass",
            "D/F = (x_F − x_B)/(x_D − x_B), or D/F = φ·x_F/x_D",
            "B = F − D, x_B = (F·x_F − D·x_D)/B",
            "m = n·[x·M_1 + (1 − x)·M_2] for each flow",
            "φ_1 = D·x_D/(F·x_F), φ_2 = B·(1 − x_B)/[F·(1 − x_F)]",
            "L_1 = R·D, V_1 = (R + 1)·D",
            "L_2 = L_1 + q·F, V_2 = V_1 − (1 − q)·F",
        ),
        assumptions=(
            "Two components, or two groups of components taken as two.",
            "Steady state, no side stream, no live steam.",
            "The flows inside the column are constant in moles (equal molar heats of vaporization).",
        ),
        limitations=(
            "Purities that a balance allows may still be out of reach, for example beyond an azeotrope.",
            (
                "The reflux ratio is a ratio of moles; it equals that of the masses, since reflux and distillate have "
                "the same composition."
            ),
            "With live steam take mechanical/X-2005, for more components mechanical/X-2101.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/S-4012",
            "mechanical/X-1410",
            "mechanical/X-2101",
            "mechanical/X-7001",
        ),
        formula=_formula,
    )
)
