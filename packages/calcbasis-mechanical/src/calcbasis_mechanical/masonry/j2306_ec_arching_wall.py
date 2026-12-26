"""mechanical/J-2306 — wall that arches between supports under lateral load (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, en1996, scope_error

CALC_ID = "mechanical/J-2306"


def _formula(v, ctx):
    thickness = v["wall_thickness"]
    slenderness = 1000.0 * v["span"] / thickness
    rise = 0.9 * thickness - v["deflection"]
    if rise <= 0.0:
        raise scope_error(CALC_ID, "the deflection uses up the rise of the arch.", "Use a thicker wall.")
    capacity = 1000.0 * v["strength"] / slenderness**2 * rise / (0.9 * thickness)
    if v["vertical_stress"] < 0.1 or slenderness > 20.0 * (1.0 + 1e-9):
        ctx.warn(
            "outside_conditions", "The equation needs a vertical stress of at least 0.1 MPa and a slenderness up to 20."
        )
    if v["load"] > capacity:
        ctx.warn("overloaded", "The lateral load is above what the arch carries.")
    return {
        "utilization": v["load"] / capacity,
        "capacity": capacity,
        "thrust": 0.15 * v["strength"] * thickness,
        "rise": rise,
        "slenderness": slenderness,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wall that arches between supports under lateral load (Eurocode 6)",
        version="1.0.0",
        summary="Lateral load that a masonry wall carries as a flat arch in its thickness, and the thrust on the supports.",
        keywords=(
            "arching",
            "arch action",
            "infill wall",
            "lateral load",
            "arch thrust",
            "拱作用",
            "填充墙",
            "平面外承载力",
            "顶紧",
            "拱推力",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param("load", "Design lateral load.", unit="kPa", symbol="W_Ed", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wall_thickness",
                "Thickness of the wall without recessed joints.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span",
                "Length or height of the wall in the direction of the arch.",
                unit="m",
                symbol="l_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_DESIGN_STRENGTH,
            Param("vertical_stress", "Design vertical stress in the wall.", unit="MPa", symbol="σ_d", hard_min=0.0),
            Param(
                "deflection",
                "Deflection of the arch under the load. It counts for walls longer than 25 times the thickness.",
                unit="mm",
                symbol="d_a",
                required=False,
                default=0.0,
                default_reason="the code allows zero up to 25 thicknesses",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Design lateral load that the arch carries.", "kPa", "q_lat"),
            Output("thrust", "Largest arch thrust per metre on the supports.", "kN/m", "N_ad"),
            Output("rise", "Rise of the arch.", "mm", "r"),
            Output("slenderness", "Span over thickness.", "1", "l_a/t"),
        ),
        formulas=(
            "r = 0.9·t − d_a",
            "N_ad = 1.5·f_d·t/10",
            "q_lat = f_d·(t/l_a)²·r/(0.9·t)",
            "u = W_Ed/q_lat",
        ),
        assumptions=(
            "Three hinges form, and each bears on a tenth of the thickness.",
            "The wall is built tight against supports that do not give way.",
            "With a deflection the load goes down in step with the rise.",
        ),
        limitations=(
            EC_SCOPE,
            "The supports must carry the thrust; check them on their own.",
            "Shrinkage or a gap under the beam above can take the arch away.",
            "Chases near the line of thrust are not covered.",
        ),
        sources=(en1996("6.3.2", "Equations 6.17 to 6.19 and the conditions in (7)."),),
        related=(
            "mechanical/J-2404",
            "mechanical/J-2411",
            "mechanical/J-2406",
        ),
        formula=_formula,
    )
)
