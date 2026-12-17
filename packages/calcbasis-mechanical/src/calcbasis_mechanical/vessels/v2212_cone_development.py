"""mechanical/V-2212 — flat pattern, area and mass of a right conical shell or reducer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2212"

GEOMETRY = Source(
    title="Development of a right circular cone frustum (solid geometry)",
    license_status="public_domain",
    note="A right cone unrolls into a sector of a circle whose radius is the slant distance to the apex and "
    "whose arc is the circumference of the base: R_1 = s·D_1/(D_1 − D_2), R_2 = R_1 − s, sector angle "
    "θ = 360°·(D_1/2)/R_1 = 360°·sin α. The lateral area is π·(D_1 + D_2)·s/2. Elementary geometry.",
)


def _formula(v, ctx):
    d1, d2, height, alpha = v["large_diameter"], v["small_diameter"], v["height"], v["half_apex_angle"]
    if d2 >= d1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the small diameter ({d2:g} mm) must be less than the large diameter ({d1:g} mm).",
            hint="For a full cone give small_diameter = 0.",
        )
    if (height is None) == (alpha is None):
        raise CalcError(
            "missing_input" if height is None else "invalid_value",
            f"{CALC_ID}: give either height or half_apex_angle, not both and not neither.",
            hint="The other one is returned.",
        )
    step = (d1 - d2) / 2.0
    if height is None:
        height = step / math.tan(math.radians(alpha))
    else:
        alpha = math.degrees(math.atan2(step, height))
    slant = math.hypot(step, height)
    outer = slant * d1 / (d1 - d2)
    inner = outer - slant
    theta = 360.0 * (d1 / 2.0) / outer
    area = math.pi * (d1 + d2) / 2.0 * slant  # mm²
    out = {
        "slant_length": slant,
        "pattern_outer_radius": outer,
        "pattern_inner_radius": inner,
        "pattern_angle": theta,
        "surface_area": area / 1e6,
        "half_apex_angle_used": alpha,
        "height_used": height,
    }
    if theta <= 180.0:
        out["pattern_chord"] = 2.0 * outer * math.sin(math.radians(theta / 2.0))
    t, rho = v["thickness"], v["density"]
    if t is not None and rho is not None:
        out["mass"] = area / 1e6 * t / 1e3 * rho
    elif (t is None) != (rho is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the mass needs both thickness and density.",
            hint="Give both, or neither for the pattern alone.",
        )
    if alpha > 30.0 + 1e-9:
        ctx.warn(
            "steep_cone",
            f"The half apex angle is {alpha:.4g}°, above 30°: the simple cone rules of the pressure vessel codes "
            "(mechanical/V-2201) stop there, and the junctions need a knuckle or a special analysis.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flat pattern, area and mass of a conical shell",
        version="1.0.0",
        summary=(
            "Development of a right cone or conical reducer for plate cutting: slant length, the two radii and "
            "the sector angle of the flat pattern, the chord across the pattern, the surface area and the "
            "mass of the plate."
        ),
        keywords=(
            "cone development",
            "flat pattern",
            "cone layout",
            "conical reducer",
            "frustum",
            "cone mass",
            "plate blank",
            "锥壳展开",
            "锥体下料",
            "展开图",
            "锥壳质量",
            "变径段",
        ),
        inputs=(
            Param(
                "large_diameter",
                "Mean diameter at the large end (mid-thickness, measured across the axis).",
                unit="mm",
                symbol="D_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "small_diameter",
                "Mean diameter at the small end; 0 for a cone that runs to its apex.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
            ),
            Param(
                "height",
                "Height of the cone along its axis between the two ends. Give this or the half apex angle.",
                unit="mm",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "half_apex_angle",
                "Half of the apex angle, measured from the axis. Give this or the height.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
            ),
            Param(
                "thickness",
                "Plate thickness, for the mass (optional, with density).",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the plate, for the mass (optional, with thickness): carbon steel about 7850, "
                "austenitic stainless steel about 7900 to 8000 kg/m³. No default.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pattern_outer_radius", "Outer radius of the flat pattern.", "mm", "R_1"),
            Output("pattern_inner_radius", "Inner radius of the flat pattern.", "mm", "R_2"),
            Output("pattern_angle", "Angle of the sector.", "deg", "θ"),
            Output("slant_length", "Slant length of the cone between the two ends.", "mm", "s"),
            Output("pattern_chord", "Straight width across the outer arc (sector angle up to 180°).", "mm", "c"),
            Output("surface_area", "Area of the cone surface at mid-thickness.", "m**2", "A"),
            Output("mass", "Mass of the plate.", "kg", "m"),
            Output("half_apex_angle_used", "Half apex angle.", "deg", "α", intermediate=True),
            Output("height_used", "Height along the axis.", "mm", "H", intermediate=True),
        ),
        formulas=(
            "s = √(H² + ((D_1 − D_2)/2)²), tan α = (D_1 − D_2)/(2·H)",
            "R_1 = s·D_1/(D_1 − D_2), R_2 = R_1 − s",
            "θ = 360°·(D_1/2)/R_1, c = 2·R_1·sin(θ/2)",
            "A = π·(D_1 + D_2)·s/2, m = A·t·ρ",
        ),
        assumptions=(
            "Right circular cone: both ends are circles square to a common axis.",
            "Dimensions at mid-thickness, where the plate neither stretches nor shortens in rolling.",
        ),
        limitations=(
            "Not for oblique (eccentric) cones, whose pattern is not a circular sector and needs triangulation.",
            "No allowance for weld preparation, trimming, knuckles or straight flanges.",
        ),
        sources=(GEOMETRY,),
        related=("mechanical/V-2201", "mechanical/V-1015", "mechanical/V-7109"),
        formula=_formula,
    )
)
