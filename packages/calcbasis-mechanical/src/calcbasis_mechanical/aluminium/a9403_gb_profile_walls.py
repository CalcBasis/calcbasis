"""mechanical/A-9403 — wall thickness and width ratio of curtain wall profiles (JGJ 102-2003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, need, passes, positive
from ._jgj import J102_NOTE, jgj102

CALC_ID = "mechanical/A-9403"
RATIOS = {  # table 6.2.1: free edge, both edges held
    "6063-T5": (17, 50),
    "6061-T4": (17, 50),
    "6063A-T5": (15, 45),
    "6063-T6": (13, 40),
    "6063A-T6": (13, 40),
    "6061-T6": (12, 35),
    "Q235": (15, 40),
    "Q345": (12, 33),
}


def _formula(v, ctx):
    ctx.warn(
        "withdrawn_clause",
        "Clause 6.2.1 and clause 6.3.1 of JGJ 102 was withdrawn on 1 March 2023 (GB 55031-2022). Use the result for reference only.",
    )

    part, metal = v["member"], v["material"]
    steel = metal in ("Q235", "Q345")
    if part == "transom":
        least = 2.5
        if not steel and need(v, "span", "An aluminium transom") <= 1200.0 * (1.0 + EPS):
            least = 2.0
    elif steel:
        least = 3.0
    else:
        least = 3.0 if need(v, "wall", "An aluminium mullion") == "open" else 2.5
    if v["screw_diameter"] is not None and not steel:
        least = max(least, v["screw_diameter"])
    out = {"least_thickness": least}
    uses = [least / v["thickness"]]
    if v["width"] is not None:
        limit = RATIOS[metal][0 if need(v, "edge", "The width ratio") == "free" else 1]
        out |= {"ratio": v["width"] / v["thickness"], "ratio_limit": float(limit)}
        out["largest_width"] = limit * v["thickness"]
        uses.append(out["ratio"] / limit)
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The wall")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Curtain wall profiles: least wall thickness and width ratio (JGJ 102)",
        version="1.0.0",
        summary=(
            "Least wall thickness and largest width-to-thickness ratio of aluminium and steel mullions and "
            "transoms by clauses 6.2.1 and 6.3.1 of JGJ 102-2003, now withdrawn."
        ),
        keywords=(
            "curtain wall aluminium profile minimum wall thickness",
            "JGJ 102 mullion transom width thickness ratio",
            "aluminum mullion wall 2.5 mm 3 mm",
            "幕墙 铝型材 最小壁厚",
            "JGJ 102 横梁 立柱 宽厚比",
        ),
        inputs=(
            choice("member", "Transom (horizontal) or mullion (vertical).", "transom", "mullion"),
            choice(
                "material",
                "Alloy and temper, or steel grade.",
                "6063-T5",
                "6061-T4",
                "6063A-T5",
                "6063-T6",
                "6063A-T6",
                "6061-T6",
                "Q235",
                "Q345",
            ),
            positive("thickness", "Wall thickness at the parts that carry load.", "mm", "t"),
            positive("span", "Span of a transom.", "mm", "l", required=False),
            choice(
                "wall",
                "Wall of an aluminium mullion: open part or part of a closed box.",
                "open",
                "closed",
                required=False,
            ),
            positive(
                "screw_diameter",
                "Nominal diameter of a screw that cuts its thread in the wall.",
                "mm",
                "d_s",
                required=False,
            ),
            positive("width", "Clear width of the flat part, for the width ratio.", "mm", "b_0", required=False),
            choice(
                "edge",
                "free for a part held along one edge, held for a part held along both.",
                "free",
                "held",
                required=False,
            ),
        ),
        outputs=(
            Output("least_thickness", "Least wall thickness.", "mm", "t_min"),
            Output("ratio", "Width ratio.", "1", "b_0/t"),
            Output("ratio_limit", "Largest width ratio.", "1", "r_max"),
            Output("largest_width", "Largest clear width for this thickness.", "mm", "b_max"),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
        ),
        formulas=(
            "transom, aluminium: t_min = 2.0 mm for l ≤ 1.2 m, otherwise 2.5 mm; steel: 2.5 mm",
            "mullion, aluminium: t_min = 3.0 mm (open), 2.5 mm (closed); steel: 3.0 mm",
            "screw thread cut in the aluminium: t_min ≥ d_s",
            "r_max, free edge: 17, 15, 13, 12 (aluminium groups), 15 (Q235), 12 (Q345)",
            "r_max, both edges held: 50, 45, 40, 35 (aluminium groups), 40 (Q235), 33 (Q345)",
            "b_max = r_max·t, U = max(t_min/t, (b_0/t)/r_max)",
        ),
        assumptions=(
            (
                "Aluminium groups in the order of the formulas: 6063-T5 and 6061-T4; 6063A-T5; 6063-T6 and "
                "6063A-T6; 6061-T6."
            ),
            "For mullions the ratio matters only if they are in compression.",
        ),
        limitations=(
            J102_NOTE,
            (
                "The limits follow from elastic buckling at the design strengths of the code. For other alloys "
                "use A-1501."
            ),
        ),
        sources=(
            jgj102(
                "6.2.1, table 6.2.1 and 6.3.1",
                "Wall thickness and width ratio; both clauses are withdrawn since 1 March 2023.",
            ),
        ),
        related=(
            "mechanical/A-9401",
            "mechanical/A-9402",
            "mechanical/A-1501",
        ),
        formula=_formula,
    )
)
