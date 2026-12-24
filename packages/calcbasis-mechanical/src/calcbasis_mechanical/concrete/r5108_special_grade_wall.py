"""mechanical/R-5108 — Concrete wall of the special seismic grade (JGJ 3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    crushing,
    jgj3,
)
from ._wall import EDGE_COVER, GAMMA, GEOMETRY, SCOPE_WALL, SLOPE, ZONE, effective_length, shear_limit

CALC_ID = "mechanical/R-5108"


def _formula(v, ctx):
    h0 = effective_length(v, CALC_ID)
    bottom = v["zone"] == "bottom"
    b, d, layers = v["thickness"], v["bar_diameter"], v["layers"]
    bend, push = (1.1, 1.9) if bottom else (1.3, 1.4)
    shear = push * v["shear"]
    limit = (
        shear_limit(v["shear_span_ratio"], True)
        * crushing(v["concrete"])
        * CONCRETE[v["concrete"]][0]
        * b
        * h0
        / GAMMA
        / 1000.0
    )
    ratio = 0.0040 if bottom else 0.0035
    area = layers * math.pi * d**2 / 4.0
    spacing = min(area / (ratio * b), 300.0)
    result = {
        "design_moment": bend * v["moment"],
        "design_shear": shear,
        "moment_factor": bend,
        "shear_factor": push,
        "section_limit": limit,
        "utilization": 100.0 * shear / limit,
        "least_ratio": 100.0 * ratio,
        "needed_steel": 1000.0 * ratio * b,
        "largest_spacing": spacing,
    }
    confined = v["end_kind"] == "confined"
    share = 1.4 if confined else 1.2
    result |= {
        "end_ratio": share,
        "end_steel": max(share / 100.0 * v["end_area"], 8.0 * math.pi * 16.0**2 / 4.0 if confined else 0.0),
    }
    if confined:
        if v["axial_ratio"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a confined end needs axial_ratio.",
                hint="Axial force ratio of the wall under gravity (mechanical/R-5102).",
            )
        value = 1.2 * (0.20 if v["axial_ratio"] > 0.3 else 0.12)
        fc = max(CONCRETE[v["concrete"]][0], CONCRETE["C35"][0])
        result |= {"tie_value": value, "tie_volume": 100.0 * value * fc / STEEL[v["tie_steel"]][1]}
    if shear > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The shear force is above the limit of the section (7.2.7). The wall must be thicker or longer, or the concrete stronger.",
        )
    if layers < (2 if b <= 400.0 else 3 if b <= 700.0 else 4):
        ctx.warn("too_few_layers", "A wall this thick needs more layers of bars (7.2.3).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete wall of the special seismic grade (JGJ 3)",
        version="1.0.0",
        summary="Design moment and shear force, spread bars and end bars of a wall of the special seismic grade in a tall building, to JGJ 3-2010, 3.10.5.",
        keywords=(
            "special seismic grade",
            "shear wall",
            "design shear force",
            "edge member",
            "tube wall",
            "tall building",
            "特一级剪力墙",
            "特一级筒体",
            "特一级",
            "约束边缘构件",
            "构造边缘构件",
            "分布钢筋",
        ),
        inputs=(
            ZONE,
            not_negative("moment", "Moment of the load combination, before any factor.", "kN*m", "M_w"),
            positive("shear", "Shear force of the load combination, before any factor.", "kN", "V_w"),
            *GEOMETRY,
            EDGE_COVER,
            SLOPE,
            CONCRETE_GRADE,
            positive("bar_diameter", "Diameter of the spread bars.", "mm", "d"),
            Param(
                "layers",
                "Number of layers of these bars.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                default=2,
                default_reason="a wall up to 400 mm",
            ),
            Param(
                "end_kind",
                "confined: ends of the bottom zone and the storey above it. ordinary: all other ends.",
                kind="choice",
                choices=("confined", "ordinary"),
            ),
            positive(
                "end_area",
                "Area of the end of the wall that holds the vertical bars (mechanical/R-5103 or mechanical/R-5104).",
                "mm**2",
                "A_c",
            ),
            positive(
                "axial_ratio", "Axial force ratio of the wall under gravity. For a confined end.", "1", "μ_N", False
            ),
            Param(
                "tie_steel",
                "Grade of the ties.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade of ties",
            ),
        ),
        outputs=(
            Output("design_moment", "Design moment.", "kN*m", "M"),
            Output("design_shear", "Design shear force.", "kN", "V"),
            Output("moment_factor", "Factor on the moment.", "1", "k_M"),
            Output("shear_factor", "Factor on the shear force.", "1", "k_V"),
            Output("section_limit", "Largest shear force of the section.", "kN", "V_max"),
            Output("utilization", "Design shear force over this limit.", "percent", "η"),
            Output("least_ratio", "Least ratio of the vertical and of the horizontal spread bars.", "percent", "ρ_min"),
            Output("needed_steel", "Spread bars needed for each metre, all layers.", "mm**2/m", "a_min"),
            Output("largest_spacing", "Largest spacing of these bars.", "mm", "s_max"),
            Output("end_ratio", "Least ratio of the vertical bars in the end of the wall.", "percent", "ρ_e"),
            Output("end_steel", "Least area of these bars.", "mm**2", "A_e"),
            Output("tie_value", "Characteristic value of the ties in a confined end.", "1", "λ_v"),
            Output("tie_volume", "Least volume of these ties.", "percent", "ρ_v"),
        ),
        formulas=(
            "bottom zone: M = 1.1·M_w, V = 1.9·V_w",
            "above it: M = 1.3·M_w, V = 1.4·V_w",
            "V_max = k_s·β_c·f_c·b_w·h_w0/γ_RE, k_s = 0.20 for λ > 2.5, else 0.15, γ_RE = 0.85",
            "ρ_min = 0.40 % in the bottom zone, 0.35 % above it, a_min = ρ_min·b_w",
            "s_max = min(n·π·d²/(4·a_min), 300 mm)",
            "confined end: A_e = 1.4 % of A_c, at least 8 bars of 16 mm; other ends 1.2 %",
            "λ_v = 1.2·0.12, or 1.2·0.20 for μ_N > 0.3; ρ_v = λ_v·f_c/f_yv, f_c at least that of C35",
        ),
        assumptions=("The forces come from an elastic analysis of the whole building.",),
        limitations=(
            SCOPE_WALL,
            "Only for the special seismic grade, the strictest of JGJ 3-2010.",
            "Not for intensity 9.",
            "Coupling beams follow the rules of grade one.",
            "In the bottom zone of walls beside open storeys JGJ 3 advises steel sections in the ends of the wall.",
            "All other rules are those of grade one, see mechanical/R-5103 to mechanical/R-5105.",
        ),
        sources=(
            jgj3("3.10.5", "Special grade: walls and tubes."),
            jgj3("7.2.7", "Limit of the section."),
            jgj3("7.2.15", "Confined ends of walls."),
        ),
        related=(
            "mechanical/R-5003",
            "mechanical/R-5004",
            "mechanical/R-5103",
            "mechanical/R-5105",
        ),
        formula=_formula,
    )
)
