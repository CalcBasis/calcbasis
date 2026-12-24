"""mechanical/A-9102 — tension, compression and bending of aluminium sheeting (EN 1999-1-4)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, GAMMA_1, PROOF, bad, choice, load, need, passes, positive
from ._sheet_shell import SHEET_NOTE, en1999_4

CALC_ID = "mechanical/A-9102"


def _formula(v, ctx):
    proof, factor = v["proof_strength"], v["gamma_m1"]
    out, uses = {}, []
    gross, modulus = v["gross_area"], v["elastic_modulus"]
    if gross is None and modulus is None:
        raise bad("Neither an area nor a section modulus is given.", "Enter gross_area, elastic_modulus or both.")
    if gross is not None:
        pull = gross * proof / factor / 1.0e3
        if v["net_resistance"] is not None:
            pull = min(pull, v["net_resistance"])
        area = min(gross, v["effective_area"] or gross)
        out["tension_resistance"], out["compression_resistance"] = pull, area * proof / factor / 1.0e3
        uses += [v["tension"] / pull, v["compression"] / out["compression_resistance"]]
    elif v["tension"] or v["compression"]:
        raise bad("An axial force needs the area.", "Enter gross_area.")
    if modulus is not None:
        effective = min(modulus, v["effective_modulus"] or modulus)
        used = effective
        if v["plastic_reserve"] == "yes" and effective >= modulus * (1.0 - EPS):
            plastic, share = (
                need(v, "plastic_modulus", "The plastic reserve"),
                need(v, "slenderness_share", "The plastic reserve"),
            )
            if plastic < modulus * (1.0 - EPS):
                raise bad("The plastic modulus is below the elastic one.", "Check the two section moduli.")
            used = min(plastic, modulus + (plastic - modulus) * 4.0 * max(0.0, 1.0 - share))
            ctx.warn(
                "web_slope",
                "Check the condition on the slope of the webs in 6.1.4.1(2) before using the plastic reserve.",
            )
        out["used_modulus"] = used
        out["moment_resistance"] = used * proof / factor / 1.0e6
        uses.append(v["moment"] / out["moment_resistance"])
    elif v["moment"]:
        raise bad("A moment needs the section modulus.", "Enter elastic_modulus.")
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The sheeting")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tension, compression and bending of aluminium sheeting (EN 1999-1-4)",
        version="1.0.0",
        summary=(
            "Resistance of the cross-section of cold-formed aluminium sheeting to axial force and bending "
            "by Eurocode 9 part 1-4, from the full and effective section values."
        ),
        keywords=(
            "aluminium sheeting moment resistance",
            "trapezoidal aluminum sheet section strength",
            "Mc,Rd EN 1999-1-4 6.1.4",
            "欧标 铝压型板 受弯承载力",
            "EN 1999-1-4 薄板 受压 受拉 截面",
        ),
        inputs=(
            PROOF,
            GAMMA_1,
            positive("gross_area", "Full area of the cross-section.", "mm**2", "A_g", required=False),
            positive(
                "effective_area",
                "Effective area under even compression, if parts buckle (A-9101).",
                "mm**2",
                "A_eff",
                required=False,
            ),
            positive(
                "net_resistance",
                "Resistance of the net section at the fasteners, if known.",
                "kN",
                "F_net,Rd",
                required=False,
            ),
            positive(
                "elastic_modulus",
                "Elastic section modulus of the full section, for the edge in compression.",
                "mm**3",
                "W_el",
                required=False,
            ),
            positive(
                "effective_modulus",
                "Section modulus of the effective section, if parts buckle.",
                "mm**3",
                "W_eff",
                required=False,
            ),
            choice(
                "plastic_reserve",
                "yes to count part of the plastic reserve of a section without local buckling.",
                "no",
                "yes",
                default="no",
                default_reason="Safe; the condition on the web slope must be met first.",
            ),
            positive("plastic_modulus", "Plastic section modulus.", "mm**3", "W_pl", required=False),
            positive(
                "slenderness_share",
                ("Largest slenderness of the parts over its elastic limit: 0.517 for flat parts, 0.25 for stiffeners."),
                "1",
                "λ/λ_el",
                required=False,
            ),
            load("tension", "Design tension force.", "kN", "N_t,Ed", default=0.0, default_reason="No tension."),
            load(
                "compression",
                "Design compression force.",
                "kN",
                "N_c,Ed",
                default=0.0,
                default_reason="No compression.",
            ),
            load("moment", "Design moment.", "kN*m", "M_Ed", default=0.0, default_reason="No moment."),
        ),
        outputs=(
            Output("moment_resistance", "Moment resistance.", "kN*m", "M_c,Rd"),
            Output("tension_resistance", "Tension resistance.", "kN", "N_t,Rd"),
            Output("compression_resistance", "Compression resistance.", "kN", "N_c,Rd"),
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("used_modulus", "Section modulus used.", "mm**3", "W", intermediate=True),
        ),
        formulas=(
            "N_t,Rd = A_g·f_o/γ_M1 ≤ F_net,Rd",
            "N_c,Rd = A_eff·f_o/γ_M1",
            "M_c,Rd = W_eff·f_o/γ_M1",
            "M_c,Rd = f_o·(W_el + (W_pl − W_el)·4·(1 − λ/λ_el))/γ_M1 ≤ W_pl·f_o/γ_M1",
            "U = largest of N_t,Ed/N_t,Rd, N_c,Ed/N_c,Rd and M_Ed/M_c,Rd",
        ),
        assumptions=(
            "All section values and loads refer to the same width of sheeting.",
            "Forces acting together are checked in mechanical/A-9105.",
        ),
        limitations=(
            SHEET_NOTE,
            "Buckling of a sheet over its length under compression is not included.",
            "The gain from yielding on the tension side only (6.1.4.2) is not included.",
        ),
        sources=(en1999_4("6.1.2 to 6.1.4", "Resistance of cross-sections."),),
        related=(
            "mechanical/A-9101",
            "mechanical/A-9105",
            "mechanical/A-9002",
            "mechanical/A-9103",
        ),
        formula=_formula,
    )
)
