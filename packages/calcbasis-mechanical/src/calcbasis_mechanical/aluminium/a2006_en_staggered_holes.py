"""mechanical/A-2006 — net area of aluminium parts with staggered holes (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EN_NOTE, bad, en1999, load, positive

CALC_ID = "mechanical/A-2006"


def _formula(v, ctx):
    gross, thickness, hole = v["gross_area"], v["thickness"], v["hole_diameter"]
    straight = v["straight_holes"] * hole * thickness
    zigzag, gain, chain = 0.0, 0.0, 0.0
    if v["steps"] is not None:
        gain = (
            sum(min(row["stagger"] ** 2 / (4.0 * row["gauge"]), 0.65 * row["stagger"]) for row in v["steps"])
            * thickness
        )
        chain = len(v["steps"]) + 1.0
        zigzag = chain * hole * thickness - gain
    taken = max(straight, zigzag)
    net = gross - taken
    if net <= 0.0:
        raise bad("The holes take the whole area.", "Check the area, the holes and the thickness.")
    return {
        "net_area": net,
        "net_ratio": net / gross,
        "deduction_straight": straight,
        "deduction_zigzag": zigzag,
        "zigzag_holes": chain,
        "stagger_gain": gain,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Net area of aluminium parts with staggered holes (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Net area of a plate or section with bolt holes in line or staggered by Eurocode 9. The worst "
            "of the straight and the zigzag line counts."
        ),
        keywords=(
            "net area staggered holes aluminium Eurocode 9",
            "s2/4p rule aluminum plate",
            "zigzag fracture line bolt holes aluminium",
            "铝合金 错列孔 净面积",
            "欧标 铝板 折线撕裂",
        ),
        inputs=(
            positive("gross_area", "Gross area of the section.", "mm**2", "A_g"),
            positive("thickness", "Thickness at the holes; the effective one in a soft zone.", "mm", "t"),
            positive("hole_diameter", "Hole diameter.", "mm", "d"),
            Param(
                "straight_holes",
                "Most holes in one straight line across the member.",
                unit="1",
                symbol="n_1",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "steps",
                "Steps from hole to hole along the zigzag line, one fewer than its holes.",
                kind="table",
                symbol="k",
                required=False,
                max_rows=30,
                fields=(
                    load("stagger", "Distance along the member; 0 for a straight step.", "mm", "s_k"),
                    positive(
                        "gauge",
                        "Distance across the member; round a corner along the middle of the thickness.",
                        "mm",
                        "p_k",
                    ),
                ),
            ),
        ),
        outputs=(
            Output("net_area", "Net area.", "mm**2", "A_net"),
            Output("net_ratio", "Net over gross area.", "1", "A_net/A_g"),
            Output("deduction_straight", "Area lost along the straight line.", "mm**2", "ΔA_1"),
            Output("deduction_zigzag", "Area lost along the zigzag line.", "mm**2", "ΔA_2"),
            Output("zigzag_holes", "Holes on the zigzag line.", "1", "n_2", intermediate=True),
            Output("stagger_gain", "Area won back by the steps.", "mm**2", "A_s", intermediate=True),
        ),
        formulas=(
            "ΔA_1 = n_1·d·t",
            "A_s = t·Σ min(s_k²/(4·p_k); 0.65·s_k)",
            "ΔA_2 = n_2·d·t − A_s, n_2 = number of steps + 1",
            "A_net = A_g − max(ΔA_1; ΔA_2)",
        ),
        assumptions=("All holes and the thickness at the holes are the same.",),
        limitations=(
            EN_NOTE,
            "Try every zigzag line that may tear, also one that runs out to the end of the plate.",
            "Take off the countersunk part of a hole as well.",
            "For the resistance use A-2002, and for angles bolted through one leg A-2007.",
        ),
        sources=(en1999("6.2.2.2", "Net area with staggered holes."),),
        related=(
            "mechanical/A-2002",
            "mechanical/A-2007",
            "mechanical/A-6103",
        ),
        formula=_formula,
    )
)
