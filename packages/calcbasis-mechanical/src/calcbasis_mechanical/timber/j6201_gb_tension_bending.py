"""mechanical/J-6201 — timber member in tension and bending (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, scope_error

CALC_ID = "mechanical/J-6201"


def _formula(v, ctx):
    left = v["depth"] - v["hole_width"]
    if left <= 0.0:
        raise scope_error(CALC_ID, "the holes take the whole section.", "Check hole_width.")
    area, modulus = v["width"] * left, v["width"] * left**2 / 6.0
    pull = 1000.0 * v["force"] / (area * v["tensile_strength"])
    bend = (1e6 * v["moment"] + 1000.0 * v["force"] * v["eccentricity"]) / (modulus * v["bending_strength"])
    if pull + bend > 1.0 + 1e-9:
        ctx.warn("overloaded", "The member is not strong enough.")
    return {
        "utilization": pull + bend,
        "tension_part": pull,
        "bending_part": bend,
        "net_area": area,
        "net_modulus": modulus,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber member in tension and bending (GB 50005)",
        version="1.0.0",
        summary="Strength of a rectangular timber member that carries a tensile force and a moment on its net section.",
        keywords=(
            "tension and bending",
            "bottom chord",
            "eccentric tension",
            "拉弯构件",
            "偏心受拉",
            "下弦",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param("force", "Design tensile force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "moment",
                "Design moment from loads across the member.",
                unit="kN*m",
                symbol="M",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "eccentricity",
                "Distance of the force from the centre of the net section; its moment is added.",
                unit="mm",
                symbol="e_0",
                required=False,
                default=0.0,
                default_reason="a central force",
                hard_min=0.0,
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "hole_width",
                "Depth of the holes and notches within a length of 150 mm.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="no holes",
                hard_min=0.0,
            ),
            Param(
                "tensile_strength",
                "Design tensile strength along the grain, with its adjustments.",
                unit="MPa",
                symbol="f_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design bending strength, with its adjustments.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("tension_part", "Part of the tensile force.", "1", "U_s"),
            Output("bending_part", "Part of the moment.", "1", "U_b"),
            Output("net_area", "Net area.", "mm**2", "A_n"),
            Output("net_modulus", "Net section modulus.", "mm**3", "W_n"),
        ),
        formulas=(
            "N/(A_n·f_t) + M/(W_n·f_m) ≤ 1",
            "A_n = b·(h - d), W_n = b·(h - d)²/6 (cut from one edge)",
        ),
        assumptions=(
            "The cuts are taken from one edge, which is on the safe side for holes in the middle of the section.",
            "The moment and the eccentric force bend the member the same way.",
        ),
        limitations=(
            GB_SCOPE,
            "Take the strength from mechanical/J-5001, J-5004 or J-5005 and adjust it with mechanical/J-5002.",
            "Give the force and the moment of the same combination and the same section.",
        ),
        sources=(gb50005("5.3.1, 5.1.1", "Equation 5.3.1 and the net section."),),
        related=(
            "mechanical/J-6001",
            "mechanical/J-6101",
            "mechanical/J-6202",
        ),
        formula=_formula,
    )
)
