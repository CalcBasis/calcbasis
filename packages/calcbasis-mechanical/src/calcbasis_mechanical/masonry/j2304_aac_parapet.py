"""mechanical/J-2304 — parapets and balcony walls of aerated concrete blocks (JGJ/T 17)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import jgj17, missing

CALC_ID = "mechanical/J-2304"


_LIMITS = {"6": 8.0, "7": 6.0, "8": 4.0, "9": 2.0}  # Table 5.3.6


def _formula(v, ctx):
    limit, ratio = _LIMITS[v["intensity"]], 1000.0 * v["height"] / v["thickness"]
    out = {
        "limit_use": ratio / limit,
        "ratio": ratio,
        "limit": limit,
        "tallest": limit * v["thickness"] / 1000.0,
        "least_thickness": 1000.0 * v["height"] / limit,
    }
    if v["load"] is not None:
        if v["bed_strength"] is None:
            raise missing(
                CALC_ID, "the check at the foot needs the strength across the bed joints.", "Give bed_strength."
            )
        out["moment"] = v["load"] * v["height"] ** 2 / 2.0
        out["bending_use"] = out["moment"] * 6000.0 / (v["bed_strength"] * v["thickness"] ** 2)
        if out["bending_use"] > 1.0 + 1e-9:
            ctx.warn("overloaded", "The foot of the wall cracks under this load.")
    elif ratio > limit * (1.0 + 1e-9):
        ctx.warn(
            "check_needed",
            "The wall is above the limit. The code asks for a seismic check: give load and bed_strength.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Parapets and balcony walls of aerated concrete blocks (JGJ/T 17)",
        version="1.0.0",
        summary="Height to thickness limit of a free-standing parapet or balcony wall of aerated concrete blocks in earthquake regions, with the bending check at its foot when the limit is passed.",
        keywords=(
            "parapet",
            "balcony wall",
            "cantilever wall",
            "height to thickness",
            "autoclaved aerated concrete",
            "女儿墙",
            "阳台栏板",
            "悬臂墙",
            "高厚比限值",
            "加气混凝土砌块",
            "抗震设防烈度",
            "女儿墙高度",
            "加气块女儿墙",
            "女儿墙最高多高",
            "masonry",
            "砌体结构",
            "JGJ/T 17",
        ),
        inputs=(
            Param("intensity", "Seismic fortification intensity.", kind="choice", choices=("6", "7", "8", "9")),
            Param("height", "Free height of the wall.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "load",
                "Design load on the face from earthquake or wind, for the check at the foot.",
                unit="kPa",
                symbol="q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bed_strength",
                "Design bending tensile strength across the bed joints, with any seismic factor. Needed with load.",
                unit="MPa",
                symbol="f_tm",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("limit_use", "Height ratio over its limit. No seismic check is needed up to 1.", "1", "u_H"),
            Output("ratio", "Height over thickness.", "1", "H/h"),
            Output("limit", "Limit of the ratio.", "1", "β_max"),
            Output("tallest", "Height at the limit.", "m", "H_max"),
            Output("least_thickness", "Thickness at the limit.", "mm", "h_min"),
            Output("moment", "Moment at the foot, for one metre.", "kN*m", "M"),
            Output("bending_use", "Bending stress at the foot over the strength.", "1", "u_M"),
        ),
        formulas=(
            "H/h ≤ 8, 6, 4, 2 for intensity 6, 7, 8, 9",
            "M = q·H²/2 ≤ f_tm·h²/6",
        ),
        assumptions=("Free top, no posts and no reinforcement. The own weight, which would help, is left out.",),
        limitations=(
            "Follows JGJ/T 17-2020. GB 55007-2021 goes first where the two differ.",
            "A wall within the limit still has to stand up to wind and to people who lean on it.",
            "GB/T 50011 allows parapets without anchorage only up to 0.5 m at intensity 6 to 8, away from entrances.",
        ),
        sources=(
            jgj17("5.3.6, Table 5.3.6", "Limits of the ratio, and the seismic check above them."),
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Bending at the foot",
                note="M = q·H²/2 for a strip of one metre fixed at its foot.",
            ),
        ),
        related=(
            "mechanical/J-2303",
            "mechanical/J-2503",
            "mechanical/J-1009",
        ),
        formula=_formula,
    )
)
