"""mechanical/A-9502 — corner forms and props of early striking (JGJ 386-2016)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, load, need, passes, positive
from ._jgj import J386_NOTE, jgj386

CALC_ID = "mechanical/A-9502"


def _formula(v, ctx):
    force = v["edge_load"]
    if force is None:
        force = (
            need(v, "pressure", "Without edge_load the corner form") * need(v, "panel_span", "The edge load") / 2.0e3
        )
    moment = force * v["arm"]
    stress = 6.0 * moment / v["thickness"] ** 2
    out = {"edge_force": force, "moment": moment, "stress": stress}
    out["required_thickness"] = v["thickness"] * sqrt(stress / v["design_strength"])
    uses = [stress / v["design_strength"]]
    if v["prop_spacing"] is not None:
        out["prop_spacing_limit"] = 1300.0
        uses.append(v["prop_spacing"] / 1300.0)
    if v["beam_width"] is not None:
        wide = v["beam_width"]
        out["props_under_beam"] = 1.0 if wide <= 350.0 * (1.0 + EPS) else 2.0 if wide <= 700.0 * (1.0 + EPS) else 3.0
        if 700.0 * (1.0 + EPS) < wide <= 1000.0:
            ctx.warn("between_rules", "The code has no rule for beams 700 to 1000 mm wide; three props are assumed.")
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The corner form")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Corner form of aluminium formwork, and props for early striking (JGJ 386)",
        version="1.0.0",
        summary=(
            "Bending of the corner form between wall and slab formwork, and the spacing and number of the "
            "props that stay when the panels are struck early, by JGJ 386."
        ),
        keywords=(
            "aluminium formwork slab corner form bending",
            "early striking prop spacing 1300 mm",
            "aluminum formwork internal corner thickness",
            "铝合金模板 阴角模板",
            "铝模板 早拆 支撑间距",
        ),
        inputs=(
            positive("thickness", "Wall thickness of the corner form.", "mm", "t"),
            positive("arm", "Width of the corner form from the wall to the edge of the slab panel.", "mm", "a"),
            positive(
                "design_strength", "Design bending strength; in the soft zone of a weld the lower value.", "MPa", "f_a"
            ),
            load(
                "edge_load", "Design load from the slab panels per length of the corner.", "N/mm", "P_e", required=False
            ),
            load("pressure", "Design load on the slab panels, if edge_load is not given.", "kPa", "q", required=False),
            positive("panel_span", "Span of the slab panels.", "mm", "L", required=False),
            positive("prop_spacing", "Spacing of the props that stay.", "mm", "s", required=False),
            positive("beam_width", "Width of a concrete beam, for the number of props.", "mm", "b_b", required=False),
        ),
        outputs=(
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("edge_force", "Load on the edge of the corner form.", "N/mm", "P"),
            Output("moment", "Moment per length.", "N*mm/mm", "M"),
            Output("stress", "Bending stress.", "MPa", "σ"),
            Output("required_thickness", "Thickness that is needed.", "mm", "t_req"),
            Output("prop_spacing_limit", "Largest spacing of the props.", "mm", "s_max"),
            Output("props_under_beam", "Least number of props across the beam.", "1", "n_p"),
        ),
        formulas=(
            "P = q·L/2, or the given load P_e",
            "M = P·a",
            "σ = 6·M/t² ≤ f_a",
            "t_req = √(6·M/f_a)",
            "s_max = 1300 mm",
            "n_p = 1 (b_b ≤ 350 mm), 2 (≤ 700 mm), 3 (wider)",
            "U = max(σ/f_a, s/s_max)",
        ),
        assumptions=("The corner form bends as a cantilever strip; stiffening plates are not counted.",),
        limitations=(
            J386_NOTE,
            "The props need their own check for load.",
            (
                "Early striking is for slabs of at least 100 mm and concrete C20 or better, and the slab must "
                "be checked at its age."
            ),
            "Two layers of props at least stay in place below.",
        ),
        sources=(jgj386("4.3.4, 4.5.1 and 4.5.4 with commentary", "Corner form, spacing and number of props."),),
        related=(
            "mechanical/A-9501",
            "mechanical/L-9202",
            "mechanical/A-9508",
        ),
        formula=_formula,
    )
)
