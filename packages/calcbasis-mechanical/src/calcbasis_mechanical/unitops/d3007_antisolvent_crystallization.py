"""mechanical/D-3007 — yield of crystallization with an antisolvent."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import DILUTION, one_of, positive, scope_error

CALC_ID = "mechanical/D-3007"


def _formula(v, ctx):
    solvent, start, ratio = v["solvent_mass"], v["solute_ratio"], v["antisolvent_ratio"]
    w = ratio / (1.0 + ratio)
    out = {}
    if one_of(CALC_ID, v, ("mixture_solubility", "solubility_exponent")) == "mixture_solubility":
        s = v["mixture_solubility"]
    else:
        pure, k = v["pure_solubility"], v["solubility_exponent"]
        if pure is None:
            raise scope_error(
                CALC_ID, "solubility_exponent needs pure_solubility.", "Give the solubility without antisolvent."
            )
        if start > pure * (1.0 + 1e-9):
            raise scope_error(
                CALC_ID, "the feed holds more than its solubility.", "Check solute_ratio against pure_solubility."
            )
        s = pure * math.exp(-k * w)
        if k > 1.0:
            left = pure * k * math.exp(1.0 - k)
            out = {"best_ratio": k - 1.0, "best_yield": max(1.0 - left / start, 0.0)}
    dissolved = s * (1.0 + ratio)
    if dissolved >= start:
        raise scope_error(
            CALC_ID,
            "the mixture still dissolves everything: the antisolvent dilutes more than it lowers the solubility.",
            "Change the amount of antisolvent or start from a more concentrated solution.",
        )
    if out and ratio > out["best_ratio"]:
        ctx.warn("too_much_antisolvent", "Less antisolvent would give a greater yield.")
    crystals = solvent * (start - dissolved)
    return {
        "crystal_mass": crystals,
        "yield": 1.0 - dissolved / start,
        "solute_left": solvent * dissolved,
        "antisolvent_mass": solvent * ratio,
        "antisolvent_share": w,
        "mixture_solubility_used": s,
        "supersaturation_ratio": start / dissolved,
        "antisolvent_per_crystals": ratio / (start - dissolved),
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Antisolvent crystallization yield",
        version="1.0.0",
        summary=(
            "Crystals that form when a second liquid that does not dissolve the product is added to its solution, "
            "with the amount of antisolvent that gives the greatest yield when the solubility falls "
            "exponentially."
        ),
        keywords=(
            "antisolvent crystallization",
            "drowning out",
            "salting out",
            "precipitation with ethanol",
            "solvent mixture solubility",
            "溶析结晶",
            "反溶剂结晶",
            "盐析",
            "醇析",
            "结晶收率",
        ),
        inputs=(
            positive("solvent_mass", "Solvent in the feed solution, without the solute.", "kg", "S"),
            positive("solute_ratio", "Solute in the feed, per kg of solvent.", "1", "X_0"),
            positive("antisolvent_ratio", "Antisolvent added, per kg of solvent.", "1", "R_a"),
            positive(
                "mixture_solubility",
                "Solubility in the final mixture, per kg of solvent and antisolvent together. Give this or the exponent.",
                "1",
                "s_m",
                required=False,
            ),
            positive(
                "pure_solubility", "Solubility without antisolvent, per kg of solvent.", "1", "s_0", required=False
            ),
            positive(
                "solubility_exponent",
                "Exponent k of the solubility s = s_0·exp(−k·w), w being the mass share of antisolvent.",
                "1",
                "k",
                required=False,
                hard_max=50.0,
            ),
        ),
        outputs=(
            Output("crystal_mass", "Crystals.", "kg", "C"),
            Output("yield", "Share of the solute that crystallizes.", "1", "y"),
            Output("solute_left", "Solute that stays dissolved.", "kg", "m_l"),
            Output("antisolvent_mass", "Antisolvent.", "kg", "A_s"),
            Output("antisolvent_share", "Mass share of the antisolvent in the solvents.", "1", "w_a"),
            Output("mixture_solubility_used", "Solubility in the mixture.", "1", "s_u"),
            Output("supersaturation_ratio", "Supersaturation right after an instant mixing.", "1", "S_r"),
            Output("antisolvent_per_crystals", "Antisolvent per kg of crystals.", "1", "R_c"),
            Output("best_ratio", "Antisolvent per kg of solvent for the greatest yield.", "1", "R_b"),
            Output("best_yield", "Greatest yield.", "1", "y_b"),
        ),
        formulas=(
            "w_a = R_a/(1 + R_a)",
            "s_u = s_m, or s_u = s_0·exp(−k·w_a)",
            "m_l = S·s_u·(1 + R_a), C = S·X_0 − m_l",
            "y = 1 − m_l/(S·X_0), S_r = X_0·S/m_l",
            "R_b = k − 1, y_b = 1 − s_0·k·exp(1 − k)/X_0",
            "A_s = R_a·S, R_c = A_s/C",
        ),
        assumptions=(
            ("The crystals hold neither solvent nor antisolvent."),
            ("The solution reaches equilibrium at the given temperature. Heat of mixing is not counted."),
        ),
        limitations=(
            (
                "Solubilities in mixtures often depart from the exponential law: use a measured value for the "
                "final mixture."
            ),
            ("A high supersaturation at the point of addition gives fine crystals. Add slowly and mix well."),
        ),
        sources=(DILUTION,),
        related=(
            "mechanical/D-3001",
            "mechanical/D-3006",
            "mechanical/D-3209",
        ),
        formula=_formula,
    )
)
