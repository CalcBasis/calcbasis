"""mechanical/X-2301 — two columns at different pressure across an azeotrope."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2301"


SWING = own(
    "Balances of two columns on both sides of an azeotrope",
    "Derived from the balances of moles and of component A around each column and around both.",
)


def _formula(v, ctx):
    xf, xa, xb = v["feed"], v["product_a"], v["product_b"]
    if not xb < xf < xa:
        raise value_error(CALC_ID, "the feed must lie between the two products.", "Check the mole fractions of A.")
    high = max(v["azeotrope_1"], v["azeotrope_2"]) - v["approach"]
    low = min(v["azeotrope_1"], v["azeotrope_2"]) + v["approach"]
    gap = high - low
    if gap <= 1e-6:
        raise scope_error(
            CALC_ID,
            "the azeotrope does not shift enough between the two pressures.",
            "Take pressures further apart, a smaller approach, or an entrainer.",
        )
    if not xb < low or not high < xa:
        raise value_error(CALC_ID, "the products must lie outside of the two azeotropes.", "Check the mole fractions.")
    a = v["feed_flow"] * (xf - xb) / (xa - xb)
    b = v["feed_flow"] - a
    upper = (a * (xa - low) / gap, a * (xa - high) / gap)
    lower = (b * (low - xb) / gap, b * (high - xb) / gap)
    first_is_upper = v["azeotrope_1"] > v["azeotrope_2"]
    to_upper = sum(upper) <= sum(lower)
    down, up = upper if to_upper else lower
    ratio = (down + up) / v["feed_flow"]
    if ratio > 5.0:
        ctx.warn("large_recycle", "More than five times the feed goes round between the columns.")
    return {
        "flow_a": a,
        "flow_b": b,
        "from_upper": down,
        "from_lower": up,
        "upper_composition": high,
        "lower_composition": low,
        "recycle_ratio": ratio,
        "feed_pressure": 1.0 if to_upper == first_is_upper else 2.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure swing distillation: recycle between the two columns",
        version="1.0.0",
        summary=(
            "Flows between two columns that split a mixture with an azeotrope by working at two pressures, from "
            "the composition of the azeotrope at each pressure. Shows whether the shift is large enough."
        ),
        keywords=(
            "pressure swing distillation",
            "pressure sensitive azeotrope",
            "two column azeotrope separation",
            "recycle ratio azeotropic distillation",
            "break an azeotrope with pressure",
            "变压精馏",
            "压敏共沸物",
            "双塔变压精馏",
            "共沸物分离",
            "循环量计算",
        ),
        inputs=(
            positive("feed_flow", "Molar flow of the feed.", "kmol/h", "F"),
            inner_fraction("feed", "Mole fraction of component A in the feed.", "x_F"),
            inner_fraction("azeotrope_1", "Mole fraction of A in the azeotrope at the first pressure.", "x_a1"),
            inner_fraction("azeotrope_2", "Mole fraction of A in the azeotrope at the second pressure.", "x_a2"),
            inner_fraction(
                "product_a",
                "Mole fraction of A in the product rich in A.",
                "x_A",
                default=0.99,
                default_reason="example of a technical purity",
            ),
            inner_fraction(
                "product_b",
                "Mole fraction of A in the product rich in B.",
                "x_B",
                default=0.01,
                default_reason="example of a technical purity",
            ),
            Param(
                "approach",
                "Distance that each stream between the columns keeps from its azeotrope, as mole fraction.",
                symbol="δ",
                hard_min=0.0,
                hard_max=0.5,
                default=0.02,
                default_reason="no column reaches the azeotrope itself",
            ),
        ),
        outputs=(
            Output("flow_a", "Flow of the product rich in A.", "kmol/h", "P_A"),
            Output("flow_b", "Flow of the product rich in B.", "kmol/h", "P_B"),
            Output(
                "from_upper",
                "Flow of azeotropic mixture from the column whose azeotrope holds more A to the other one.",
                "kmol/h",
                "S_h",
            ),
            Output(
                "from_lower",
                "Flow of azeotropic mixture from the column whose azeotrope holds less A to the other one.",
                "kmol/h",
                "S_l",
            ),
            Output("upper_composition", "Mole fraction of A in the first of these flows.", "1", "x_h"),
            Output("lower_composition", "Mole fraction of A in the second of these flows.", "1", "x_l"),
            Output("recycle_ratio", "Sum of both flows over the feed.", "1", "r_S"),
            Output(
                "feed_pressure",
                "Pressure, 1 or 2, of the column that takes the feed at the smaller recycle.",
                "1",
                "n_p",
            ),
        ),
        formulas=(
            "x_h = max(x_a1, x_a2) − δ, x_l = min(x_a1, x_a2) + δ",
            "P_A = F·(x_F − x_B)/(x_A − x_B), P_B = F − P_A",
            "feed to the upper column: S_h = P_A·(x_A − x_l)/(x_h − x_l), S_l = P_A·(x_A − x_h)/(x_h − x_l)",
            "feed to the lower column: S_h = P_B·(x_l − x_B)/(x_h − x_l), S_l = P_B·(x_h − x_B)/(x_h − x_l)",
            "r_S = (S_h + S_l)/F, for the feed that gives the smaller sum",
        ),
        assumptions=(
            (
                "Two components with one azeotrope. The upper column is the one whose azeotrope holds more A; it "
                "gives the product rich in B, the other one that rich in A."
            ),
            (
                "For an azeotrope that boils lowest the flows between the columns are the distillates and the "
                "products the bottoms; for one that boils highest it is the other way round. The balance is the same."
            ),
        ),
        limitations=(
            (
                "The recycle grows without limit as the two azeotropes come close. A shift below about 0.05 is seldom "
                "worth it."
            ),
            (
                "Both flows have to be evaporated with reflux when the azeotrope boils lowest: the heat follows from "
                "them, not from the feed."
            ),
            "The columns still need enough stages; this balance does not show them.",
        ),
        sources=(SWING,),
        related=(
            "mechanical/X-1213",
            "mechanical/X-1207",
            "mechanical/X-1203",
            "mechanical/S-4012",
        ),
        formula=_formula,
    )
)
