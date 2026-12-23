"""mechanical/A-1002 — deflection and sway limits of aluminium structures (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb50429 import GB_NOTE, bad, choice, gb50429, load, passes, positive

CALC_ID = "mechanical/A-1002"
DIVISOR = {"main_member": 250.0, "purlin": 200.0, "cladding": 180.0, "column_top": 300.0}


def _formula(v, ctx):
    kind = v["member"]
    if kind == "column_top" and (v["cantilever"] == "yes" or v["camber"] > 0.0):
        raise bad("The sway of a column top has no camber and no doubled length.", "Leave out cantilever and camber.")
    length = v["length"] * (2.0 if v["cantilever"] == "yes" else 1.0)
    limit = 1.0e3 * length / DIVISOR[kind]
    out = {"allowable_deflection": limit, "divisor": DIVISOR[kind], "reference_length": length}
    if v["deflection"] is not None:
        net = max(0.0, v["deflection"] - v["camber"])
        out |= {"net_deflection": net, "utilization": net / limit}
        if net > 0.0:
            out["actual_divisor"] = 1.0e3 * length / net
        passes(ctx, net / limit, "The deflection")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deflection and sway limits of aluminium structures (GB 50429)",
        version="1.0.0",
        summary=(
            "Allowable deflection of aluminium beams, purlins and cladding members and allowable sway of a frame "
            "column top by GB 50429-2007, with camber and cantilevers, and a check of a given deflection."
        ),
        keywords=(
            "aluminium beam deflection limit",
            "aluminum purlin L/200",
            "curtain wall member L/180",
            "column sway H/300 aluminium",
            "铝合金构件挠度容许值",
            "铝合金檩条 挠度",
            "铝合金框架 柱顶位移",
        ),
        inputs=(
            choice(
                "member",
                "Member of the main structure, purlin or diaphragm, cladding member or profiled sheet, or the top of a "
                "frame column under wind.",
                *DIVISOR,
            ),
            positive("length", "Span, or the height from the foundation to the column top.", "m", "l"),
            choice(
                "cantilever",
                "yes for a cantilever: twice its length counts.",
                "no",
                "yes",
                default="no",
                default_reason="Member held at both ends.",
            ),
            load(
                "deflection", "Calculated deflection or sway under the characteristic loads.", "mm", "v", required=False
            ),
            Param(
                "camber",
                "Camber built into the member; it is taken off the deflection.",
                unit="mm",
                symbol="v_0",
                hard_min=0.0,
                default=0.0,
                default_reason="Straight member.",
            ),
        ),
        outputs=(
            Output("allowable_deflection", "Allowable deflection or sway.", "mm", "v_lim"),
            Output("utilization", "Net deflection over the allowable one.", "1", "U"),
            Output("net_deflection", "Deflection without the camber.", "mm", "v_n"),
            Output("actual_divisor", "Reference length over the net deflection.", "1", "n_a"),
            Output("divisor", "Reference length over the allowable deflection.", "1", "n", intermediate=True),
            Output("reference_length", "Length that counts.", "m", "l_r", intermediate=True),
        ),
        formulas=(
            "v_lim = l_r/n, n = 250 main member, 200 purlin, 180 cladding, 300 column top",
            "l_r = l, or 2·l for a cantilever",
            "v_n = v − v_0, U = v_n/v_lim, n_a = l_r/v_n",
        ),
        assumptions=("Holes for bolts and rivets may be left out when the deflection is worked out.",),
        limitations=(
            GB_NOTE,
            "The limit for purlins and diaphragms counts under dead load.",
            "Aluminium is three times as flexible as steel, so the deflection often decides. Glass and sealants may "
            "need tighter limits.",
        ),
        sources=(gb50429("4.4.1 to 4.4.3, table 4.4.1", "Limits, length of cantilevers, sway under wind and camber."),),
        related=("mechanical/A-3001",),
        formula=_formula,
    )
)
