"""mechanical/T-1004 — volume and surface of cone bottoms, sloped bottoms and cone or dome roofs."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import exactly_one, plan_area, positive

CALC_ID = "mechanical/T-1004"

GEOMETRY = Source(
    title="Volume, surface and centroid of a cone, a spherical cap and an obliquely cut cylinder",
    license_status="own_derivation",
    note="Integration over the plan circle. Cone: V = A·h/3, centroid h/4 above the base. Cap with the radius R: "
    "V = π·h²·(3·R − h)/3, centroid 3·(2·R − h)²/(4·(3·R − h)) from the centre of the sphere. Plane slope: "
    "V = A·h/2, and ∫z² dA = 5·A·h²/16 puts the centroid at 5·h/16.",
)


def _formula(v, ctx):
    r, shape = v["diameter"] / 2.0, v["shape"]
    given = exactly_one(CALC_ID, v, "rise", "slope_angle", "sphere_radius")
    area = plan_area(v["diameter"])
    run = 2.0 * r if shape == "single_slope" else r
    if given == "sphere_radius":
        big = v["sphere_radius"]
        if shape != "dome" or big < r:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: sphere_radius belongs to a dome and is at least half the diameter.",
                hint="Give rise or slope_angle for a cone or a sloped bottom, or a larger radius.",
            )
        h = big - math.sqrt(big**2 - r**2)
    elif given == "slope_angle":
        angle = math.radians(v["slope_angle"])
        h = r * math.tan(angle / 2.0) if shape == "dome" else run * math.tan(angle)
    else:
        h = v["rise"]
    if shape == "dome":
        if h > r * (1.0 + 1e-12):
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: a dome higher than a half sphere is not covered.", hint="Lower the rise."
            )
        big = (r**2 + h**2) / (2.0 * h)
        volume = math.pi * h**2 * (3.0 * big - h) / 3.0
        surface = 2.0 * math.pi * big * h
        centroid = 3.0 * (2.0 * big - h) ** 2 / (4.0 * (3.0 * big - h)) - (big - h)
        edge = 2.0 * math.atan(h / r)
    else:
        edge = math.atan(h / run)
        surface = area / math.cos(edge)
        volume = area * h * (0.5 if shape == "single_slope" else 1.0 / 3.0)
        centroid = h * (5.0 / 16.0 if shape == "single_slope" else 0.25)
    result = {
        "volume": volume,
        "surface_area": surface,
        "height_change": h,
        "edge_angle": math.degrees(edge),
        "equivalent_height": volume / area,
        "centroid_height": centroid,
        "area_ratio": surface / area,
    }
    if shape == "dome":
        result["dome_radius"] = big
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Volume of tank bottoms and roofs: cone, dome, single slope",
        version="1.0.0",
        summary=(
            "Volume, surface, rise and centroid of the coned or sloped bottom and of the cone or dome roof of a storage tank, and "
            "the change of the liquid level that the volume stands for."
        ),
        keywords=(
            "cone bottom volume",
            "dome roof volume",
            "tank bottom slope",
            "cone roof area",
            "spherical cap",
            "锥底容积",
            "拱顶容积",
            "罐底坡度",
            "锥顶面积",
            "球冠体积",
        ),
        inputs=(
            Param(
                "shape",
                "cone for a coned bottom or roof, dome for a spherical cap, single_slope for a bottom that falls to one side.",
                kind="choice",
                choices=("cone", "dome", "single_slope"),
            ),
            positive("diameter", "Tank diameter.", "m", "D"),
            positive(
                "rise",
                "Height from the lowest to the highest point. Give one of the last three inputs.",
                "m",
                "h",
                required=False,
            ),
            Param(
                "slope_angle",
                "Slope to the horizontal; for a dome the slope at its edge.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=80.0,
            ),
            positive("sphere_radius", "Radius of curvature of a dome.", "m", "R", required=False),
        ),
        outputs=(
            Output("volume", "Volume between the surface and the level plane.", "m**3", "V"),
            Output("surface_area", "Surface of the bottom or roof.", "m**2", "A_s"),
            Output("height_change", "Height from the lowest to the highest point.", "m", "h"),
            Output("edge_angle", "Slope to the horizontal, for a dome at its edge.", "deg", "θ"),
            Output("dome_radius", "Radius of curvature of the dome.", "m", "R"),
            Output("equivalent_height", "Height of the same volume in the cylinder.", "m", "h_e"),
            Output("centroid_height", "Centroid of the volume above its base plane.", "m", "z_c"),
            Output("area_ratio", "Surface over plan area.", "1", "A_s/A"),
        ),
        formulas=(
            "A = π·D²/4, h_e = V/A",
            "cone: V = A·h/3, A_s = A/cos θ, tan θ = 2·h/D, z_c = h/4",
            "dome: V = π·h²·(3·R − h)/3, A_s = 2·π·R·h, R = (D²/4 + h²)/(2·h), tan(θ/2) = 2·h/D",
            "dome: z_c = 3·(2·R − h)²/(4·(3·R − h)) − (R − h)",
            "single slope: V = A·h/2, A_s = A/cos θ, tan θ = h/D, z_c = 5·h/16",
        ),
        assumptions=("Smooth surfaces without the laps of the plates.",),
        limitations=(
            "The base plane is the wide side of a cone or dome and the lowest point of a single slope.",
            "A bottom that rises to the centre takes volume away, one that falls to the centre adds it.",
        ),
        sources=(GEOMETRY,),
        related=("mechanical/T-1001", "mechanical/T-1006", "mechanical/V-1013"),
        formula=_formula,
    )
)
