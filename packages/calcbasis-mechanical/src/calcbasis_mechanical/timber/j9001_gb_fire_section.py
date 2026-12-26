"""mechanical/J-9001 — charring and residual timber section (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, scope_error

CALC_ID = "mechanical/J-9001"


_SIDES = {"three": (2.0, 1.0), "four": (2.0, 2.0), "bottom": (0.0, 1.0), "corner": (1.0, 1.0), "deck": (2.0 / 3.0, 1.0)}


def _formula(v, ctx):
    char = 1.2 * v["charring_rate"] * v["time"] ** 0.813
    sides, faces = _SIDES[v["exposure"]]
    width, depth = v["width"] - sides * char, v["depth"] - faces * char
    if width <= 0.0 or depth <= 0.0:
        raise scope_error(CALC_ID, "the fire leaves no section.", "Use a larger section or a protection.")
    return {
        "char_depth": char,
        "residual_width": width,
        "residual_depth": depth,
        "residual_area": width * depth,
        "residual_modulus": width * depth**2 / 6.0,
        "residual_inertia": width * depth**3 / 12.0,
        "area_ratio": width * depth / (v["width"] * v["depth"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Charring and residual timber section (GB 50005)",
        version="1.0.0",
        summary="Effective depth of char after a fire of up to two hours and the section that is left, for fire on one to four sides.",
        keywords=(
            "charring",
            "char depth",
            "residual section",
            "fire resistance",
            "炭化",
            "有效炭化层厚度",
            "剩余截面",
            "耐火极限",
            "GB 50005",
            "timber",
            "fire",
            "木结构",
            "抗火",
        ),
        inputs=(
            Param(
                "time",
                "Required fire resistance.",
                unit="h",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "width",
                "Width of the section before the fire.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the section before the fire.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exposure",
                "three: both sides and the bottom. four: all sides. bottom: from below only. corner: one side and the bottom. deck: planks with square edges, a third of the rate on both sides.",
                kind="choice",
                choices=("three", "four", "bottom", "corner", "deck"),
                required=False,
                default="three",
                default_reason="beam under a floor",
            ),
            Param(
                "charring_rate",
                "Nominal rate of charring over one hour.",
                unit="mm/h",
                symbol="β_n",
                required=False,
                default=38.0,
                default_reason="softwood",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("char_depth", "Effective depth of char.", "mm", "d_ef"),
            Output("residual_width", "Width that is left.", "mm", "b_r"),
            Output("residual_depth", "Depth that is left.", "mm", "h_r"),
            Output("residual_area", "Area that is left.", "mm**2", "A_r"),
            Output("residual_modulus", "Section modulus that is left.", "mm**3", "W_r"),
            Output("residual_inertia", "Moment of inertia that is left.", "mm**4", "I_r"),
            Output("area_ratio", "Area that is left over the area before.", "1", "r"),
        ),
        formulas=(
            "d_ef = 1.2·β_n·t^0.813 (t in h)",
            "three sides: b_r = b - 2·d_ef, h_r = h - d_ef",
            "four sides: b_r = b - 2·d_ef, h_r = h - 2·d_ef",
            "A_r = b_r·h_r, W_r = b_r·h_r²/6",
        ),
        assumptions=(
            "Bare timber in the standard fire. The factor 1.2 covers the rounded corners and the hot layer below the char.",
        ),
        limitations=(
            GB_SCOPE,
            "Fire resistance up to 2 h. The rate of 38 mm/h is for softwood; the standard gives none for hardwood.",
            "Joints must last as long as the members they connect (10.1.6).",
        ),
        sources=(gb50005("10.1.2, 10.1.4, 10.1.7, 10.2.5", "Equation 10.1.4 and the shape of the section."),),
        related=(
            "mechanical/J-9002",
            "mechanical/J-9005",
            "mechanical/J-9006",
        ),
        formula=_formula,
    )
)
