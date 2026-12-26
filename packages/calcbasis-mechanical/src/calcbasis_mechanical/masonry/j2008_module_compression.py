"""mechanical/J-2008 — compression of a concrete module wall (CJJ/T 230)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import cjj230, missing, overloaded, scope_error

CALC_ID = "mechanical/J-2008"


def _formula(v, ctx):
    h = v["thickness"]
    area = v["width"] * h / 1000.0
    offset = 1000.0 * v["moment"] / v["force"]
    share, slender = offset / h, 1000.0 * v["height"] / h
    if share > 0.475 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the eccentricity of {offset:.4g} mm is above 0.95·y = {0.475 * h:.4g} mm.",
            "Use a thicker wall or reinforced masonry, mechanical/J-3309.",
        )
    if slender > 22.0 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, "the slenderness is above 22, where the table of the code ends.", "Use a thicker wall."
        )
    axial = 1.0
    if slender <= 3.0:
        factor = 1.0 / (1.0 + 12.0 * share**2)
    else:
        axial = 1.0 / (1.0 + 0.0015 * slender**2)
        whole = share + math.sqrt((1.0 / axial - 1.0) / 12.0)
        factor = 1.0 / (1.0 + 12.0 * whole**2 * (1.0 + 6.0 * share * (share - 0.2)))
    out = {
        "capacity": factor * v["strength"] * area,
        "factor": factor,
        "axial_factor": axial,
        "slenderness": slender,
        "eccentricity": offset,
        "edge_ratio": 2.0 * share,
    }
    if share > 0.35 * (1.0 + 1e-9):
        if v["bed_flexure"] is None:
            raise missing(
                CALC_ID,
                "above 0.7·y the wall needs its bending tensile strength.",
                "Give bed_flexure from mechanical/J-1010.",
            )
        out["tension_capacity"] = v["bed_flexure"] * area / (6.0 * share - 1.0)
        out["capacity"] = min(out["capacity"], out["tension_capacity"])
    out["utilization"] = overloaded(v, ctx, out["capacity"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compression of a concrete module wall (CJJ/T 230)",
        version="1.0.0",
        summary="Load that a plain wall of filled concrete modules carries with its slenderness and an eccentricity up to 0.95 of the distance from the axis to the edge, as in the walls of buried channels.",
        keywords=(
            "compression",
            "eccentric load",
            "buried channel wall",
            "slenderness",
            "受压承载力",
            "偏心受压",
            "轴向力影响系数",
            "排水管渠侧墙",
            "concrete module masonry",
            "drainage works",
            "混凝土模块砌体",
            "排水工程",
            "CJJ/T 230",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param("force", "Design axial force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "moment",
                "Design moment out of the plane of the wall.",
                unit="kN*m",
                symbol="M",
                required=False,
                default=0.0,
                default_reason="load in the axis",
                hard_min=0.0,
            ),
            Param(
                "thickness", "Thickness h of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "width",
                "Width of the section.",
                unit="mm",
                symbol="b",
                required=False,
                default=1000.0,
                default_reason="one metre of wall",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height", "Effective height of the wall.", unit="m", symbol="H_0", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "strength",
                "Design compressive strength of the module masonry with the factor γ_a, from mechanical/J-1010.",
                unit="MPa",
                symbol="f_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bed_flexure",
                "Design bending tensile strength across the bed joints. Needed when the eccentricity is above 0.7·y.",
                unit="MPa",
                symbol="f_tm",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Load that the section carries at this eccentricity.", "kN", "N_u"),
            Output("factor", "Factor φ for slenderness and eccentricity.", "1", "φ"),
            Output("axial_factor", "Factor φ_0 for slenderness alone.", "1", "φ_0"),
            Output("slenderness", "Slenderness β = H_0/h.", "1", "β"),
            Output("eccentricity", "Eccentricity M/N.", "mm", "e"),
            Output("edge_ratio", "Eccentricity over the distance y from the axis to the edge.", "1", "r_y"),
            Output("tension_capacity", "Load at which the edge in tension cracks. Only above 0.7·y.", "kN", "N_t"),
        ),
        formulas=(
            "N ≤ φ·f_g·A",
            "φ = 1/{1 + 12·[e/h + √((1/φ_0 - 1)/12)]²·[1 + 6·(e/h)·(e/h - 0.2)]}, φ_0 = 1/(1 + 0.0015·β²)",
            "β ≤ 3: φ = 1/(1 + 12·(e/h)²)",
            "0.7·y < e ≤ 0.95·y: N ≤ f_tm·A/(6·e/h - 1)",
        ),
        assumptions=(
            "Rectangular section, mortar M7.5 or stronger.",
            "Above 0.7·y both limits are checked: compression with φ, and cracking of the edge in tension.",
        ),
        limitations=(
            "Follows CJJ/T 230-2015, for buried channels, manholes and tanks of drainage works. Look for a later edition before you build.",
            "This code allows more eccentricity than GB 50003, which stops at 0.6·y. It does so for thick walls of buried works with a small axial load, not for buildings.",
            "A T-shaped section needs its own properties and is not covered.",
        ),
        sources=(cjj230("5.3.1, 5.3.2, C.0.1", "Equations 5.3.1 to 5.3.2-4 and C.0.1-1 to C.0.1-3 for the factor φ."),),
        related=(
            "mechanical/J-1010",
            "mechanical/J-2001",
            "mechanical/J-3309",
        ),
        formula=_formula,
    )
)
