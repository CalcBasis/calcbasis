"""mechanical/U-9003 — gel point of a crosslinking polymerization."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error
from ._polymer import STEP_LECTURE

CALC_ID = "mechanical/U-9003"


def _groups(rows) -> tuple[float, float, float]:
    """Moles of monomer, moles of groups and weight average functionality."""
    moles = sum(r["amount"] for r in rows)
    groups = sum(r["amount"] * r["groups"] for r in rows)
    return moles, groups, sum(r["amount"] * r["groups"] ** 2 for r in rows) / groups


def _formula(v, ctx):
    moles_a, a, f_a = _groups(v["monomers_a"])
    out = {"average_a": f_a}
    if v["monomers_b"] is None:
        ratio = 1.0
        spread = f_a - 1.0
        mean = a / moles_a
    else:
        moles_b, b, f_b = _groups(v["monomers_b"])
        ratio = a / b
        spread = math.sqrt(ratio * (f_a - 1.0) * (f_b - 1.0))
        mean = 2.0 * min(a, b) / (moles_a + moles_b)
        out |= {"average_b": f_b, "group_ratio": ratio}
    out["average_number"] = mean
    # The scarcer groups cannot react beyond 1.
    highest = min(1.0, 1.0 / ratio)
    if mean >= 2.0:
        out["gel_carothers"] = 2.0 / mean * highest
    p = v["conversion"]
    if p is not None and p > highest * (1.0 + 1e-12):
        raise scope_error(CALC_ID, "there are not enough B groups for this conversion.", "Check conversion.")
    gels = spread > 0.0 and 1.0 / spread < highest * (1.0 - 1e-12)
    out["gels"] = 1 if gels else 0
    if gels:
        point = 1.0 / spread
        out["gel_conversion"] = point
        if v["monomers_b"] is not None:
            out["gel_conversion_b"] = ratio * point
        if p is not None:
            out["distance"] = point - p
            if p >= point:
                ctx.warn("gelled", "This conversion lies beyond the statistical gel point: the content may be a gel.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gel point of a step-growth polymerization with branching monomers",
        version="1.0.0",
        summary=(
            "Conversion at which a mixture of monomers with two or more end groups gels, by the statistical "
            "theory with the weight average functionality and by the equation of Carothers, for A and B groups or "
            "for groups that react with themselves."
        ),
        keywords=(
            "gel point",
            "critical conversion",
            "Flory Stockmayer",
            "Macosko Miller",
            "Carothers gel",
            "functionality",
            "crosslinking",
            "epoxy gelation",
            "凝胶点",
            "临界反应程度",
            "平均官能度",
            "交联",
            "体型缩聚",
            "环氧固化",
            "聚氨酯",
        ),
        inputs=(
            Param(
                "monomers_a",
                "Monomers with A groups.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    Param("groups", "Groups per molecule.", unit="1", symbol="f_i", hard_min=1.0, hard_max=100.0),
                    positive("amount", "Amount of the monomer.", "mol", "n_i"),
                ),
            ),
            Param(
                "monomers_b",
                "Monomers with B groups. Leave this out if the A groups react with each other.",
                kind="table",
                min_rows=1,
                max_rows=20,
                required=False,
                fields=(
                    Param("groups", "Groups per molecule.", unit="1", symbol="g_j", hard_min=1.0, hard_max=100.0),
                    positive("amount", "Amount of the monomer.", "mol", "m_j"),
                ),
            ),
            Param(
                "conversion",
                "Conversion of the A groups, for the distance from the gel point.",
                unit="1",
                symbol="p_A",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("gels", "1 if the mixture can gel, else 0.", "1", "N_g"),
            Output(
                "gel_conversion", "Conversion of the A groups at the gel point by the statistical theory.", "1", "p_c"
            ),
            Output("gel_conversion_b", "Conversion of the B groups at this point.", "1", "p_B"),
            Output("gel_carothers", "Conversion of the A groups at the gel point by Carothers.", "1", "p_K"),
            Output("group_ratio", "A groups over B groups.", "1", "r_g"),
            Output("average_a", "Weight average functionality of the A monomers.", "1", "f_A"),
            Output("average_b", "Weight average functionality of the B monomers.", "1", "f_B"),
            Output(
                "average_number", "Mean functionality of the mixture, counting only groups that can react.", "1", "f_n"
            ),
            Output("distance", "Conversion left until the gel point; negative beyond it.", "1", "Δ_p"),
        ),
        formulas=(
            "f_A = Σn_i·f_i²/Σn_i·f_i, f_B = Σm_j·g_j²/Σm_j·g_j, r_g = Σn_i·f_i/Σm_j·g_j",
            "p_c = 1/√[r_g·(f_A − 1)·(f_B − 1)], p_B = r_g·p_c; one kind of group: p_c = 1/(f_A − 1)",
            "f_n = 2·min(Σn_i·f_i, Σm_j·g_j)/(Σn_i + Σm_j); one kind of group: Σn_i·f_i/Σn_i",
            "p_K = (2/f_n)·min(1, 1/r_g)",
            "Δ_p = p_c − p_A",
        ),
        assumptions=(
            "All groups of one kind react alike, whatever has already reacted on the molecule. No rings form.",
            "Every monomer carries one kind of group only.",
        ),
        limitations=(
            (
                "Rings that form in real mixtures move the gel point to a higher conversion than the statistical "
                "value. The value by Carothers is mostly too high, so gelation usually falls between the two."
            ),
            ("Epoxy groups that also react with each other, or groups of different reactivity, need another model."),
            "Stop well below the lower value if the content must stay liquid.",
        ),
        sources=(
            STEP_LECTURE,
            own(
                "Branching without rings",
                "The gel forms when each chain that is followed leads on average to one more chain; the average over the groups is the weight average functionality.",
            ),
        ),
        related=("mechanical/U-9001",),
        formula=_formula,
    )
)
