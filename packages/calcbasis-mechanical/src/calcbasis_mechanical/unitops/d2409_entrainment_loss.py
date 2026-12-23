"""mechanical/D-2409 — product lost with droplets in the vapour of an evaporator."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, one_of, positive, share

CALC_ID = "mechanical/D-2409"


def _formula(v, ctx):
    vapor, x = v["vapor_flow"], v["liquor_fraction"]
    if one_of(CALC_ID, v, ("entrainment", "condensate_solids")) == "entrainment":
        carried = v["entrainment"]
        solids = x * carried / (1.0 + carried)
    else:
        solids = v["condensate_solids"]
        if solids >= x:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the condensate cannot hold more solids than the liquor.",
                hint="Give the solids of the condensate as a mass fraction: 50 mg/kg is 0.00005.",
            )
        carried = solids / (x - solids)
    lost = vapor * carried * x
    out = {
        "entrained_share": carried,
        "entrained_liquor": vapor * carried,
        "solids_lost": lost,
        "yearly_loss": lost * v["hours_per_year"] / 1000.0,
        "solids_in_condensate": solids * 1e6,
    }
    if solids > 0.0:
        out["decontamination_factor"] = x / solids
    if v["separator_efficiency"] is not None:
        left = carried * (1.0 - v["separator_efficiency"])
        out["solids_after_separator"] = x * left / (1.0 + left) * 1e6
        out["yearly_recovery"] = out["yearly_loss"] * v["separator_efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Product loss by entrainment in an evaporator",
        version="1.0.0",
        summary=(
            "Solids that leave an evaporator with droplets in the vapour, from the entrained share or from the "
            "solids found in the condensate, per year and as purity of the condensate, with the effect of a "
            "separator."
        ),
        keywords=(
            "entrainment evaporator",
            "droplet carryover",
            "condensate purity",
            "decontamination factor",
            "product loss",
            "demister gain",
            "雾沫夹带",
            "产品损失",
            "二次蒸汽纯度",
            "冷凝水含盐",
            "除沫器",
        ),
        inputs=(
            positive("vapor_flow", "Vapour without droplets.", "kg/h", "V"),
            share("liquor_fraction", "Mass fraction of solids in the boiling liquor.", "x_L"),
            Param(
                "entrainment",
                "Liquor carried with the vapour, kg per kg of vapour. Give this or the solids of the condensate.",
                unit="1",
                symbol="e",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            share(
                "condensate_solids",
                "Mass fraction of solids measured in the condensate; 50 mg/kg is 0.00005.",
                "x_c",
                required=False,
            ),
            share(
                "separator_efficiency", "Share of the droplets that a new separator holds back.", "η_s", required=False
            ),
            positive(
                "hours_per_year",
                "Operating hours per year.",
                "hour",
                "H_y",
                required=False,
                default=8000.0,
                default_reason="a plant that runs all year",
            ),
        ),
        outputs=(
            Output("solids_lost", "Solids lost with the vapour.", "kg/h", "m_l"),
            Output("yearly_loss", "Solids lost per year, in tonnes.", "tonne", "M_y"),
            Output("solids_in_condensate", "Solids in the condensate, mg per kg.", "1", "x_p"),
            Output("entrained_share", "Liquor per kg of vapour.", "1", "e_r"),
            Output("entrained_liquor", "Liquor carried along.", "kg/h", "m_e"),
            Output("decontamination_factor", "Solids of the liquor over those of the condensate.", "1", "F_d"),
            Output("solids_after_separator", "Solids in the condensate behind the separator, mg per kg.", "1", "x_s"),
            Output("yearly_recovery", "Solids the separator saves per year, in tonnes.", "tonne", "M_r"),
        ),
        formulas=(
            "x_c = x_L·e/(1 + e), or e = x_c/(x_L − x_c)",
            "m_e = V·e, m_l = m_e·x_L",
            "M_y = m_l·H_y/1000, x_p = 10⁶·x_c, F_d = x_L/x_c",
            "x_s = 10⁶·x_L·e·(1 − η_s)/[1 + e·(1 − η_s)]",
            "M_r = η_s·M_y",
        ),
        assumptions=(("The droplets have the composition of the liquor, and the solids themselves are not volatile."),),
        limitations=(
            ("Foam and sudden boiling carry far more over than steady operation: measure over a longer time."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-2001",
            "mechanical/D-2106",
        ),
        formula=_formula,
    )
)
