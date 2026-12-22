"""mechanical/L-6309 — design force of anchors in concrete or masonry, ASCE 7-02 9.6.1.6.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6309"


def _formula(v, ctx):
    warn_edition(ctx)
    options = [(1.3 * v["connected_force"], 2)]
    if v["connected_strength"] is not None:
        options.append((v["connected_strength"], 1))
    if v["transfer_limit"] is not None:
        options.append((v["transfer_limit"], 3))
    force, rule = min(options)
    if force < v["connected_force"] * (1.0 - 1e-9):
        ctx.warn(
            "connected_part",
            "The limit is below the seismic force itself: the connected part is too weak or the limit is wrong.",
        )
    return {"anchor_force": force, "increased_force": 1.3 * v["connected_force"], "governing_rule": float(rule)}


register(
    Calculation(
        id=CALC_ID,
        name="Design force of concrete anchors for equipment (ASCE 7-02)",
        version="1.0.0",
        summary="Force for which anchors embedded in concrete or masonry are designed to ASCE 7-02: the least of the strength of the connected part, 1.3 times its seismic force, and the force that can reach it.",
        keywords=(
            "ASCE 7-02",
            "anchors in concrete seismic",
            "1.3 times the force",
            "anchor design force",
            "component anchorage",
            "ductile connected part",
            "美标地震",
            "混凝土锚栓设计力",
            "锚栓超强",
        ),
        inputs=(
            Param(
                "connected_force",
                "Seismic force in the connected part, from the component force (mechanical/L-6301, L-6308).",
                unit="kN",
                symbol="F_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "connected_strength",
                "Design strength of the connected part.",
                unit="kN",
                symbol="φR_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "transfer_limit",
                "Largest force that the component can transfer to the connected part.",
                unit="kN",
                symbol="F_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("anchor_force", "Design force of the anchor.", "kN", "F_a"),
            Output("increased_force", "1.3 times the seismic force.", "kN", "1.3 F_c"),
            Output(
                "governing_rule",
                "Governing rule: 1 = strength of the connected part, 2 = 1.3 times the force, 3 = largest transferable force.",
                "1",
                "rule",
            ),
        ),
        formulas=("F_a = min(φR_c, 1.3 F_c, F_max)",),
        assumptions=("The force is that of one anchor or of one anchor group, the same for all inputs.",),
        limitations=(
            "Shallow anchors need R_p = 1.5 in the component force first (mechanical/L-6301).",
            "Later editions replaced this rule by an overstrength factor for anchors in concrete.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("9.6.1.6.1, 9.6.1.6.2", "Forces for anchors embedded in concrete or masonry."),),
        related=(
            "mechanical/L-6308",
            "mechanical/L-6301",
        ),
        formula=_formula,
    )
)
