"""mechanical/L-8107 — basic combination for seismic checks, GB 55002-2021 4.3.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_seismic_sources import gb55002

CALC_ID = "mechanical/L-8107"

# case -> (γEh, γEv)
CASES = {
    "horizontal_only": (1.4, 0.0),
    "vertical_only": (0.0, 1.4),
    "horizontal_dominant": (1.4, 0.5),
    "vertical_dominant": (0.5, 1.4),
}
GAMMA_G = {"unfavourable": 1.3, "favourable": 1.0}
WIND = {"ordinary": 0.0, "wind_controlled": 0.2}
GAMMA_W = 1.5

SOURCE = gb55002(
    "4.3.2, expression (4.3.2), Tables 4.3.2-1 and 4.3.2-2",
    "S = γG S_GE + γEh S_Ehk + γEv S_Evk + Σ γDi S_Dik + Σ ψi γi S_ik; γG not less than 1.3 when unfavourable and "
    "not more than 1.0 when favourable; γEh, γEv not less than 1.4, 0 (horizontal only), 0, 1.4 (vertical only), "
    "1.4, 0.5 (horizontal dominant), 0.5, 1.4 (vertical dominant); γi of other variable loads not less than 1.5; "
    "ψw 0 for ordinary buildings and 0.2 where wind controls.",
)


def _formula(v, ctx):
    geh, gev = CASES[v["combination_case"]]
    gg = GAMMA_G[v["gravity_effect"]]
    psi = WIND[v["building_type"]]
    sev = v["vertical_effect"] or 0.0
    if gev > 0.0 and v["vertical_effect"] is None:
        ctx.warn("no_vertical_effect", "The case includes vertical seismic action but no vertical effect was given; "
                 "it was taken as 0.")  # fmt: skip
    wind = v["wind_effect"] or 0.0
    s = gg * v["gravity_effect_value"] + geh * v["horizontal_effect"] + gev * sev + psi * GAMMA_W * wind
    return {"design_effect": s, "gravity_factor": gg, "horizontal_factor": geh, "vertical_factor": gev,
            "wind_combination_factor": psi}  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Basic combination of seismic and other effects (GB 55002)",
        version="1.0.0",
        summary=(
            "Design value of a member effect for the seismic check, S = γG S_GE + γEh S_Ehk + γEv S_Evk + ψw γw "
            "S_wk, with the partial factors of GB 55002-2021 Tables 4.3.2-1 and 4.3.2-2 (γG 1.3 or 1.0, γEh and "
            "γEv by the four action cases, ψw 0 or 0.2 with γw = 1.5). Effects of one kind (moment, axial or "
            "shear force) in any consistent unit."
        ),
        keywords=(
            "GB 55002",
            "GB 50011",
            "seismic load combination",
            "earthquake combination",
            "partial factor earthquake",
            "gamma Eh",
            "地震作用效应基本组合",
            "地震组合",
            "地震作用分项系数",
            "γEh",
            "γEv",
            "重力荷载分项系数",
            "抗震",
        ),
        inputs=(
            Param(
                "gravity_effect_value",
                "Effect of the gravity representative value S_GE (with the suspended weight of cranes).",
                symbol="S_GE",
            ),  # fmt: skip
            Param(
                "horizontal_effect",
                "Effect of the characteristic horizontal seismic action, with the sign that governs.",
                symbol="S_Ehk",
            ),  # fmt: skip
            Param(
                "vertical_effect",
                "Effect of the characteristic vertical seismic action.",
                symbol="S_Evk",
                required=False,
            ),  # fmt: skip
            Param("wind_effect", "Effect of the characteristic wind load.", symbol="S_wk", required=False),
            Param(
                "combination_case",
                "horizontal_only, vertical_only, horizontal_dominant or vertical_dominant.",
                kind="choice",
                choices=tuple(CASES),
                default="horizontal_only",
                default_reason="most members are checked for horizontal seismic action only",
            ),  # fmt: skip
            Param(
                "gravity_effect",
                "Whether the gravity effect is unfavourable (γG = 1.3) or favourable (1.0) for the resistance.",
                kind="choice",
                choices=tuple(GAMMA_G),
                default="unfavourable",
                default_reason="the usual case",
            ),  # fmt: skip
            Param(
                "building_type",
                "ordinary (ψw = 0) or wind_controlled (ψw = 0.2, tall buildings where wind governs).",
                kind="choice",
                choices=tuple(WIND),
                default="ordinary",
                default_reason="wind is not combined with earthquake in ordinary buildings",
            ),  # fmt: skip
        ),
        outputs=(
            Output("design_effect", "Design value of the effect for the seismic check.", "1", "S"),
            Output("gravity_factor", "Gravity load partial factor.", "1", "γ_G", intermediate=True),
            Output("horizontal_factor", "Horizontal seismic partial factor.", "1", "γ_Eh", intermediate=True),
            Output("vertical_factor", "Vertical seismic partial factor.", "1", "γ_Ev", intermediate=True),
            Output("wind_combination_factor", "Combination factor of wind.", "1", "ψ_w", intermediate=True),
        ),
        formulas=(
            "S = γ_G S_GE + γ_Eh S_Ehk + γ_Ev S_Evk + ψ_w γ_w S_wk",
            "γ_G = 1.3 (unfavourable), 1.0 (favourable); γ_w = 1.5",
            "(γ_Eh, γ_Ev) = (1.4, 0), (0, 1.4), (1.4, 0.5), (0.5, 1.4)",
            "ψ_w = 0 (ordinary), 0.2 (wind controls)",
        ),
        assumptions=(
            "Effects of the same kind and sign convention; the user picks the sign of S_Ehk that governs.",
            "Prestress, earth and water pressure terms (γD) are not included.",
        ),
        limitations=(
            "Effects are combined after any conceptual-design adjustments the material codes require (strong "
            "column, shear amplification); those are not applied here.",
            "Divide the resistance by γRE of mechanical/L-8108 for the check S ≤ R/γRE.",
        ),
        sources=(SOURCE,),
        related=("mechanical/L-8108", "mechanical/L-8106", "mechanical/L-8101"),
        formula=_formula,
    )
)
