"""mechanical/J-2504 — panel and curtain walls under lateral load (IS 1905)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_MORTAR, IS_SCOPE, IS_UNIT_STRENGTH, is1905, is_tension, on_line, scope_error

CALC_ID = "mechanical/J-2504"


_RATIOS = (0.30, 0.50, 0.75, 1.00, 1.25, 1.50, 1.75)
_DIVISORS = {  # Tables 13 and 14
    "three": (25.0, 18.0, 14.0, 12.0, 11.0, 10.5, 10.0),
    "four": (72.0, 36.0, 24.0, 18.0, 15.0, 13.0, 12.0),
}


def _formula(v, ctx):
    length, height, mortar = v["length"], v["height"], v["mortar"]
    ratio, load = height / length, v["pressure"] * length * height
    sideways, divisor = True, 8.0
    if v["edges"] == "upright":
        sideways = False
    elif ratio < 0.30 * (1.0 - 1e-9):
        if v["edges"] == "three":
            raise scope_error(
                CALC_ID, "below a height of 0.3 lengths this is a free-standing wall.", "Use mechanical/J-2503."
            )
        sideways = False
    elif ratio <= 1.75 * (1.0 + 1e-9):
        shares = [1.0 / n for n in _DIVISORS[v["edges"]]]
        divisor = 1.0 / on_line(tuple(zip(_RATIOS, shares, strict=True)), ratio)
    moment = load * length / (divisor * height) if sideways else load * height / (8.0 * length)
    stress = 6000.0 * moment / v["thickness"] ** 2
    strong = mortar in ("H1", "H2", "M1")
    if sideways:
        allowed = 0.14 if strong else 0.10 if mortar == "M2" else 0.0
        if v["unit_strength"] < (10.0 if strong else 7.5):
            allowed = 0.0
    else:
        allowed = is_tension(mortar, False)
    if allowed == 0.0:
        raise scope_error(
            CALC_ID,
            "the code permits no tension with this mortar or these units.",
            "Use mortar M2 or better, with units of 7.5 MPa (M2) or 10 MPa (M1 and better) for walls that span sideways.",
        )
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("overstressed", "The tension is above the permissible stress. Use a thicker wall or a shorter span.")
    return {
        "utilization": stress / allowed,
        "moment": moment,
        "stress": stress,
        "permissible_tension": allowed,
        "divisor": divisor,
        "sideways": 1.0 if sideways else 0.0,
        "total_load": load,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Panel and curtain walls under lateral load (IS 1905)",
        version="1.0.0",
        summary="Bending moment and stress in a panel wall under wind that is held at top and bottom, on three edges or on four edges, with the permissible tension of the masonry.",
        keywords=(
            "panel wall",
            "curtain wall",
            "lateral load",
            "non-load-bearing wall",
            "flexural tension",
            "板墙",
            "非承重墙",
            "侧向荷载",
            "弯曲受拉",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "edges",
                "upright: held at top and bottom, tall windows at the sides. three: free top. four: held on all edges.",
                kind="choice",
                choices=("upright", "three", "four"),
            ),
            Param(
                "pressure",
                "Wind or other lateral pressure, without load factor.",
                unit="kPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the panel.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "height",
                "Height of the panel between supports.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            IS_MORTAR,
            IS_UNIT_STRENGTH,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("moment", "Bending moment per metre of wall.", "kN*m/m", "M"),
            Output("stress", "Tension from bending.", "MPa", "f_t"),
            Output("permissible_tension", "Permissible tension in this direction.", "MPa", "F_t"),
            Output("divisor", "Divisor n of the moment P·L/n or P·H/n.", "1", "n"),
            Output("sideways", "1 when the wall spans sideways, 0 when it spans upright.", "1", "d_s"),
            Output("total_load", "Load on the whole panel.", "kN", "P"),
        ),
        formulas=(
            "P = p·L·H",
            "M·H = P·L/n sideways, M·L = P·H/8 upright",
            "f_t = 6·M/t²",
        ),
        assumptions=(
            "The strength across the bed joints is half of that along them, as in the tables of the code.",
            "The moments between two ratios of the tables are interpolated.",
            "The weight of the wall does not count.",
        ),
        limitations=(
            IS_SCOPE,
            "The code calls these methods approximate. Not for walls with large openings.",
            "The supports must carry the reaction of the panel.",
        ),
        sources=(
            is1905("5.4.2, 5.5.5, Appendix D", "Moments of D-1.1 with Tables 13 and 14, and the permissible tension."),
        ),
        related=(
            "mechanical/J-1109",
            "mechanical/J-2503",
            "mechanical/J-2404",
        ),
        formula=_formula,
    )
)
