"""mechanical/C-1307 — Mean stress factor over the depth (GB 50007, Appendix K)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, positive
from ._ground import circle_centre, corner, integral, need, triangle_low_corner

CALC_ID = "mechanical/C-1307"

SHAPES = ("rectangle_corner", "rectangle_centre", "triangle_low_corner", "triangle_high_corner", "circle_centre")


def _formula(v, ctx):
    shape, b, z = v["shape"], v["width"], v["depth"]
    if shape == "circle_centre":
        size = b / 2.0

        def stress(depth):
            return circle_centre(b / 2.0, depth)

    else:
        length = need(
            v["length"],
            "length",
            CALC_ID,
            "Give the second side of the rectangle; for a strip take 10 times the width.",
        )
        size = min(b, length)

        def stress(depth):
            if shape == "rectangle_centre":
                return 4.0 * corner(b / 2.0, length / 2.0, depth)
            if shape == "rectangle_corner":
                return corner(b, length, depth)
            low = triangle_low_corner(b, length, depth)
            return low if shape == "triangle_low_corner" else corner(b, length, depth) - low

    area = integral(stress, 0.0, z, size / 2.0)
    return {"mean_factor": area / z, "point_factor": stress(z), "stress_area": area, "depth_ratio": z / b}


register(
    Calculation(
        id=CALC_ID,
        name="Mean stress factor over the depth (GB 50007, Appendix K)",
        version="1.0.0",
        summary="Mean of the added stress between the base and a depth, below a corner or the centre of a rectangle, a triangular load or a circle. It is the factor that the settlement formula of GB 50007 uses.",
        keywords=(
            "mean stress coefficient",
            "average additional stress",
            "settlement coefficient",
            "平均附加应力系数",
            "附录K",
            "沉降计算",
            "圆形荷载",
            "GB 50007",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the load and the point. Triangle: the pressure grows along width; its zero side is the low one.",
                kind="choice",
                choices=SHAPES,
            ),
            positive("width", "Side of the loaded area, or the diameter of the circle.", "m", "b"),
            positive("length", "Other side of the loaded area. Not used for a circle.", "m", "l", False),
            positive("depth", "Depth below the base.", "m", "z"),
        ),
        outputs=(
            Output("mean_factor", "Mean stress from the base to the depth, over the pressure.", "1", "α_m"),
            Output("point_factor", "Stress at the depth itself, over the pressure.", "1", "α"),
            Output("stress_area", "Mean factor times the depth.", "m", "A_z"),
            Output("depth_ratio", "Depth over width.", "1", "z/b"),
        ),
        formulas=(
            "α: stress factor at a depth, as in C-1303 and C-1304",
            "circle: α = 1 − [1 + (b/(2z))²]^(−3/2)",
            "A_z = ∫ α dz from 0 to z",
            "α_m = A_z/z",
        ),
        assumptions=(
            "The ground is elastic, uniform and reaches far down and sideways.",
            "The load is flexible: it presses with the same pressure everywhere.",
        ),
        limitations=(
            SCOPE,
            "The factors hold for a uniform ground; the code uses them for layered ground too.",
            "Table K.0.2 of the code gives mean factors for the triangle that are up to about 2 % away from the exact integral used here.",
            "For the centre of a rectangle the table of the code asks for four quarter rectangles. Here rectangle_centre does this at once.",
        ),
        sources=(
            gb50007(
                "Appendix K, Tables K.0.1-2, K.0.2 and K.0.3",
                "Mean stress factors; the integral gives the values of the tables.",
            ),
        ),
        related=(
            "mechanical/C-1303",
            "mechanical/C-1304",
            "mechanical/C-3001",
        ),
        formula=_formula,
    )
)
