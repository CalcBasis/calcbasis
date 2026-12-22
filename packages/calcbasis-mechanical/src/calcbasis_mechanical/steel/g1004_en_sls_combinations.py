"""mechanical/G-1004 — serviceability combinations of load effects, EN 1990 6.5.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Source, register

from ._en1990 import CODE_TEXT, PERMANENT, VARIABLE, combine, leading_code, variables

CALC_ID = "mechanical/G-1004"
# combination -> index of ψ for the leading and for the other variable actions; None is the characteristic value
KINDS = {"characteristic": (None, 0), "frequent": (1, 2), "quasi_permanent": (2, 2)}

EN_1990 = Source(
    title="EN 1990:2002+A1:2005, Eurocode — Basis of structural design",
    publisher="CEN",
    license_status="method_cited",
    section="6.5.3, expressions (6.14b), (6.15b), (6.16b); table A1.1; A1.4.1",
    note="Characteristic, frequent and quasi-permanent combinations and recommended ψ factors for buildings, read from the "
    "page images of a public PDF copy on 2026-12-22. Method cited; text not reproduced.",
)
EN_1991 = Source(
    title="EN 1991-1-1:2002, Eurocode 1 — Densities, self-weight, imposed loads for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="3.3.2(1)",
    note="Imposed load on a category H roof need not act together with snow or wind.",
)


def _formula(v, ctx):
    dead = v["permanent_effect"] + (v["second_permanent_effect"] or 0.0)
    actions = variables(v, CALC_ID)
    leaders = [a[0] for a in actions] or ["none"]
    out = {}
    for kind, (lead, other) in KINDS.items():
        for sign, name in ((1.0, "maximum"), (-1.0, "minimum")):
            value, leader = max(
                ((combine(actions, leader, sign, lead, other), leader) for leader in leaders), key=lambda x: x[0]
            )
            out[f"{kind}_{name}"] = dead + sign * value
            if kind != "quasi_permanent":
                out[f"{kind}_{name}_leading_action"] = leading_code(actions, leader, sign)
    if not actions:
        ctx.warn("permanent_only", "No variable load was given; only permanent loads are combined.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Eurocode SLS load combinations (EN 1990)",
        version="1.0.0",
        summary=(
            "Largest and smallest value of a deflection, stress or other effect in the characteristic, frequent and "
            "quasi-permanent combinations of EN 1990, trying every variable load as the leading one, with the ψ factors of "
            "table A1.1. Effects of one kind in any consistent unit."
        ),
        keywords=(
            "Eurocode serviceability combination",
            "characteristic frequent quasi-permanent combination",
            "SLS combination of actions EN 1990",
            "deflection load combination Eurocode",
            "欧标 正常使用极限状态 组合",
            "标准组合 频遇组合 准永久组合 EN 1990",
        ),
        inputs=(*PERMANENT, *VARIABLE),
        outputs=(
            Output("characteristic_maximum", "Characteristic combination, largest.", "1", "E_c1"),
            Output("characteristic_minimum", "Characteristic combination, smallest.", "1", "E_c2"),
            Output("frequent_maximum", "Frequent combination, largest.", "1", "E_f1"),
            Output("frequent_minimum", "Frequent combination, smallest.", "1", "E_f2"),
            Output("quasi_permanent_maximum", "Quasi-permanent combination, largest.", "1", "E_q1"),
            Output("quasi_permanent_minimum", "Quasi-permanent combination, smallest.", "1", "E_q2"),
            *(
                Output(f"{kind}_{name}_leading_action", f"Leading load: {CODE_TEXT}.", "1", symbol, intermediate=True)
                for kind, name, symbol in (
                    ("characteristic", "maximum", "L_c1"),
                    ("characteristic", "minimum", "L_c2"),
                    ("frequent", "maximum", "L_f1"),
                    ("frequent", "minimum", "L_f2"),
                )
            ),
        ),
        formulas=(
            "(6.14b): ΣG + Q_1 + Σψ_0i·Q_i",
            "(6.15b): ΣG + ψ_11·Q_1 + Σψ_2i·Q_i",
            "(6.16b): ΣG + Σψ_2i·Q_i",
        ),
        assumptions=(
            "Effects are linear in the loads, so they can be added; a relieving variable load is left out.",
            "All partial factors are 1. The characteristic combination is meant for irreversible limit states, the frequent one "
            "for reversible ones and the quasi-permanent one for long-term effects and appearance.",
            "Imposed load on a category H roof does not act together with snow or wind.",
        ),
        limitations=(
            "The ψ factors are the recommended ones; a National Annex can set others.",
            "Prestress, imposed deformations, creep and shrinkage are not covered.",
        ),
        sources=(EN_1990, EN_1991),
        related=("mechanical/G-1003", "mechanical/L-1008", "mechanical/G-8003"),
        formula=_formula,
    )
)
