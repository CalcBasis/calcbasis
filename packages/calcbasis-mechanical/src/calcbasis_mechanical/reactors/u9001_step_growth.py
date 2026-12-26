"""mechanical/U-9001 — degree of polymerization in step growth (Carothers)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import nonnegative, one_of, own, positive, scope_error
from ._polymer import STEP_LECTURE

CALC_ID = "mechanical/U-9001"


def _formula(v, ctx):
    if one_of(CALC_ID, v, ("ratio", "end_capper"), required=False) == "end_capper":
        r = 1.0 / (1.0 + v["end_capper"])
    else:
        r = 1.0 if v["ratio"] is None else v["ratio"]
    out = {"ratio_used": r}
    highest = None if r == 1.0 else (1.0 + r) / (1.0 - r)
    if highest is not None:
        out["degree_highest"] = highest
    if one_of(CALC_ID, v, ("conversion", "wanted_degree")) == "conversion":
        p = v["conversion"]
        degree = (1.0 + r) / (1.0 + r - 2.0 * r * p)
    else:
        degree = v["wanted_degree"]
        if highest is not None and degree > highest:
            raise scope_error(
                CALC_ID, "the ratio of the groups does not allow this chain length.", "Balance the groups better."
            )
        p = (1.0 + r) * (1.0 - 1.0 / degree) / (2.0 * r)
    out |= {"degree": degree, "conversion_result": p}
    if v["unit_mass"] is not None:
        out["number_mass"] = degree * v["unit_mass"] + v["end_mass"]
    if highest is None:
        out |= {"mass_degree": (1.0 + p) / (1.0 - p), "dispersity": 1.0 + p}
        if v["unit_mass"] is not None:
            out["mass_mass"] = out["mass_degree"] * v["unit_mass"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Step-growth polymerization: chain length from conversion and stoichiometry",
        version="1.0.0",
        summary=(
            "Mean degree of polymerization, molar masses and dispersity of a polycondensation or polyaddition "
            "from the conversion and the balance of the end groups, or the conversion needed for a wanted chain "
            "length."
        ),
        keywords=(
            "Carothers equation",
            "step-growth polymerization",
            "polycondensation",
            "degree of polymerization",
            "stoichiometric imbalance",
            "end capping",
            "dispersity",
            "卡罗瑟斯方程",
            "逐步聚合",
            "缩聚",
            "聚合度",
            "官能团配比",
            "分子量分布",
            "封端剂",
        ),
        inputs=(
            Param(
                "conversion",
                "Conversion of the end groups in short supply. Give this or the wanted degree of polymerization.",
                unit="1",
                symbol="p_c",
                hard_min=0.0,
                hard_max=0.999999,
                required=False,
            ),
            Param(
                "wanted_degree",
                "Wanted number average degree of polymerization, counted in monomer units.",
                unit="1",
                symbol="X_w",
                hard_min=1.0,
                required=False,
            ),
            Param(
                "ratio",
                "End groups in short supply over the other end groups, for two monomers with two groups each.",
                unit="1",
                symbol="r_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default_reason="equal amounts, or by the end capper",
            ),
            nonnegative(
                "end_capper",
                "Moles of a compound with one group per mole of the monomer that carries the opposite group, both monomers in equal moles.",
                "1",
                "n_c",
                required=False,
            ),
            positive(
                "unit_mass",
                "Mean molar mass of a monomer unit in the chain; for two monomers half the mass of the repeat unit.",
                "g/mol",
                "M_0",
                required=False,
            ),
            nonnegative(
                "end_mass",
                "Molar mass of the two ends of a chain, for example 18 for water.",
                "g/mol",
                "M_e",
                required=False,
                default=0.0,
                default_reason="neglected",
            ),
        ),
        outputs=(
            Output("degree", "Number average degree of polymerization.", "1", "X_n"),
            Output("conversion_result", "Conversion of the end groups in short supply.", "1", "p"),
            Output(
                "degree_highest", "Degree of polymerization at complete conversion, for unequal amounts.", "1", "X_m"
            ),
            Output("ratio_used", "Ratio of the end groups.", "1", "r"),
            Output("number_mass", "Number average molar mass.", "g/mol", "M_n"),
            Output("mass_degree", "Mass average degree of polymerization, for equal amounts.", "1", "X_g"),
            Output("dispersity", "Mass average over number average, for equal amounts.", "1", "D_M"),
            Output("mass_mass", "Mass average molar mass without the ends, for equal amounts.", "g/mol", "M_w"),
        ),
        formulas=(
            "r = r_e, or 1/(1 + n_c)",
            "X_n = (1 + r)/(1 + r − 2·r·p), X_m = (1 + r)/(1 − r)",
            "M_n = X_n·M_0 + M_e",
            "For r = 1: X_g = (1 + p)/(1 − p), D_M = 1 + p, M_w = X_g·M_0",
        ),
        assumptions=(
            (
                "All groups of a kind react alike, whatever the length of their chain. Every molecule has two groups, "
                "apart from the end capper. No rings form."
            ),
            (
                "A molecule of the end capper counts double in the ratio of the groups: it uses up a group and leaves "
                "a dead end."
            ),
        ),
        limitations=(
            (
                "Monomers with three or more groups form a gel at a certain conversion; this calculation does not "
                "hold for them."
            ),
            "Side reactions and loss of a volatile monomer shift the ratio.",
            (
                "The balance at equilibrium can limit the conversion of a polycondensation unless the by-product is "
                "taken away."
            ),
        ),
        sources=(
            STEP_LECTURE,
            own(
                "Count of the molecules and of the groups",
                "Every reaction of two groups takes away one molecule; the distribution for equal amounts follows from the chance p that a group has reacted.",
            ),
        ),
        related=(
            "mechanical/U-1001",
            "mechanical/U-9009",
        ),
        formula=_formula,
    )
)
