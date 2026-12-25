"""mechanical/C-3109 — Depth and rigidity correction of a settlement (Fox, IS 8009)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE_FREE, is8009, not_negative, positive, zero
from ._ground import integral

CALC_ID = "mechanical/C-3109"
SCOPE = SCOPE_FREE


def _mean(width, length, buried, power):
    """Mean over a rectangle of 1/R**power for all pairs of points, R² = r² + buried², without the area."""

    def line(u):
        square = u * u + buried * buried
        near, far = math.sqrt(square), math.sqrt(square + length * length)
        if power == 1:
            return length * math.asinh(length / near) - (far - near)
        if power == 3:
            return length * length / (square * far) - (1.0 / near - 1.0 / far)
        part = length / (3.0 * square * far**3) + 2.0 * length / (3.0 * square * square * far)
        return length * part - (1.0 / near**3 - 1.0 / far**3) / 3.0

    return integral(lambda u: (width - u) * line(u), 0.0, width, max(buried, 1e-7 * width))


def depth_factor(width, length, depth, poisson):
    """Mean settlement of a flexible rectangle at a depth over that at the surface (Mindlin)."""
    buried = 2.0 * depth
    if buried < 1e-5 * width:
        return 1.0
    k = 3.0 - 4.0 * poisson
    top = 8.0 * (1.0 - poisson) ** 2
    surface = _mean(width, length, 0.0, 1)
    total = k * surface + (top - k) * _mean(width, length, buried, 1)
    total += (k - 0.5) * buried**2 * _mean(width, length, buried, 3)
    total += 1.5 * buried**4 * _mean(width, length, buried, 5)
    return total / (top * surface)


def _formula(v, ctx):
    width, length = min(v["width"], v["length"]), max(v["width"], v["length"])
    if length > 100.0 * width * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the curves end at a length of 100 widths.",
            hint="Use 100 widths for a longer strip.",
        )
    factor = depth_factor(width, length, v["depth"], v["poisson_ratio"])
    rigid = 0.8 if v["foundation"] == "rigid" else 1.0
    raw = v["immediate_settlement"] + v["consolidation_settlement"]
    return {
        "settlement": factor * rigid * raw,
        "depth_factor": factor,
        "rigidity_factor": rigid,
        "uncorrected_settlement": raw,
        "depth_ratio": v["depth"] / math.sqrt(width * length),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Depth and rigidity correction of a settlement (Fox, IS 8009)",
        version="1.0.0",
        summary="Total settlement of a deep-set footing or raft, with the depth factor of Fox and the rigidity factor of IS 8009 (Part 1):1976.",
        keywords=(
            "基础埋深对沉降的影响",
            "Fox depth factor",
            "embedment correction",
            "rigidity factor",
            "total settlement",
            "settlement correction",
            "buried footing",
            "埋深修正",
            "刚度修正",
            "沉降修正系数",
            "福克斯",
            "总沉降",
            "IS 8009",
        ),
        inputs=(
            not_negative(
                "immediate_settlement",
                "Immediate settlement below the centre, as for a flexible base at the surface (C-3101).",
                "mm",
                "S_i",
            ),
            zero(
                "consolidation_settlement",
                "Consolidation settlement below the centre (C-3105 with C-3106).",
                "mm",
                "S_c",
                "no clay that consolidates",
            ),
            positive("width", "Side of the base.", "m", "B"),
            positive("length", "Other side of the base.", "m", "L"),
            not_negative("depth", "Depth of the base below the ground.", "m", "D"),
            Param(
                "foundation",
                "flexible, or rigid for a heavy beam and slab raft or a massive pier.",
                kind="choice",
                choices=("flexible", "rigid"),
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the ground.",
                unit="1",
                symbol="ν",
                default=0.5,
                default_reason="value of the curves of Fox in the code",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("settlement", "Corrected settlement.", "mm", "S_d"),
            Output("depth_factor", "Depth factor.", "1", "I_D"),
            Output("rigidity_factor", "Rigidity factor.", "1", "k_r"),
            Output("uncorrected_settlement", "Sum of the given settlements.", "mm", "S_f"),
            Output("depth_ratio", "Depth over the root of the area.", "1", "r_D"),
        ),
        formulas=(
            "S_f = S_i + S_c",
            "S_d = I_D·k_r·S_f",
            "I_D = w_m(D)/w_m(0), w_m from Mindlin's solution, mean over the base",
            "k_r = 0.8 for a rigid foundation, 1 for a flexible one",
            "r_D = D/√(B·L)",
        ),
        assumptions=(
            "The load acts inside the ground at the depth of the base, and the ground above carries tension like the rest.",
            "For a rigid foundation the reduction is taken from the settlement at the centre.",
        ),
        limitations=(
            SCOPE,
            "An open basement or loose backfill gives less relief than the factor says. Then use a depth of 0.",
            "The factor never falls below one half.",
            "Do not use it on methods that already count the depth, such as C-3102 or C-3001 with net pressure from local experience.",
        ),
        sources=(
            is8009(
                "9.5, equations 12 and 13, Figure 12",
                "Depth factor by the curves of Fox, worked out here by integration, and the rigidity factor 0.8.",
            ),
        ),
        related=(
            "mechanical/C-3101",
            "mechanical/C-3105",
            "mechanical/C-3106",
        ),
        formula=_formula,
    )
)
