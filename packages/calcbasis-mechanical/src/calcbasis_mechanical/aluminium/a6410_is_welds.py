"""mechanical/A-6410 — butt and fillet welds (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, choice, load, need, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-6410"


def _formula(v, ctx):
    length = v["length"]
    out = {}
    if v["weld"] == "butt":
        if v["run_off_plates"] == "no":
            length -= 2.0 * need(v, "weld_width", "A butt weld without run-off plates")
        throat = need(v, "thickness", "A butt weld")
        if length <= 0.0:
            raise bad("The weld is too short for its ends.", "Check length and weld_width.")
        load = v["weld_stress"] * length * throat / 1.0e3
        out |= {"effective_length": length, "throat": throat, "weld_load": load}
    else:
        leg = need(v, "leg", "A fillet weld")
        length -= 2.0 * leg * v["welds"]
        if length <= 0.0:
            raise bad("The weld is too short for its ends.", "Check length, leg and welds.")
        throat = 0.7 * leg
        metal = v["weld_stress"] * length * throat / 1.0e3
        parent = need(v, "parent_stress", "A fillet weld") * length * 1.1 * leg / 1.0e3
        load = min(metal, parent)
        out |= {"effective_length": length, "throat": throat, "weld_load": metal, "parent_load": parent}
    out["permissible_load"] = load
    if v["force"] is not None:
        out["utilization"] = v["force"] / load
        if out["utilization"] > 1.0 + EPS:
            ctx.warn("limit_exceeded", "The weld is too weak.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Butt and fillet welds in aluminium, permissible load (IS 8147)",
        version="1.0.0",
        summary=(
            "Permissible load of aluminium butt and fillet welds from effective length, throat and the "
            "softened metal beside the weld, by IS 8147."
        ),
        keywords=(
            "IS 8147 aluminium weld permissible stress",
            "aluminium fillet weld effective length throat 0.7",
            "aluminium butt weld run-off plates effective length",
            "铝合金 印标 角焊缝 对接焊缝",
            "铝合金 IS 8147 焊缝 许用荷载",
        ),
        inputs=(
            choice("weld", "butt (full penetration) or fillet.", "butt", "fillet"),
            positive("length", "Total length of the welds.", "mm", "L"),
            positive(
                "weld_stress",
                (
                    "Permissible stress in the weld, table 15: butt welds in tension or shear; fillet welds across "
                    "or along the force."
                ),
                "MPa",
                "p_w",
            ),
            positive("thickness", "Butt weld: thickness of the thinner plate.", "mm", "t", required=False),
            choice(
                "run_off_plates",
                "Butt weld: yes if run-on and run-off plates avoid end craters.",
                "no",
                "yes",
                default="no",
                default_reason="Without them the ends do not count.",
            ),
            positive("weld_width", "Butt weld: width of the weld, for the ends.", "mm", "w", required=False),
            positive("leg", "Fillet weld: nominal leg length.", "mm", "z", required=False),
            Param(
                "welds",
                "Fillet weld: number of separate weld runs that make up the length.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1,
                hard_max=100,
                default=1,
                default_reason="One run with two ends.",
            ),
            positive(
                "parent_stress",
                (
                    "Fillet weld: permissible stress of the softened parent metal, table 15: tension across the "
                    "weld, shear along it."
                ),
                "MPa",
                "p_h",
                required=False,
            ),
            load("force", "Force on the weld.", "kN", "F", required=False),
        ),
        outputs=(
            Output("permissible_load", "Permissible load.", "kN", "P"),
            Output("weld_load", "Value for the weld metal or butt joint.", "kN", "P_w"),
            Output("parent_load", "Value for the parent metal beside the fillet weld.", "kN", "P_h"),
            Output("effective_length", "Length that counts.", "mm", "L_e"),
            Output("throat", "Effective thickness.", "mm", "a"),
            Output("utilization", "Force over permissible load; at most 1.", "1", "U"),
        ),
        formulas=(
            "butt: L_e = L with run-off plates, otherwise L − 2·w; a = t",
            "fillet: L_e = L − 2·n·z; a = 0.7·z",
            "P_w = p_w·a·L_e",
            "fillet: P_h = p_h·1.1·z·L_e",
            "P = P_w (butt) or min(P_w, P_h) (fillet), U = F/P",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "The force passes through the centroid of the welds.",
        ),
        limitations=(
            IS_NOTE,
            (
                "Filler and parent metal must be a pair from table 3 of the code. Other pairs: fillet weld "
                "strength/3, butt weld proof stress/1.5, from tests."
            ),
            "Side fillet welds alone: each at least as long as the distance between them.",
            "The softened parts must be checked too (A-1207, A-2004).",
        ),
        sources=(is8147("9.3.3 and 9.3.4", "Welded joints."),),
        related=(
            "mechanical/A-1207",
            "mechanical/A-6401",
            "mechanical/A-6405",
            "mechanical/A-6408",
        ),
        formula=_formula,
    )
)
