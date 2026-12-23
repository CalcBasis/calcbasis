"""mechanical/C-1308 — Load spread below a footing: 2 to 1, spread angle and elastic theory."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import fhwa_soils, gb50007, positive
from ._ground import corner

CALC_ID = "mechanical/C-1308"


def _formula(v, ctx):
    p, b, length, z = v["pressure"], v["width"], v["length"], v["depth"]
    load = p * b * length
    half = load / ((b + z) * (length + z))
    spread = 2.0 * z * math.tan(math.radians(v["spread_angle"]))
    angle = load / ((b + spread) * (length + spread))
    centre = 4.0 * p * corner(b / 2.0, length / 2.0, z)
    return {
        "stress_2_to_1": half,
        "stress_angle": angle,
        "centre_stress": centre,
        "corner_stress": p * corner(b, length, z),
        "centre_ratio": centre / half,
        "load": load,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Load spread below a footing: 2 to 1, spread angle and elastic theory",
        version="1.0.0",
        summary="Mean stress at a depth from the simple rule that a load spreads 2 to 1 and from a chosen spread angle, beside the elastic stress below the centre and below the corner.",
        keywords=(
            "2:1 method",
            "load spread",
            "stress distribution angle",
            "approximate stress",
            "2:1扩散法",
            "压力扩散角",
            "附加应力",
            "基础下应力",
        ),
        inputs=(
            positive("pressure", "Even pressure that the load adds at the base.", "kPa", "p_0"),
            positive("width", "Side of the loaded area.", "m", "b"),
            positive("length", "Other side of the loaded area.", "m", "l"),
            positive("depth", "Depth below the base.", "m", "z"),
            Param(
                "spread_angle",
                "Angle between the vertical and the edge of the spread load. GB 50007, Table 5.2.7, gives 6° to 30°.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=45.0,
            ),
        ),
        outputs=(
            Output("stress_2_to_1", "Mean stress with a spread of 2 to 1.", "kPa", "σ_21"),
            Output("stress_angle", "Mean stress with the chosen angle.", "kPa", "σ_θ"),
            Output("centre_stress", "Elastic stress below the centre.", "kPa", "σ_c"),
            Output("corner_stress", "Elastic stress below a corner.", "kPa", "σ_k"),
            Output("centre_ratio", "Elastic centre stress over the 2 to 1 stress.", "1", "r"),
            Output("load", "Load on the area.", "kN", "N"),
        ),
        formulas=(
            "N = p_0·b·l",
            "σ_21 = N/[(b + z)·(l + z)]",
            "σ_θ = N/[(b + 2z·tan θ)·(l + 2z·tan θ)]",
            "σ_c = 4·α(b/2, l/2, z)·p_0, σ_k = α(b, l, z)·p_0, α as in C-1303",
            "r = σ_c/σ_21",
        ),
        assumptions=("The spread rules put an even stress on the wider area and none outside it.",),
        limitations=(
            SCOPE,
            "The spread rules give a mean value. The stress below the centre is higher, so a settlement from the mean value is too small near the surface.",
            "For the check of a weak layer to GB 50007 use mechanical/C-2105, which takes the angle from the code.",
        ),
        sources=(
            fhwa_soils("8.5.3, Example 8-3", "Spread of 2 to 1 for the settlement of a clay layer."),
            gb50007("5.2.7", "Spread angle for a weak layer."),
        ),
        related=(
            "mechanical/C-1303",
            "mechanical/C-2105",
            "mechanical/C-3105",
        ),
        formula=_formula,
    )
)
