"""mechanical/G-1214 — principal axes and principal second moments of area."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1214"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Rotation of axes for second moments of area; Mohr's circle of inertia (any mechanics of materials "
    "text, for example Gere & Timoshenko, Mechanics of Materials)",
    license_status="public_domain",
    note="I_1,2 = (I_x + I_y)/2 ± √(((I_x − I_y)/2)² + I_xy²); tan 2α = −2·I_xy/(I_x − I_y), with α measured "
    "anticlockwise from the x axis to the major principal axis.",
)


def principal(ix: float, iy: float, ixy: float) -> tuple[float, float, float]:
    """Major and minor principal second moments and the angle of the major axis from x, in degrees (−90 to 90]."""
    mean, half = (ix + iy) / 2.0, (ix - iy) / 2.0
    radius = math.hypot(half, ixy)
    if radius <= 1e-12 * max(abs(mean), 1.0):
        return mean, mean, 0.0
    angle = math.degrees(0.5 * math.atan2(-ixy, half))
    if angle <= -90.0 + 1e-9:
        angle += 180.0
    return mean + radius, mean - radius, angle


def _formula(v, ctx):
    ix, iy, ixy = v["moment_of_inertia_x"], v["moment_of_inertia_y"], v["product_of_inertia"]
    if ixy**2 >= ix * iy:
        raise CalcError(
            "invalid_value",
            f"I_xy² ({ixy**2:.4g}) is not below I_x·I_y ({ix * iy:.4g}); no real section has these values.",
            hint="Check the product of inertia: its magnitude must be below √(I_x·I_y).",
        )
    major, minor, angle = principal(ix, iy, ixy)
    out = {
        "principal_inertia_major": major,
        "principal_inertia_minor": minor,
        "principal_angle": angle,
        "inertia_ratio": major / minor,
    }
    if v["area"] is not None:
        out["radius_of_gyration_major"] = math.sqrt(major / v["area"])
        out["radius_of_gyration_minor"] = math.sqrt(minor / v["area"])
    if major - minor <= 1e-9 * major:
        ctx.warn(
            "no_preferred_axis",
            "The two principal second moments are equal: every centroidal axis is a principal axis.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Principal axes and principal second moments of area",
        version="1.0.0",
        summary=(
            "Principal second moments of area and the direction of the principal axes of a section, from its "
            "second moments and product of inertia about any pair of centroidal axes. Needed for sections "
            "without an axis of symmetry, such as unequal-leg angles and Z sections, whose bending and "
            "buckling are governed by the principal axes. With the area, the principal radii of gyration are "
            "also returned."
        ),
        keywords=(
            "principal axes",
            "principal moments of inertia",
            "product of inertia",
            "Mohr circle of inertia",
            "unequal angle",
            "Z section",
            "minimum radius of gyration",
            "主轴",
            "主惯性矩",
            "惯性积",
            "不等边角钢",
            "Z 形截面",
            "最小回转半径",
        ),
        inputs=(
            Param(
                "moment_of_inertia_x",
                "Second moment of area about the centroidal x axis.",
                unit="mm**4",
                symbol="I_x",
                **_POS,
            ),
            Param(
                "moment_of_inertia_y",
                "Second moment of area about the centroidal y axis.",
                unit="mm**4",
                symbol="I_y",
                **_POS,
            ),
            Param(
                "product_of_inertia",
                "Product of inertia about the same axes, with its sign (positive when most of the area lies "
                "in the quadrants where x and y have the same sign).",
                unit="mm**4",
                symbol="I_xy",
            ),
            Param(
                "area",
                "Cross-sectional area, to get the principal radii of gyration. Optional.",
                unit="mm**2",
                symbol="A",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("principal_inertia_major", "Larger principal second moment of area.", "mm**4", "I_1"),
            Output("principal_inertia_minor", "Smaller principal second moment of area.", "mm**4", "I_2"),
            Output("principal_angle", "Angle from the x axis to the major principal axis, anticlockwise.", "deg", "α"),
            Output("radius_of_gyration_major", "√(I_1/A), when the area is given.", "mm", "i_1"),
            Output(
                "radius_of_gyration_minor",
                "√(I_2/A), the least radius of gyration, when the area is given.",
                "mm",
                "i_2",
            ),
            Output("inertia_ratio", "I_1/I_2.", "1", intermediate=True),
        ),
        formulas=(
            "I_1,2 = (I_x + I_y)/2 ± √(((I_x − I_y)/2)² + I_xy²)",
            "tan 2α = −2·I_xy/(I_x − I_y)",
            "i_2 = √(I_2/A)",
        ),
        assumptions=("I_x, I_y and I_xy refer to the same pair of perpendicular axes through the centroid.",),
        limitations=(
            "The section properties about the x and y axes are inputs; G-1206 and G-1207 calculate them.",
            "When I_x = I_y and I_xy = 0 the angle is reported as zero.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-1206", "mechanical/G-1207", "mechanical/G-2103"),
        formula=_formula,
    )
)
