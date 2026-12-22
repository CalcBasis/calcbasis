"""mechanical/L-3009 — reference height z_e of windward walls, EN 1991-1-4 7.2.2(1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import en1991_1_4, length

CALC_ID = "mechanical/L-3009"


def reference_height(h: float, b: float, z: float, strips: int) -> float:
    """Figure 7.4: height at which q_p is taken for a point z on the windward wall."""
    if h <= b:
        return h
    if z <= b:
        return b
    if h <= 2.0 * b or z > h - b:
        return h
    strip = (h - 2.0 * b) / strips
    return b + strip * max(1, math.ceil((z - b) / strip - 1e-9))


def _formula(v, ctx):
    h, b, z, n = v["building_height"], v["building_width"], v["level"], int(v["strips"])
    if z > h:
        raise CalcError("out_of_scope", f"{CALC_ID}: the level is above the building height.", hint="Give z ≤ h.")
    parts = 1 if h <= b else 2 if h <= 2.0 * b else 2 + n
    out = {"reference_height": reference_height(h, b, z, n), "parts": parts}
    if parts > 2:
        out["strip_height"] = (h - 2.0 * b) / n
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reference height of windward walls (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Reference height z_e for the velocity pressure at a level of the windward wall (zone D) of a "
            "rectangular building by EN 1991-1-4 Figure 7.4: one part up to h = b, two parts up to 2b, and above "
            "that a bottom part b, a top part b and horizontal strips between."
        ),
        keywords=(
            "EN 1991-1-4",
            "reference height",
            "ze",
            "windward wall",
            "pressure profile",
            "欧标参考高度",
            "沿高度风压分布",
            "迎风墙",
        ),  # fmt: skip
        inputs=(
            length("building_height", "Height of the building.", "h"),
            length("building_width", "Crosswind width of the building.", "b"),
            length("level", "Level on the wall, above ground.", "z", zero=True),
            Param(
                "strips",
                "Number of equal strips in the middle region (h > 2b).",
                symbol="n",
                hard_min=1.0,
                hard_max=200.0,
                whole=True,
                default=1.0,
                default_reason="One strip is the safe choice; the code leaves the strip height open.",
            ),  # fmt: skip
        ),
        outputs=(
            Output("reference_height", "Reference height at the level.", "m", "z_e"),
            Output("parts", "Number of parts the wall is divided into.", "1", "N"),
            Output("strip_height", "Height of a strip in the middle region.", "m", "h_strip"),
        ),
        formulas=(
            "h ≤ b: z_e = h",
            "b < h ≤ 2b: z_e = b up to z = b, then h",
            "h > 2b: z_e = b at the bottom, the top of each strip between, h over the top b",
        ),
        assumptions=("The velocity pressure is uniform over each part; z_e is the upper edge of the part.",),
        limitations=(
            "Windward wall only. For side and leeward walls the recommended reference height is the building height.",
        ),
        sources=(
            en1991_1_4(
                "7.2.2(1), Figure 7.4", "Division of the windward wall into parts by h/b; z_e is the top of each part."
            ),  # fmt: skip
        ),
        related=("mechanical/L-3005", "mechanical/L-3102", "mechanical/L-3111"),
        formula=_formula,
    )
)
