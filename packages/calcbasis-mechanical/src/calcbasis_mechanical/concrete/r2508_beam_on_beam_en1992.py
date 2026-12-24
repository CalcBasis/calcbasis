"""mechanical/R-2508 — Hanger links where a beam rests on a beam (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    SCOPE_EN,
    en1992,
)

CALC_ID = "mechanical/R-2508"


def _formula(v, ctx):
    high, low = v["main_height"], v["cross_height"]
    if low > high * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the carried beam is deeper than the beam that carries it.",
            hint="The rule and its figure are for h_1 not below h_2.",
        )
    strength = v["link_strength"] / 1.15
    needed = v["force"] * 1e3 / strength
    leg = math.pi * v["link_diameter"] ** 2 / 4.0
    count = max(math.ceil(needed / (v["legs"] * leg) * (1.0 - 1e-9)), 1)
    along, across = (
        min(high / 3.0, high / 2.0 - v["cross_width"] / 2.0),
        min(low / 3.0, low / 2.0 - v["main_width"] / 2.0),
    )
    along, across = max(along, 0.0), max(across, 0.0)
    result = {
        "needed_area": needed,
        "link_count": float(count),
        "main_zone": v["cross_width"] + 2.0 * along,
        "main_reach": along,
        "cross_reach": across,
        "count_area": count * v["legs"] * leg,
    }
    given = v["link_area"]
    if given is not None:
        result["utilization"] = 100.0 * needed / given
        if needed > given * (1.0 + 1e-9):
            ctx.warn("links_too_weak", "The given links cannot carry the support force. Add links near the crossing.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Hanger links where a beam rests on a beam (EN 1992-1-1)",
        version="1.0.0",
        summary="Links that hang the support force of a beam into the beam that carries it, and the zone around the crossing where they may stand, to EN 1992-1-1, 9.2.5.",
        keywords=(
            "indirect support",
            "beam supported by beam",
            "hanger reinforcement",
            "suspension links",
            "secondary beam",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "间接支承",
            "主次梁",
            "吊筋",
            "附加箍筋",
        ),
        inputs=(
            positive("force", "Design support force of the carried beam.", "kN", "F_Ed"),
            positive("main_height", "Height of the beam that carries.", "mm", "h_1"),
            positive("main_width", "Width of the beam that carries.", "mm", "b_1"),
            positive("cross_height", "Height of the carried beam.", "mm", "h_2"),
            positive("cross_width", "Width of the carried beam.", "mm", "b_2"),
            Param(
                "link_strength",
                "Characteristic yield strength of the links.",
                unit="MPa",
                symbol="f_ywk",
                default=500.0,
                default_reason="B500 bars",
                hard_min=250.0,
                hard_max=600.0,
            ),
            Param(
                "link_diameter",
                "Diameter of the links.",
                unit="mm",
                symbol="φ_w",
                default=10.0,
                default_reason="a common size",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "legs",
                "Legs of one link.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                default=2,
                default_reason="a closed link",
            ),
            positive("link_area", "Area of all given hanger links, for a check.", "mm**2", "A_g", False),
        ),
        outputs=(
            Output("needed_area", "Area of the hanger links.", "mm**2", "A_req"),
            Output("link_count", "Number of links of this size.", "1", "m"),
            Output("count_area", "Area of these links.", "mm**2", "A_m"),
            Output("main_zone", "Length along the carrying beam where these links may stand.", "mm", "l_1"),
            Output("main_reach", "How far this zone goes past each face of the carried beam.", "mm", "e_1"),
            Output(
                "cross_reach", "How far links may stand from the carrying beam, along the carried beam.", "mm", "e_2"
            ),
            Output("utilization", "Needed over given area.", "percent", "η"),
        ),
        formulas=(
            "A_req = F_Ed/f_ywd, f_ywd = f_ywk/1.15",
            "m = A_req/(n·π·φ_w²/4), rounded up",
            "e_1 = min(h_1/3, h_1/2 − b_2/2), l_1 = b_2 + 2·e_1",
            "e_2 = min(h_2/3, h_2/2 − b_1/2)",
        ),
        assumptions=(
            "The whole support force goes into the hanger links.",
            "The figure gives h/3 from the face and h/2 from the axis of the other beam. The smaller one counts. If it is below zero, the links stand within the crossing.",
        ),
        limitations=(
            SCOPE_EN,
            "These links come on top of the links for shear and torsion.",
            "The links must go around the main bars of the carrying beam.",
            "The main bars of the carried beam must lie above those of the carrying beam and need an anchorage, see mechanical/R-6401.",
            "This rule also holds for a slab that is not on top of the beam.",
        ),
        sources=(en1992("9.2.5, Figure 9.7", "Reinforcement at indirect supports."),),
        related=(
            "mechanical/R-2107",
            "mechanical/R-2503",
            "mechanical/R-2502",
        ),
        formula=_formula,
    )
)
