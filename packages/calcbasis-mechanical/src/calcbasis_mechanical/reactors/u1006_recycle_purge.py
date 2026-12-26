"""mechanical/U-1006 — reactor with recycle and purge."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MOLE_BALANCE, one_of, positive

CALC_ID = "mechanical/U-1006"


def _formula(v, ctx):
    f, y, x = v["fresh_feed"], v["inert_fraction"], v["single_pass_conversion"]
    if y >= 1.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the fresh feed holds no reactants.", hint="Lower inert_fraction.")
    if one_of(CALC_ID, v, ("purge_share", "inert_limit")) == "purge_share":
        purge = v["purge_share"]
    else:
        top = v["inert_limit"]
        if top >= 1.0 or top < y or y == 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: inert_limit must lie between the inert share of the fresh feed, {y:.4g}, and 1.",
                hint="Without inert gas in the feed give purge_share.",
            )
        purge = min(1.0, y * x / ((1.0 - y) * top / (1.0 - top) - y * (1.0 - x)))
    back = 1.0 - purge
    reactants = f * (1.0 - y) / (1.0 - back * (1.0 - x))
    inert = f * y / purge
    behind = reactants * (1.0 - x) + inert
    inlet = reactants + inert
    out = {
        "overall_conversion": x * reactants / (f * (1.0 - y)),
        "purge_share_result": purge,
        "purge_flow": purge * behind,
        "recycle_flow": back * behind,
        "reactor_feed": inlet,
        "recycle_ratio": back * behind / f,
        "inert_reactor": inert / inlet,
        "reactants_lost": purge * reactants * (1.0 - x),
    }
    if behind > 0.0:
        out["inert_purge"] = inert / behind
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reactor loop with recycle and purge",
        version="1.0.0",
        summary=(
            "Overall conversion, recycle flow, purge and inert gas in a loop where the unconverted feed goes back "
            "to the reactor. From the share of the purge, or the purge needed to keep the inert gas below a "
            "limit."
        ),
        keywords=(
            "recycle and purge balance",
            "synthesis loop purge",
            "overall conversion recycle",
            "inert gas accumulation",
            "recycle ratio reactor",
            "循环与排放",
            "弛放气",
            "惰性气体累积",
            "总转化率",
            "循环比",
            "合成回路",
        ),
        inputs=(
            positive("fresh_feed", "Fresh feed, reactants and inert gas together.", "kmol/h", "F"),
            Param(
                "inert_fraction",
                "Mole fraction of the inert part in the fresh feed.",
                unit="1",
                symbol="y_F",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "single_pass_conversion",
                "Conversion of the reactants in one pass.",
                unit="1",
                symbol="X_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "purge_share",
                "Share of the gas behind the separator that is purged. Give this or the limit of the inert part.",
                unit="1",
                symbol="x_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "inert_limit",
                "Highest mole fraction of the inert part at the reactor inlet.",
                unit="1",
                symbol="y_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("overall_conversion", "Conversion of the reactants in the whole loop.", "1", "X_o"),
            Output("purge_share_result", "Share of the gas behind the separator that is purged.", "1", "x_p"),
            Output("purge_flow", "Purge.", "kmol/h", "P_g"),
            Output("recycle_flow", "Recycle.", "kmol/h", "R_f"),
            Output("reactor_feed", "Flow into the reactor.", "kmol/h", "F_r"),
            Output("recycle_ratio", "Recycle over fresh feed.", "1", "R_r"),
            Output("inert_reactor", "Mole fraction of the inert part at the reactor inlet.", "1", "y_R"),
            Output("inert_purge", "Mole fraction of the inert part in the purge.", "1", "y_P"),
            Output("reactants_lost", "Reactants lost with the purge.", "kmol/h", "L_r"),
        ),
        formulas=(
            "N = F·(1 − y_F)/[1 − (1 − x_p)·(1 − X_s)], I = F·y_F/x_p",
            "F_r = N + I, y_R = I/F_r",
            "P_g = x_p·[N·(1 − X_s) + I], R_f = P_g·(1 − x_p)/x_p, R_r = R_f/F",
            "L_r = x_p·N·(1 − X_s), y_P = I/[N·(1 − X_s) + I]",
            "X_o = X_s·N/[F·(1 − y_F)]",
            "x_p = y_F·X_s/[(1 − y_F)·y_L/(1 − y_L) − y_F·(1 − X_s)] for y_R = y_L",
        ),
        assumptions=(
            (
                "The separator takes out all of the product and nothing else. Reactants are fed in the ratio in which "
                "they react, so they count as one."
            ),
            "Steady state.",
        ),
        limitations=(
            "Inert gas dissolved in the liquid product leaves as well, so real loops need less purge.",
            "A reactant in excess gathers in the loop like an inert gas; count its excess as inert.",
        ),
        sources=(MOLE_BALANCE,),
        related=(
            "mechanical/U-1001",
            "mechanical/U-1007",
        ),
        formula=_formula,
    )
)
