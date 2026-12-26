"""mechanical/J-8403 — wheel load on a laminated timber deck (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_BRIDGE_SCOPE, en1995_bridge

CALC_ID = "mechanical/J-8403"


_EXTRA = {  # Table 5.3, mm
    "nail_laminated": 100.0,
    "stress_laminated": 300.0,
    "glued_laminated": 300.0,
    "cross_laminated": 500.0,
}


def _formula(v, ctx):
    depth, pavement = v["deck_depth"], v["pavement_thickness"]
    # Table 5.2: 45° in the pavement, along the grain and in cross-laminated decks, 15° across laminations
    across = 1.0 if v["deck"] == "cross_laminated" else math.tan(math.radians(15.0))
    width = v["wheel_width"] + 2.0 * pavement + depth * across
    length = v["wheel_length"] + 2.0 * pavement + depth
    strip = width + _EXTRA[v["deck"]]
    out = {"effective_width": strip, "middle_width": width, "middle_length": length}
    if v["wheel_load"] is not None:
        out["pressure"] = 1e6 * v["wheel_load"] / (width * length)
        if v["span"] is not None:
            spread = min(length / 1000.0, v["span"])
            total = v["wheel_load"] * spread / (length / 1000.0)
            out["moment"] = total * (2.0 * v["span"] - spread) / 8.0
            out["bending_stress"] = 6e6 * out["moment"] / (strip * depth**2)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wheel load on a laminated timber deck (Eurocode 5)",
        version="1.0.0",
        summary="Spreads a wheel load through the pavement to the middle of a laminated timber deck and gives the width of the strip that carries it as a beam.",
        keywords=(
            "laminated deck",
            "wheel load",
            "dispersion angle",
            "effective width",
            "叠合木桥面板",
            "轮压",
            "扩散角",
            "有效宽度",
            "EN 1995-2",
            "timber bridge",
            "木桥",
            "Eurocode 5",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "deck",
                "Kind of deck plate.",
                kind="choice",
                choices=("nail_laminated", "stress_laminated", "glued_laminated", "cross_laminated"),
            ),
            Param(
                "deck_depth", "Depth of the timber deck.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "pavement_thickness",
                "Thickness of the pavement and of boards or planks on the deck.",
                unit="mm",
                symbol="t_p",
                required=False,
                default=0.0,
                default_reason="wheels on the timber",
                hard_min=0.0,
            ),
            Param(
                "wheel_width",
                "Width of the loaded area across the laminations.",
                unit="mm",
                symbol="b_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wheel_length",
                "Length of the loaded area along the laminations.",
                unit="mm",
                symbol="l_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wheel_load",
                "Wheel load.",
                unit="kN",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span",
                "Span of the deck, for the moment with the wheel in the middle.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("effective_width", "Width of the strip that carries the load as a beam.", "mm", "b_ef"),
            Output("middle_width", "Loaded width in the middle of the deck, across the laminations.", "mm", "b_m"),
            Output("middle_length", "Loaded length in the middle of the deck, along the laminations.", "mm", "l_m"),
            Output("pressure", "Pressure in the middle of the deck.", "kPa", "p"),
            Output("moment", "Largest bending moment of the strip.", "kN*m", "M"),
            Output("bending_stress", "Bending stress of the strip.", "MPa", "σ_m"),
        ),
        formulas=(
            "b_m = b_w + 2·t_p + h·tan β_90",
            "l_m = l_w + 2·t_p + h",
            "b_ef = b_m + a, a = 0.1 m (nailed), 0.3 m (stressed or glued), 0.5 m (cross-laminated)",
            "p = Q/(b_m·l_m), M = Q·(2·l - l_m)/8, σ_m = 6·M/(b_ef·h²)",
        ),
        assumptions=(
            "The laminations run along the span.",
            "The spread in the timber goes down to the middle of the deck, half of its depth.",
            "For the moment the strip rests on two hinged supports and the wheel stands in the middle.",
        ),
        limitations=(
            EC5_BRIDGE_SCOPE,
            "Near a free edge less width is there to spread the load: use only the width that exists.",
            "Wheels that stand closer than the effective width overlap. Add their loads on the common strip.",
            "For decks with concrete on the timber the table gives a = 0.6 m; design those as composite decks (mechanical/J-8401).",
        ),
        sources=(en1995_bridge("5.1.2 and 5.1.3", "Tables 5.2 and 5.3 and equation 5.1."),),
        related=(
            "mechanical/J-8404",
            "mechanical/J-8405",
            "mechanical/J-6403",
        ),
        formula=_formula,
    )
)
