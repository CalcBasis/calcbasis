"""mechanical/A-6502 — joints with welds and bolts (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, bad, choice, en1999, load, need, passes, positive

CALC_ID = "mechanical/A-6502"


def _formula(v, ctx):
    group = v["bolt_count"] * v["bolt_resistance"]
    welds = v["weld_resistance"]
    kind = v["bolts"]
    if kind == "tested":
        share = need(v, "tested_share", "A tested joint")
    else:
        share = 1.0 if kind == "preloaded_after" else 0.0
        if v["tested_share"] is not None:
            raise bad("A tested share is given, but not used.", "Set bolts to tested, or leave tested_share out.")
    total = welds + share * group
    if share == 0.0:
        ctx.warn(
            "bolts_not_counted",
            "These bolts must not be counted together with the welds. The welds carry the whole force.",
        )
    use = v["force"] / total
    passes(ctx, use, "The joint")
    return {
        "utilization": use,
        "resistance": total,
        "bolt_group_resistance": group,
        "counted_share": share,
        "weld_part": welds / total,
        "weld_utilization": v["force"] / welds,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium joints with welds and bolts together (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Resistance of an aluminium joint in which welds and bolts share a shear force, by the rule for "
            "hybrid connections in Eurocode 9."
        ),
        keywords=(
            "hybrid connection welds and bolts aluminium Eurocode 9",
            "bolts and welds sharing load aluminum joint",
            "EN 1999 8.7 hybrid connections",
            "铝合金 栓焊混合连接",
            "欧标铝合金 焊缝与螺栓共同受力",
        ),
        inputs=(
            load("force", "Design shear force of the joint.", "kN", "F_Ed"),
            positive(
                "weld_resistance",
                "Design resistance of the welds, with the soft zone beside them (A-6406, A-6407).",
                "kN",
                "F_w,Rd",
            ),
            choice(
                "bolts",
                (
                    "preloaded_after: high-strength bolts, slip-resistant at the ultimate limit state (category C), "
                    "tightened after welding; preloaded_before: the same, tightened before welding; clearance: "
                    "normal bolts in clearance holes; tested: share known from tests or load-slip curves."
                ),
                "preloaded_after",
                "preloaded_before",
                "clearance",
                "tested",
            ),
            positive("bolt_count", "Number of bolts.", "1", "n", whole=True),
            positive(
                "bolt_resistance",
                (
                    "Design resistance of one bolt; for preloaded bolts the slip resistance at the ultimate limit "
                    "state (A-6105)."
                ),
                "kN",
                "F_s,Rd",
            ),
            positive(
                "tested_share",
                "tested: part of the bolt resistance that acts when the welds reach their resistance.",
                "1",
                "η_b",
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Force over resistance; at most 1.", "1", "U"),
            Output("resistance", "Resistance of the joint.", "kN", "F_Rd"),
            Output("bolt_group_resistance", "Resistance of all bolts.", "kN", "F_b"),
            Output("counted_share", "Part of it that counts.", "1", "η"),
            Output("weld_part", "Part of the resistance from the welds.", "1", "r_w"),
            Output("weld_utilization", "Utilization if the welds were alone.", "1", "U_w"),
        ),
        formulas=(
            "F_b = n·F_s,Rd",
            "η = 1 (preloaded_after), 0 (preloaded_before, clearance), η_b (tested)",
            "F_Rd = F_w,Rd + η·F_b",
            "U = F_Ed/F_Rd, r_w = F_w,Rd/F_Rd, U_w = F_Ed/F_w,Rd",
        ),
        assumptions=(
            "Welds and bolts lie so that both take the force without turning.",
            "Each resistance already holds its own partial factor.",
        ),
        limitations=(
            EN_NOTE,
            ("If the bolts are not counted, they can replace the welds only in a joint designed for bolts alone."),
            "Welding heat near the bolts softens the plates and can loosen a preload.",
        ),
        sources=(en1999("8.7", "Hybrid connections."),),
        related=(
            "mechanical/A-6105",
            "mechanical/A-6406",
            "mechanical/A-6407",
        ),
        formula=_formula,
    )
)
