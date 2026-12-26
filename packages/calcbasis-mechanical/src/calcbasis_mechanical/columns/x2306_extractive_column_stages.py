"""mechanical/X-2306 — stages of an extractive column."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error, value_error
from ._moebius import stages_between
from ._stages import minimum_reflux

CALC_ID = "mechanical/X-2306"


PSEUDO = own(
    "Two components with the solvent left out",
    "Balances free of solvent; stages in closed form for a constant relative volatility.",
)


def _formula(v, ctx):
    a, r, q = v["relative_volatility"], v["reflux_ratio"], v["feed_quality"]
    z, top, bottom, feed = v["feed_fraction"], v["distillate_fraction"], v["bottoms_fraction"], v["feed"]
    if not bottom < z < top:
        raise value_error(CALC_ID, "the feed must lie between bottoms and distillate.", "Check the contents.")
    least = minimum_reflux(CALC_ID, a, z, top, q)
    if r <= least * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"the reflux must be above the least one, {least:.4g}.", "Raise it.")
    x = (z * (r + 1.0) - (1.0 - q) * top) / (r + q)
    y = (r * x + top) / (r + 1.0)
    if not bottom < x < top:
        raise scope_error(CALC_ID, "the operating lines do not cross between the products.", "Check the feed.")
    slope = (y - bottom) / (x - bottom)
    upper = stages_between(CALC_ID, a, r / (r + 1.0), top / (r + 1.0), top, x)
    lower = stages_between(CALC_ID, a, slope, bottom * (1.0 - slope), x, bottom)
    distillate = feed * (z - bottom) / (top - bottom)
    share = v["solvent_fraction"]
    solvent = r * distillate * share / (1.0 - share)
    residue = feed - distillate + solvent
    return {
        "solvent": solvent,
        "solvent_ratio": solvent / feed,
        "lower_solvent_fraction": solvent / (solvent + r * distillate + q * feed),
        "distillate": distillate,
        "bottoms": residue,
        "bottoms_solvent": solvent / residue,
        "minimum_reflux": least,
        "upper_stages": upper,
        "lower_stages": lower,
        "stages": upper + lower,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Extractive distillation: solvent flow and stages without counting the solvent",
        version="1.0.0",
        summary=(
            "Solvent that keeps a wanted content on the trays of an extractive column, the least reflux and the "
            "ideal stages, with the two components counted as if the solvent were not there."
        ),
        keywords=(
            "extractive distillation stages",
            "solvent to feed ratio extractive column",
            "pseudo-binary method",
            "entrainer flow",
            "萃取精馏 理论板数",
            "萃取精馏 溶剂比",
            "拟二元法",
            "溶剂用量 萃取精馏",
        ),
        inputs=(
            Param(
                "relative_volatility",
                "Relative volatility of the light component in the presence of the solvent, constant.",
                symbol="α_S",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            positive("feed", "Feed, free of solvent.", "kmol/h", "F"),
            inner_fraction("feed_fraction", "Light component in the feed.", "z_F"),
            inner_fraction("distillate_fraction", "Light component in the distillate, free of solvent.", "x_D"),
            inner_fraction("bottoms_fraction", "Light component in the bottoms, solvent not counted.", "x_W"),
            positive("reflux_ratio", "Reflux over distillate.", "1", "R", hard_max=1e5),
            Param(
                "feed_quality",
                "Liquid share of the feed.",
                symbol="q",
                default=1.0,
                default_reason="boiling liquid",
                hard_min=0.0,
                hard_max=1.0,
            ),
            inner_fraction(
                "solvent_fraction",
                "Mole fraction of solvent wanted in the liquid between solvent inlet and feed.",
                "x_S",
            ),
        ),
        outputs=(
            Output("solvent", "Solvent.", "kmol/h", "S"),
            Output("solvent_ratio", "Solvent over feed.", "1", "r_S"),
            Output("lower_solvent_fraction", "Mole fraction of solvent in the liquid below the feed.", "1", "x_L"),
            Output("distillate", "Distillate.", "kmol/h", "D"),
            Output("bottoms", "Bottoms with the solvent.", "kmol/h", "B"),
            Output("bottoms_solvent", "Mole fraction of solvent in the bottoms.", "1", "x_B"),
            Output("minimum_reflux", "Least reflux ratio.", "1", "R_m"),
            Output("upper_stages", "Ideal stages between solvent inlet and feed.", "1", "N_U"),
            Output("lower_stages", "Ideal stages below the feed, the reboiler included.", "1", "N_L"),
            Output("stages", "Ideal stages below the solvent inlet.", "1", "N"),
        ),
        formulas=(
            "D = F·(z_F − x_W)/(x_D − x_W)",
            "S = R·D·x_S/(1 − x_S), r_S = S/F",
            "x_L = S/(S + R·D + q·F)",
            "B = F − D + S, x_B = S/B",
            "R_m, N_U, N_L: least reflux and stages of mechanical/X-2003 with α_S",
            "N = N_U + N_L",
        ),
        assumptions=(
            "The solvent does not evaporate and stays in the liquid; it enters boiling.",
            "Without the solvent counted, the flows and the relative volatility are constant.",
            "No feed enters with the solvent.",
        ),
        limitations=(
            "Some stages above the solvent inlet are needed on top, to keep the solvent out of the distillate.",
            "α_S changes with the solvent content: take it at x_S and check it at x_L.",
            "More reflux thins the solvent: at constant S a higher reflux can make the separation worse.",
            "The column that recovers the solvent is not in here.",
        ),
        sources=(PSEUDO,),
        related=(
            "mechanical/X-2003",
            "mechanical/X-2013",
            "mechanical/X-2302",
            "mechanical/X-2307",
        ),
        formula=_formula,
    )
)
