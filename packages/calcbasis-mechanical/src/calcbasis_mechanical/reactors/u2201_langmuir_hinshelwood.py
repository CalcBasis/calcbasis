"""mechanical/U-2201 — rate law with adsorption on a catalyst."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CATALYSIS_CHAPTER, nonnegative, positive

CALC_ID = "mechanical/U-2201"


def _formula(v, ctx):
    kind = v["mechanism"]
    two = kind in ("two_adsorbed", "eley_rideal")
    want, other = ("rate_constant_second", "rate_constant") if two else ("rate_constant", "rate_constant_second")
    if v[want] is None or v[other] is not None:
        raise CalcError(
            "missing_input" if v[want] is None else "invalid_value",
            f"{CALC_ID}: {kind} takes {want} and no {other}.",
            hint=f"Give {want}.",
        )
    if kind == "eley_rideal" and v["adsorption_b"] > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: in eley_rideal B reacts from the gas and is not adsorbed.",
            hint="Leave adsorption_b out, or choose two_adsorbed.",
        )
    a, b, c = (v[f"adsorption_{i}"] * v[f"pressure_{i}"] for i in "abc")
    s = 1.0 + a + b + c
    power = 2.0 if kind in ("dual_site", "two_adsorbed") else 1.0
    rate = v[want] * v["pressure_a"] * (v["pressure_b"] if two else 1.0) / s**power
    out = {
        "rate": rate,
        "inhibition": s**power,
        "vacant_share": 1.0 / s,
        "coverage_a": a / s,
        "coverage_b": b / s,
        "coverage_c": c / s,
        "order_a": 1.0 - power * a / s,
        "order_b": (1.0 if two else 0.0) - power * b / s,
    }
    if power == 2.0 and v["adsorption_a"] > 0.0:
        out["best_pressure_a"] = (1.0 + b + c) / v["adsorption_a"]
        if v["pressure_a"] > out["best_pressure_a"]:
            ctx.warn("past_maximum", "More of A lowers the rate: it takes the sites that the reaction needs.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rate on a catalyst with adsorption (Langmuir-Hinshelwood, Eley-Rideal)",
        version="1.0.0",
        summary=(
            "Rate of a reaction on a solid catalyst with a single site, two sites, two adsorbed reactants or one "
            "reactant from the gas, with the share of empty and covered sites and the apparent orders."
        ),
        keywords=(
            "Langmuir-Hinshelwood",
            "Eley-Rideal",
            "Hougen-Watson rate law",
            "adsorption constant",
            "surface coverage catalyst",
            "heterogeneous catalysis rate",
            "朗缪尔-欣谢尔伍德",
            "埃利-里迪尔",
            "双曲型速率方程",
            "吸附平衡常数",
            "表面覆盖率",
            "气固催化",
        ),
        inputs=(
            Param(
                "mechanism",
                "single_site: A reacts on its site. dual_site: A needs an empty site beside it. two_adsorbed: A and B react on neighbouring sites. eley_rideal: adsorbed A reacts with B from the gas.",
                kind="choice",
                choices=("single_site", "dual_site", "two_adsorbed", "eley_rideal"),
            ),
            positive(
                "rate_constant",
                "Rate constant of single_site and dual_site, as in r = k·p_A/(...).",
                "mol/(kg*s*bar)",
                "k_1",
                required=False,
            ),
            positive(
                "rate_constant_second",
                "Rate constant of two_adsorbed and eley_rideal, as in r = k·p_A·p_B/(...).",
                "mol/(kg*s*bar**2)",
                "k_2",
                required=False,
            ),
            nonnegative("pressure_a", "Partial pressure of A.", "bar", "p_A"),
            nonnegative(
                "pressure_b",
                "Partial pressure of B, reactant or adsorbed product.",
                "bar",
                "p_B",
                required=False,
                default=0.0,
                default_reason="not present",
            ),
            nonnegative(
                "pressure_c",
                "Partial pressure of C, a product or poison that is adsorbed.",
                "bar",
                "p_C",
                required=False,
                default=0.0,
                default_reason="not present",
            ),
            nonnegative("adsorption_a", "Adsorption constant of A.", "1/bar", "K_A"),
            nonnegative(
                "adsorption_b",
                "Adsorption constant of B.",
                "1/bar",
                "K_B",
                required=False,
                default=0.0,
                default_reason="not adsorbed",
            ),
            nonnegative(
                "adsorption_c",
                "Adsorption constant of C.",
                "1/bar",
                "K_C",
                required=False,
                default=0.0,
                default_reason="not adsorbed",
            ),
        ),
        outputs=(
            Output("rate", "Rate of A per catalyst mass.", "mol/(kg*s)", "r_A"),
            Output("inhibition", "Factor by which adsorption lowers the rate.", "1", "D"),
            Output("vacant_share", "Share of empty sites.", "1", "θ_v"),
            Output("coverage_a", "Share of sites with A.", "1", "θ_A"),
            Output("coverage_b", "Share of sites with B.", "1", "θ_B"),
            Output("coverage_c", "Share of sites with C.", "1", "θ_C"),
            Output("order_a", "Apparent order in A.", "1", "n_A"),
            Output("order_b", "Apparent order in B.", "1", "n_B"),
            Output(
                "best_pressure_a", "Partial pressure of A with the highest rate, the others unchanged.", "bar", "p_Am"
            ),
        ),
        formulas=(
            "s = 1 + K_A·p_A + K_B·p_B + K_C·p_C, θ_v = 1/s, θ_i = K_i·p_i/s",
            "single_site: r_A = k_1·p_A/s; dual_site: r_A = k_1·p_A/s²",
            "two_adsorbed: r_A = k_2·p_A·p_B/s²",
            "eley_rideal: r_A = k_2·p_A·p_B/s with B not adsorbed",
            "n_A = 1 − m·θ_A, m = 1 or 2 as the power of s",
        ),
        assumptions=(
            "The surface reaction is the slowest step, adsorption is at equilibrium, and all sites are alike.",
            "The rate constant contains the adsorption constants, as in the source.",
        ),
        limitations=(
            "The reverse reaction is left out: stay well below equilibrium.",
            "The rate is that of the surface. Diffusion in the pellet lowers it.",
            "A good fit to data does not prove the mechanism.",
        ),
        sources=(CATALYSIS_CHAPTER,),
        related=(
            "mechanical/U-2001",
            "mechanical/U-2003",
            "mechanical/U-2202",
            "mechanical/U-3206",
        ),
        formula=_formula,
    )
)
