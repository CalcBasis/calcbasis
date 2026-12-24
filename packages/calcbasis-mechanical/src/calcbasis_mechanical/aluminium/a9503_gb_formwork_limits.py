"""mechanical/A-9503 — deflection limits of formwork (JGJ 386-2016)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999 import choice, load, passes, positive
from ._jgj import J386_NOTE, jgj386

CALC_ID = "mechanical/A-9503"


def _formula(v, ctx):
    span = v["span"]
    limit = {
        "panel": min(1.5, span / 400.0),
        "waler": min(2.0, span / 500.0),
        "prop": span / 1000.0,
    }[v["part"]]
    out = {"limit": limit}
    uses = []
    if v["deflection"] is not None:
        uses.append(v["deflection"] / limit)
    if v["finish"] is not None:
        total = 2.0 if v["finish"] == "fair_faced" else 3.0
        parts = [row["amount"] for row in v["parts"] or ()]
        out["total_limit"] = total
        if parts:
            out["total"] = sum(parts)
            uses.append(out["total"] / total)
    if uses:
        out["utilization"] = max(uses)
        passes(ctx, out["utilization"], "The deflection")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deflection limits of aluminium formwork (JGJ 386)",
        version="1.0.0",
        summary=(
            "Largest deflection of panels, walers and props of aluminium formwork, and the sum that "
            "fair-faced or plain concrete allows, by JGJ 386."
        ),
        keywords=(
            "aluminium formwork deflection limit L/400",
            "formwork waler deflection limit 2 mm",
            "fair faced concrete formwork tolerance",
            "铝合金模板 变形限值",
            "铝模板 清水混凝土 累计变形",
        ),
        inputs=(
            choice(
                "part",
                (
                    "panel for a panel or its parts, waler for the beams behind the panels, prop for an adjustable "
                    "steel prop."
                ),
                "panel",
                "waler",
                "prop",
            ),
            positive("span", "Span, or height of a prop.", "mm", "L"),
            load("deflection", "Deflection, or shortening of a prop.", "mm", "v", required=False),
            choice(
                "finish", "Kind of concrete surface, for the limit of the sum.", "fair_faced", "plain", required=False
            ),
            Param(
                "parts",
                "Deflections that add up at one point: face plate, rib, panel, waler, tie.",
                kind="table",
                symbol="i",
                required=False,
                max_rows=12,
                fields=(load("amount", "Deflection.", "mm", "v"),),
            ),
        ),
        outputs=(
            Output("limit", "Limit for this part.", "mm", "v_lim"),
            Output("total_limit", "Limit of the sum.", "mm", "v_s,lim"),
            Output("total", "Sum of the deflections.", "mm", "v_s"),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
        ),
        formulas=(
            "panel: v_lim = min(L/400, 1.5 mm)",
            "waler: v_lim = min(L/500, 2.0 mm)",
            "prop: v_lim = L/1000",
            "v_s = Σv ≤ 2 mm (fair-faced concrete) or 3 mm (plain concrete)",
            "U = max(v/v_lim, v_s/v_s,lim)",
        ),
        assumptions=("Deflections come from loads without load factors.",),
        limitations=(
            J386_NOTE,
            "The limits keep the concrete surface even; they do not replace the strength check.",
            "Gaps and tolerances of the panels come on top.",
        ),
        sources=(jgj386("4.2.1 and 4.2.2", "Limits of deformation."),),
        related=(
            "mechanical/A-9501",
            "mechanical/A-9507",
            "mechanical/L-9202",
        ),
        formula=_formula,
    )
)
