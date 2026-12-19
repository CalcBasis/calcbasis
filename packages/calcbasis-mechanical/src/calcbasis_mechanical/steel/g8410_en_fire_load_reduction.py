"""mechanical/G-8410 — reduction factor η_fi for the design load level in fire, EN 1993-1-2 2.4.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8410"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN = Source(
    title="EN 1993-1-2:2005, Eurocode 3: Design of steel structures, Part 1-2: Structural fire design",
    publisher="CEN",
    license_status="method_cited",
    section="2.4.2 (2), (3), equations (2.4), (2.5), (2.5a), (2.5b) and NOTE 2",
    note="E_d,fi = η_fi·E_d. For combination (6.10) of EN 1990: η_fi = (G_k + ψ_fi·Q_k,1)/(γ_G·G_k + γ_Q,1·Q_k,1). "
    "For (6.10a) and (6.10b): the smaller of (G_k + ψ_fi·Q_k,1)/(γ_G·G_k + γ_Q,1·ψ_0,1·Q_k,1) and (G_k + "
    "ψ_fi·Q_k,1)/(ξ·γ_G·G_k + γ_Q,1·Q_k,1). ψ_fi is ψ_1,1 or ψ_2,1 (EN 1991-1-2). As a simplification η_fi = 0.65 "
    "is recommended, 0.7 for imposed load category E. Method cited; text not reproduced. Checked against the "
    "public copy on 2026-12-19.",
)


def _formula(v, ctx):
    g, q, psi_fi = v["permanent_load"], v["variable_load"], v["fire_combination_factor"]
    gg, gq = v["permanent_factor"], v["variable_factor"]
    top = g + psi_fi * q
    out = {}
    if v["combination"] == "6.10":
        eta = top / (gg * g + gq * q)
    else:
        missing = [n for n in ("combination_factor", "reduction_xi") if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: combination 6.10a/6.10b needs {', '.join(missing)}. No result is returned.",
                hint="Give ψ_0,1 for (2.5a) and ξ for (2.5b).",
            )
        eta_a = top / (gg * g + gq * v["combination_factor"] * q)
        eta_b = top / (v["reduction_xi"] * gg * g + gq * q)
        out["eta_6_10a"] = eta_a
        out["eta_6_10b"] = eta_b
        eta = min(eta_a, eta_b)
    out["eta_fi"] = eta
    out["load_ratio"] = q / g
    if v["design_effect"] is not None:
        out["fire_design_effect"] = eta * v["design_effect"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fire load level reduction factor η_fi and E_d,fi = η_fi·E_d (EN 1993-1-2 2.4.2)",
        version="1.0.0",
        summary=(
            "Reduction factor η_fi that turns a normal-temperature design effect into the design effect in fire, "
            "E_d,fi = η_fi·E_d, from the characteristic permanent and leading variable actions, for EN 1990 "
            "combination (6.10) or the smaller of (6.10a) and (6.10b), to EN 1993-1-2 2.4.2."
        ),
        keywords=(
            "eta fi",
            "fire load reduction factor",
            "EN 1993-1-2 2.4.2",
            "design effect in fire Ed,fi",
            "load level for the fire situation",
            "欧标",
            "火灾",
            "荷载水平折减系数",
            "火灾组合",
        ),
        inputs=(
            Param(
                "combination",
                "EN 1990 combination used at normal temperature: 6.10, or 6.10a_6.10b.",
                kind="choice",
                choices=("6.10", "6.10a_6.10b"),
            ),
            Param("permanent_load", "Characteristic permanent action G_k.", unit="kN", symbol="G_k", **_POS),
            Param(
                "variable_load",
                "Characteristic leading variable action Q_k,1.",
                unit="kN",
                symbol="Q_k,1",
                hard_min=0.0,
            ),
            Param(
                "fire_combination_factor",
                "ψ_fi: ψ_1,1 or ψ_2,1 as EN 1991-1-2 directs.",
                symbol="ψ_fi",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param("permanent_factor", "Partial factor γ_G for permanent actions.", symbol="γ_G", hard_min=1.0),
            Param(
                "variable_factor", "Partial factor γ_Q,1 for the leading variable action.", symbol="γ_Q,1", hard_min=1.0
            ),
            Param(
                "combination_factor",
                "ψ_0,1 for (2.5a); needed with 6.10a_6.10b.",
                symbol="ψ_0,1",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "reduction_xi",
                "ξ, reduction factor for unfavourable permanent actions in (6.10b); needed with 6.10a_6.10b.",
                symbol="ξ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "design_effect",
                "Normal-temperature design effect E_d (force; any member force in kN).",
                unit="kN",
                symbol="E_d",
                required=False,
            ),
        ),
        outputs=(
            Output("eta_fi", "η_fi.", "1", "η_fi"),
            Output("fire_design_effect", "E_d,fi = η_fi·E_d.", "kN", "E_d,fi"),
            Output("eta_6_10a", "η_fi from (2.5a).", "1", "η_fi,a"),
            Output("eta_6_10b", "η_fi from (2.5b).", "1", "η_fi,b"),
            Output("load_ratio", "Q_k,1/G_k.", "1", "Q_k,1/G_k"),
        ),
        formulas=(
            "E_d,fi = η_fi·E_d",
            "(6.10): η_fi = (G_k + ψ_fi·Q_k,1)/(γ_G·G_k + γ_Q,1·Q_k,1)",
            "(6.10a): η_fi = (G_k + ψ_fi·Q_k,1)/(γ_G·G_k + γ_Q,1·ψ_0,1·Q_k,1)",
            "(6.10b): η_fi = (G_k + ψ_fi·Q_k,1)/(ξ·γ_G·G_k + γ_Q,1·Q_k,1)",
            "6.10a/6.10b: η_fi = smaller of the two",
        ),
        assumptions=(
            "One permanent action and one leading variable action; accompanying variable actions are left out.",
            "Partial and combination factors are inputs: take them from EN 1990 and its National Annex.",
        ),
        limitations=(
            "The simplified recommended value η_fi = 0.65 (0.7 for imposed load category E) is not applied; compare "
            "it with the result if your National Annex allows it.",
            "E_d,fi = η_fi·E_d is the simplification of 2.4.2 (2); thermal effects of restrained expansion are not "
            "included.",
        ),
        sources=(EN,),
        related=("mechanical/G-8407", "mechanical/G-8405"),
        formula=_formula,
    )
)
