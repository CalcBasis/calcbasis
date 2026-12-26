"""mechanical/J-9401 — timber pile: strength, size and spacing (IS 2911 Part 2)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, is883, is2911_2, is_column_stress, scope_error

CALC_ID = "mechanical/J-9401"


def _formula(v, ctx):
    butt, tip = v["butt"], v["tip"]
    if tip > butt:
        raise scope_error(CALC_ID, "the tip is wider than the head.", "Give the wide end as butt.")
    size = math.pi / 4.0 if v["shape"] == "round" else 1.0
    at = tip if v["carries_by"] == "tip" else butt
    allowed = v["compressive_strength"]
    if v["free_length"] > 0.0:
        side = min(tip + (butt - tip) / 3.0, 1.5 * tip) * (0.886 if v["shape"] == "round" else 1.0)
        ratio = 1000.0 * v["free_length"] / side
        if ratio > 50.0 * (1.0 + 1e-9):
            raise scope_error(
                CALC_ID, "the free length is more than 50 times the side.", "Brace the piles or use thicker ones."
            )
        allowed = is_column_stress(ratio, allowed, v["modulus"])[0]
    area = size * at**2
    stress = 1000.0 * v["load"] / area
    use = stress / allowed
    around = butt * (1.0 if v["shape"] == "round" else math.sqrt(2.0))
    apart = (2.5 if v["carries_by"] == "tip" else 3.0) * around
    small = butt < (100.0 if v["purpose"] == "compaction" else 300.0) or (v["purpose"] == "foundation" and tip < 150.0)
    close = v["spacing"] is not None and v["spacing"] < apart * (1.0 - 1e-9)
    if small:
        ctx.warn("too_thin", "The pile is thinner than clause 7 allows.")
    if close:
        ctx.warn("too_close", "The piles stand closer than clause 6.5 allows.")
    out = {
        "stress": stress,
        "permissible_stress": allowed,
        "capacity": allowed * area / 1000.0,
        "least_spacing": apart,
        "ordered_length": v["length"] + (0.3 if v["length"] < 12.0 else 0.6),
        "sizes_met": float(not small and not close),
    }
    if v["driving_force"] is not None:
        out["driving_use"] = 1000.0 * v["driving_force"] / (size * tip**2) / (2.0 * v["compressive_strength"])
        use = max(use, out["driving_use"])
    out["utilization"] = use
    if use > 1.0:
        ctx.warn("overloaded", "The wood is not strong enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Timber pile: strength, size and spacing (IS 2911 Part 2)",
        version="1.0.0",
        summary="Structural strength of a round or square timber pile under working load and during driving, with the least sizes, spacing and ordered length of the Indian code.",
        keywords=(
            "timber pile",
            "wood pile",
            "pile spacing",
            "pile driving stress",
            "compaction pile",
            "木桩",
            "桩身强度",
            "桩距",
            "沉桩应力",
            "挤密桩",
            "timber",
            "木结构",
            "IS 2911",
            "India",
        ),
        inputs=(
            Param("load", "Working load on the pile.", unit="kN", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                required=False,
                default="round",
                default_reason="usual",
            ),
            Param(
                "butt", "Diameter or side at the head.", unit="mm", symbol="d_b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "tip", "Diameter or side at the tip.", unit="mm", symbol="d_t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("length", "Length of the pile.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "carries_by",
                "tip: mostly on a hard layer. friction: mostly along the shaft.",
                kind="choice",
                choices=("tip", "friction"),
            ),
            Param(
                "purpose",
                "foundation: carries a building. compaction: makes loose ground denser.",
                kind="choice",
                choices=("foundation", "compaction"),
                required=False,
                default="foundation",
                default_reason="usual",
            ),
            Param(
                "compressive_strength",
                "Permissible compression along the grain of IS 883, for the moisture on site.",
                unit="MPa",
                symbol="f_cp",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("modulus", "Modulus of elasticity.", unit="MPa", symbol="E", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "free_length",
                "Length of the pile without support from the ground, for example in water, with its effective ends.",
                unit="m",
                symbol="S",
                required=False,
                default=0.0,
                default_reason="ground up to the cap",
                hard_min=0.0,
            ),
            Param(
                "driving_force",
                "Largest force while the pile is driven.",
                unit="kN",
                symbol="P_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing",
                "Distance of the piles, centre to centre.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization, the largest of the checks. Safe up to 1.", "1", "u"),
            Output(
                "stress",
                "Compression that counts: at the tip for piles on a hard layer, else at the head.",
                "MPa",
                "σ_c",
            ),
            Output("permissible_stress", "Permissible stress, with buckling over the free length.", "MPa", "f_ac"),
            Output("capacity", "Working load that the wood carries.", "kN", "P_a"),
            Output("driving_use", "Stress during driving over twice the permissible stress.", "1", "u_d"),
            Output("least_spacing", "Least distance of the piles.", "mm", "s_min"),
            Output("ordered_length", "Length to order, so that the head can be cut off.", "m", "L_o"),
            Output("sizes_met", "1: head, tip and spacing keep the least values. 0: at least one does not.", "1", "ok"),
        ),
        formulas=(
            "σ_c = P/A ≤ f_ac, A at the tip or at the head",
            "P_d/A ≤ 2·f_cp",
            "s ≥ 2.5·D on a hard layer, 3·D by friction, D around the section",
        ),
        assumptions=(
            "A pile on a hard layer passes its whole load through the tip. A friction pile sheds it along the shaft, so the head counts.",
            "The driving stress is counted at the tip, the smallest section.",
            "For the free length the counted side lies a third of the way from the small to the large end, as IS 883 does for tapered columns.",
        ),
        limitations=(
            IS_SCOPE,
            "The file that is open to the public carries the number IS 2911 (Part 2):2021. Check it against the printed standard.",
            "The strength of the ground is often lower than that of the wood. Take it from a pile calculation such as those of the C-61 series, and from a load test (6.4.3).",
            "Piles must stay below the lowest ground water or be treated, or they rot.",
        ),
        sources=(
            is2911_2(
                "6.4, 6.5, 7, 8.2, 10", "Structural strength, spacing, least sizes, length to order and driving stress."
            ),
            is883("7.6", "Permissible stress of columns."),
        ),
        related=(
            "mechanical/J-5201",
            "mechanical/J-6604",
        ),
        formula=_formula,
    )
)
