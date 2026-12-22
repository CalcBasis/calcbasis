"""mechanical/G-1003 — ultimate limit state combinations of load effects, EN 1990 6.4.3 and annex A1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._en1990 import CODE_TEXT, PERMANENT, VARIABLE, combine, leading_code, variables

CALC_ID = "mechanical/G-1003"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
# Tables A1.2(A), (B) and (C), recommended values: γ_G,sup, γ_G,inf, γ_Q
SETS = {"equilibrium_a": (1.10, 0.90, 1.50), "strength_b": (1.35, 1.00, 1.50), "geotechnical_c": (1.00, 1.00, 1.30)}
XI = 0.85  # table A1.2(B), note 2
FACTORS = ("permanent_factor_unfavourable", "permanent_factor_favourable", "variable_factor", "reduction_factor")

EN_1990 = Source(
    title="EN 1990:2002+A1:2005, Eurocode — Basis of structural design",
    publisher="CEN",
    license_status="method_cited",
    section="6.4.3.2 to 6.4.3.4, expressions (6.10) to (6.12b); tables A1.1, A1.2(A) to (C), A1.3",
    note="Combinations and recommended partial and ψ factors for buildings, read from the page images of a public PDF "
    "copy on 2026-12-22. Method cited; text not reproduced.",
)
EN_1991 = Source(
    title="EN 1991-1-1:2002, Eurocode 1 — Densities, self-weight, imposed loads for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="3.3.2(1)",
    note="Imposed load on a category H roof need not act together with snow or wind.",
)


def _persistent(v, permanent, actions, sign):
    """(effect, leading action, expression) of the worst persistent combination in the direction of sign."""
    sup, inf, gamma_q = SETS[v["factor_set"]]
    sup, inf = v[FACTORS[0]] or sup, inf if v[FACTORS[1]] is None else v[FACTORS[1]]
    gamma_q, xi = v[FACTORS[2]] or gamma_q, v[FACTORS[3]] or XI
    k = v["consequence_factor"]
    leaders = [a[0] for a in actions] or ["none"]

    def dead(factor):
        return sum(max(k * factor * sup * sign * g, inf * sign * g) for g in permanent)

    found = []
    for leader in leaders:
        if v["expression"] == "6.10":
            found.append((dead(1.0) + k * gamma_q * combine(actions, leader, sign, None, 0), leader, 1))
        else:
            found.append((dead(1.0) + k * gamma_q * combine(actions, leader, sign, 0, 0), leader, 2))
            found.append((dead(xi) + k * gamma_q * combine(actions, leader, sign, None, 0), leader, 3))
    return max(found, key=lambda x: x[0])


def _special(v, permanent, actions, sign):
    """Accidental (6.11b) and seismic (6.12b) combinations; all partial factors are 1."""
    dead = sign * sum(permanent)
    out = {}
    if v["accidental_effect"] is not None:
        lead = 1 if v["accidental_main_value"] == "frequent" else 2
        leaders = [a[0] for a in actions] or ["none"]
        moving = max(combine(actions, leader, sign, lead, 2) for leader in leaders)
        out["accidental"] = dead + sign * v["accidental_effect"] + moving
    if v["seismic_effect"] is not None:
        out["seismic"] = dead + abs(v["seismic_effect"]) + combine(actions, "none", sign, 2, 2)
    return out


def _formula(v, ctx):
    if v["expression"] == "6.10a_6.10b" and v["factor_set"] != "strength_b":
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: (6.10a) and (6.10b) are an alternative for strength with set B only. No result is returned.",
            hint="Choose expression 6.10 for sets A and C.",
        )
    permanent = [v["permanent_effect"]]
    if v["second_permanent_effect"] is not None:
        permanent.append(v["second_permanent_effect"])
    actions = variables(v, CALC_ID)
    out = {}
    for sign, name in ((1.0, "maximum"), (-1.0, "minimum")):
        value, leader, expression = _persistent(v, permanent, actions, sign)
        out[f"{name}_effect"] = sign * value + 0.0
        out[f"{name}_leading_action"] = leading_code(actions, leader, sign)
        out[f"{name}_expression"] = expression
        for case, other in _special(v, permanent, actions, sign).items():
            out[f"{case}_{name}"] = sign * other + 0.0
    if not actions:
        ctx.warn("permanent_only", "No variable load was given; only permanent loads are combined.")
    values = [v["permanent_effect"], out["maximum_effect"], out["minimum_effect"]]
    if min(values) < 0.0 < max(values):
        ctx.warn("sign_reversal", "The effect changes sign between combinations; check the member for both directions.")
    return out


def _factor(name, description, symbol, **extra):
    return Param(name, description + " Leave out for the recommended value.", symbol=symbol, required=False, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Eurocode ULS load combinations (EN 1990)",
        version="1.0.0",
        summary=(
            "Largest and smallest design value of a member effect at the ultimate limit state by EN 1990, expression 6.10 or "
            "the pair 6.10a and 6.10b, trying every variable load as the leading one, with the ψ factors of table A1.1 and "
            "optional accidental and seismic combinations. Effects of one kind in any consistent unit."
        ),
        keywords=(
            "Eurocode load combination",
            "EN 1990 6.10 6.10a 6.10b",
            "ULS combination of actions",
            "partial factors 1.35 1.5",
            "leading variable action",
            "STR EQU GEO combination",
            "accidental seismic combination Eurocode",
            "欧标 荷载组合",
            "承载能力极限状态 组合 EN 1990",
            "主导可变荷载 组合系数",
        ),
        inputs=(
            *PERMANENT,
            *VARIABLE,
            Param(
                "expression",
                "Expression 6.10, or the less favourable of 6.10a and 6.10b; the National Annex chooses.",
                kind="choice",
                choices=("6.10", "6.10a_6.10b"),
                default="6.10",
                default_reason="The more conservative one.",
            ),
            Param(
                "factor_set",
                "Set A for static equilibrium, B for strength, C for geotechnical checks.",
                kind="choice",
                choices=tuple(SETS),
                default="strength_b",
                default_reason="Strength of members.",
            ),
            Param(
                "consequence_factor",
                "Factor K_FI on unfavourable loads for the reliability class.",
                symbol="K_FI",
                default=1.0,
                default_reason="Class RC2.",
                **_POS,
            ),
            _factor(FACTORS[0], "Partial factor of unfavourable permanent loads.", "γ_Gsup", hard_min=1.0),
            _factor(FACTORS[1], "Partial factor of favourable permanent loads.", "γ_Ginf", hard_min=0.0, hard_max=1.0),
            _factor(FACTORS[2], "Partial factor of variable loads.", "γ_Q", hard_min=1.0),
            _factor(FACTORS[3], "Reduction factor of permanent loads in 6.10b.", "ξ", hard_max=1.0, **_POS),
            Param(
                "accidental_effect", "Design effect of an accidental load, with its sign.", symbol="A_d", required=False
            ),
            Param(
                "accidental_main_value",
                "Value of the main variable load with the accident; the National Annex chooses.",
                kind="choice",
                choices=("frequent", "quasi_permanent"),
                default="frequent",
                default_reason="The larger one.",
            ),
            Param(
                "seismic_effect",
                "Design effect of the earthquake, taken with both signs.",
                symbol="A_Ed",
                required=False,
            ),
        ),
        outputs=(
            Output("maximum_effect", "Largest design effect.", "1", "E_max"),
            Output("minimum_effect", "Smallest design effect.", "1", "E_min"),
            Output("accidental_maximum", "Largest effect in the accidental situation.", "1", "E_a1"),
            Output("accidental_minimum", "Smallest effect in the accidental situation.", "1", "E_a2"),
            Output("seismic_maximum", "Largest effect in the seismic situation.", "1", "E_e1"),
            Output("seismic_minimum", "Smallest effect in the seismic situation.", "1", "E_e2"),
            Output("maximum_leading_action", f"Leading load: {CODE_TEXT}.", "1", "L_1", intermediate=True),
            Output("minimum_leading_action", f"Leading load: {CODE_TEXT}.", "1", "L_2", intermediate=True),
            Output("maximum_expression", "1 for 6.10, 2 for 6.10a, 3 for 6.10b.", "1", "X_1", intermediate=True),
            Output("minimum_expression", "1 for 6.10, 2 for 6.10a, 3 for 6.10b.", "1", "X_2", intermediate=True),
        ),
        formulas=(
            "(6.10): Σγ_G·G + γ_Q·Q_1 + Σγ_Q·ψ_0i·Q_i",
            "(6.10a): Σγ_G·G + γ_Q·ψ_01·Q_1 + Σγ_Q·ψ_0i·Q_i",
            "(6.10b): Σξ·γ_G·G + γ_Q·Q_1 + Σγ_Q·ψ_0i·Q_i",
            "(6.11b): ΣG + A_d + ψ_11·Q_1 + Σψ_2i·Q_i",
            "(6.12b): ΣG + A_Ed + Σψ_2i·Q_i",
        ),
        assumptions=(
            "Effects are linear in the loads, so they can be added.",
            "A permanent load takes its unfavourable or favourable factor as a whole source; a relieving variable load is left out.",
            "Imposed load on a category H roof does not act together with snow or wind.",
        ),
        limitations=(
            "The recommended values are used unless factors are entered; National Annexes often change them.",
            "Prestress, imposed deformations, crane loads, fatigue and bridges are not covered.",
            "Set A has a separate rule when equilibrium depends on member strength; it is not applied here.",
        ),
        sources=(EN_1990, EN_1991),
        related=("mechanical/G-1004", "mechanical/L-1008", "mechanical/L-1002"),
        formula=_formula,
    )
)
