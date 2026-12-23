"""mechanical/C-1303 — Stress in the ground from an evenly loaded rectangle."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, is8009, positive
from ._ground import below_point, corner

CALC_ID = "mechanical/C-1303"


def _formula(v, ctx):
    p, b, length, z = v["pressure"], v["width"], v["length"], v["depth"]
    factor = below_point((v["offset_x"], v["offset_y"], b, length), z)
    centre = 4.0 * corner(b / 2.0, length / 2.0, z)
    edge = corner(b, length, z)
    return {
        "stress": factor * p,
        "stress_factor": factor,
        "centre_stress": centre * p,
        "corner_stress": edge * p,
        "corner_factor": edge,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stress in the ground from an evenly loaded rectangle",
        version="1.0.0",
        summary="Vertical stress at any point below or beside an evenly loaded rectangle on elastic ground, by adding corner values, as in GB 50007, Appendix K.",
        keywords=(
            "corner method",
            "stress below footing",
            "Boussinesq rectangle",
            "Newmark",
            "附加应力系数",
            "角点法",
            "矩形均布荷载",
            "附录K",
            "GB 50007",
        ),
        inputs=(
            positive("pressure", "Even pressure that the load adds at the base.", "kPa", "p_0"),
            positive("width", "Side of the loaded area.", "m", "b"),
            positive("length", "Other side of the loaded area.", "m", "l"),
            positive("depth", "Depth below the base.", "m", "z"),
            Param(
                "offset_x",
                "Distance of the point from the centre, along width.",
                unit="m",
                symbol="x",
                default=0.0,
                default_reason="point below the centre",
            ),
            Param(
                "offset_y",
                "Distance of the point from the centre, along length.",
                unit="m",
                symbol="y",
                default=0.0,
                default_reason="point below the centre",
            ),
        ),
        outputs=(
            Output("stress", "Vertical stress at the point.", "kPa", "σ_z"),
            Output("stress_factor", "Stress at the point over the pressure.", "1", "K"),
            Output("centre_stress", "Stress at this depth below the centre.", "kPa", "σ_c"),
            Output("corner_stress", "Stress at this depth below a corner.", "kPa", "σ_k"),
            Output("corner_factor", "Corner stress over the pressure, as in Table K.0.1-1.", "1", "α"),
        ),
        formulas=(
            "R = √(b² + l² + z²)",
            "α = [b·l·z·(b² + l² + 2z²)/((l² + z²)(b² + z²)·R) + atan(b·l/(z·R))]/(2π)",
            "σ_k = α·p_0",
            "K = ± sum of α for the four rectangles between the point and the corners",
            "σ_z = K·p_0",
        ),
        assumptions=(
            "The ground is elastic, uniform and reaches far down and sideways.",
            "The load is flexible: it presses with the same pressure everywhere.",
        ),
        limitations=(
            SCOPE,
            "A stiff footing presses more at its edges; the difference is small below a depth of about one width.",
            "The result is only the added stress. Add the weight of the soil with mechanical/C-1301.",
        ),
        sources=(
            gb50007("Appendix K, Table K.0.1-1", "Corner factors; the formula gives the values of the table."),
            is8009("Appendix B, B-1.3.1", "Stress below the corner of a rectangle."),
        ),
        related=(
            "mechanical/C-1304",
            "mechanical/C-1307",
            "mechanical/C-1301",
            "mechanical/C-3003",
        ),
        formula=_formula,
    )
)
