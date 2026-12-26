"""mechanical/J-2301 — infill wall on four edges in the wind (CECS 281)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import BED_STRENGTH, POISSON, TOOTHED_STRENGTH, cecs281, gb50003, gb55001, panel_check

CALC_ID = "mechanical/J-2301"


def _formula(v, ctx):
    load = v["wall_factor"] * v["wind_factor"] * v["wind_load"]
    out = panel_check(v, load, 1.0)
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("overloaded", "The wall fails in bending. Use a thicker wall, or posts and beams that divide it.")
    return out | {"design_load": load}


register(
    Calculation(
        id=CALC_ID,
        name="Infill wall on four edges in the wind (CECS 281)",
        version="1.0.0",
        summary="Bending of an infill wall that a frame holds on all four edges, across and along its bed joints, against the bending strengths of the masonry.",
        keywords=(
            "infill wall",
            "out-of-plane",
            "four edges supported",
            "two-way bending",
            "填充墙",
            "平面外",
            "抗风",
            "四边支承",
            "齿缝",
            "通缝",
            "CECS 281",
            "masonry",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "wind_load",
                "Characteristic wind load ω_k on the wall, with gust, shape and height factors.",
                unit="kPa",
                symbol="ω_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length s of the wall between the columns.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height H of the wall between the floors.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            BED_STRENGTH,
            TOOTHED_STRENGTH,
            Param(
                "wind_factor",
                "Partial factor of the wind load.",
                symbol="γ_Q",
                required=False,
                default=1.5,
                default_reason="GB 55001; CECS 281 of 2010 has 1.4",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_factor",
                "Factor for self-bearing walls.",
                symbol="γ_1",
                required=False,
                default=0.9,
                default_reason="CECS 281, A.1.2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            POISSON,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("upright_utilization", "Use of the strength across the bed joints.", "1", "u_y"),
            Output("sideways_utilization", "Use of the strength along the toothed joints.", "1", "u_x"),
            Output("upright_moment", "Moment along the height, in the middle.", "kN*m/m", "M_y"),
            Output("sideways_moment", "Moment along the length, in the middle.", "kN*m/m", "M_x"),
            Output("height_ratio", "Height over length.", "1", "λ"),
            Output("design_load", "Design wind load.", "kPa", "ω"),
        ),
        formulas=(
            "ω = γ_1·γ_Q·ω_k",
            "M_y ≤ f_tm1·h²/6, M_x ≤ f_tm2·h²/6",
            "M_x, M_y from the plate equation ∇⁴w = ω/D with four hinged edges",
        ),
        assumptions=(
            "All four edges are held but can turn; the wall is an elastic plate, the same in both directions.",
            "Both directions are checked. The code checks only the one that its limit of H/s = 1.5 points to, so the result here can be stricter.",
        ),
        limitations=(
            "CECS 281:2010 is a standard of an association. Its load factors are older than GB 55001-2021 and GB 55002-2021, so the factors of today are used here.",
            "The table of moment factors is a picture that the public copy lacks, so the moments come from the plate equation.",
            "Not for walls with a gap at the top or the sides, or with large openings.",
        ),
        sources=(
            cecs281("A.1, A.3", "Wind load and check of infill walls on four edges."),
            gb50003("3.2.5, 5.4.1", "Poisson's ratio and bending of plain masonry."),
            gb55001("3.1.13", "Partial factor of 1.5."),
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="plate on four edges",
                note="Series of single sines (Lévy) for a thin plate with an even load.",
            ),
        ),
        related=(
            "mechanical/J-1005",
            "mechanical/J-2302",
            "mechanical/J-2303",
        ),
        formula=_formula,
    )
)
