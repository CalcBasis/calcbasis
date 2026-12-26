"""mechanical/J-6003 — effective length and slenderness of a timber column (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005

CALC_ID = "mechanical/J-6003"


_LENGTH = {  # Table 5.1.5
    "fixed_fixed": 0.65,
    "fixed_pinned": 0.8,
    "pinned_pinned": 1.0,
    "fixed_guided": 1.2,
    "fixed_free": 2.1,
    "pinned_guided": 2.4,
}
_LIMIT = {"main": 120.0, "other": 150.0, "bracing": 200.0}  # Table 4.3.17


def _formula(v, ctx):
    factor, limit = _LENGTH[v["ends"]], _LIMIT[v["member"]]
    radius = v["size"] / (4.0 if v["section"] == "circle" else math.sqrt(12.0))
    slenderness = 1000.0 * factor * v["length"] / radius
    if slenderness > limit * (1.0 + 1e-9):
        ctx.warn("too_slender", "The slenderness is above the limit of Table 4.3.17.")
    return {
        "utilization": slenderness / limit,
        "effective_length": factor * v["length"],
        "length_factor": factor,
        "slenderness": slenderness,
        "slenderness_limit": limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective length and slenderness of a timber column (GB 50005)",
        version="1.0.0",
        summary="Effective length of a timber compression member from its end conditions, and its slenderness against the limit.",
        keywords=(
            "effective length",
            "slenderness limit",
            "end conditions",
            "计算长度",
            "长细比",
            "长度计算系数",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "length", "Actual length between supports.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "ends",
                "fixed_fixed, fixed_pinned, pinned_pinned: ends that cannot move sideways. fixed_guided: the top cannot turn but can move sideways. fixed_free: a mast. pinned_guided: pinned at the foot, the top can move but not turn.",
                kind="choice",
                choices=("fixed_fixed", "fixed_pinned", "pinned_pinned", "fixed_guided", "fixed_free", "pinned_guided"),
                required=False,
                default="pinned_pinned",
                default_reason="the usual assumption",
            ),
            Param(
                "section",
                "rectangle or circle.",
                kind="choice",
                choices=("rectangle", "circle"),
                required=False,
                default="rectangle",
                default_reason="a sawn or glued member",
            ),
            Param(
                "size",
                "Side of the rectangle in the direction of buckling, or diameter.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "member",
                "main: columns, chords, and the posts or struts at the supports of a truss. other. bracing.",
                kind="choice",
                choices=("main", "other", "bracing"),
                required=False,
                default="main",
                default_reason="a load-bearing column",
            ),
        ),
        outputs=(
            Output("utilization", "Slenderness over its limit.", "1", "U"),
            Output("effective_length", "Effective length.", "m", "l_0"),
            Output("length_factor", "Length factor.", "1", "k_l"),
            Output("slenderness", "Slenderness ratio.", "1", "λ"),
            Output("slenderness_limit", "Limit of the slenderness ratio.", "1", "λ_lim"),
        ),
        formulas=(
            "l_0 = k_l·l, λ = l_0/i ≤ λ_lim",
            "k_l = 0.65, 0.8, 1.0, 1.2, 2.1, 2.4 in the order of the choices",
            "i = h/√12 (rectangle), h/4 (circle)",
            "λ_lim = 120 (main), 150 (other), 200 (bracing)",
        ),
        assumptions=("The section is the same over the whole length.",),
        limitations=(
            GB_SCOPE,
            "Do each direction on its own: the length between held points and the side of the section differ.",
            "A joint in timber is rarely fixed; take an end as fixed only if the detail can carry the moment.",
        ),
        sources=(gb50005("5.1.5, 4.3.17, Tables 5.1.5 and 4.3.17", "Length factors and slenderness limits."),),
        related=(
            "mechanical/J-6002",
            "mechanical/J-6202",
        ),
        formula=_formula,
    )
)
