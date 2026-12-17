"""mechanical/V-1011 — volume, inside surface area and depth of vessel heads."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1011"

SHAPES = ("flat", "hemispherical", "ellipsoidal", "torispherical", "conical")

GEOMETRY = Source(
    title="Solid geometry of bodies of revolution: spherical cap, spheroid, torus segment and cone frustum",
    license_status="public_domain",
    note="Volumes by integrating the cross-section π·ρ² along the axis, areas by integrating 2·π·ρ along the "
    "meridian; the closed forms are standard results. On 2026-12-16 the volumes, areas and depths were "
    "compared with the open-source fluids library (C. Bell, MIT licence), functions "
    "V_vertical_ellipsoidal, V_vertical_torispherical, SA_ellipsoidal_head, SA_torispheroidal and "
    "a_torispherical; they agree to rounding. On 2026-12-17 the inside area and volume of hemispherical "
    "and 2:1 ellipsoidal heads with a straight flange were also compared with formulas (A.1), (A.2), (A.8) "
    "and (A.9) of annex A of GB/T 25198-2023 (Heads for pressure vessels); they agree to rounding. The "
    "depth given here is without the straight flange, where the annex adds it.",
    url="https://github.com/CalebBell/fluids",
)

INSIDE_DIAMETER = Param(
    "inside_diameter",
    "Inside diameter of the shell and of the head at its tangent line.",
    unit="mm",
    symbol="D",
    hard_min=0.0,
    hard_min_exclusive=True,
)
HEAD_DEPTH = Param(
    "head_depth",
    "Ellipsoidal head: inside depth h of the dished part, without the straight flange. Optional: left out, "
    "the head is the standard 2:1 shape, h = D/4.",
    unit="mm",
    symbol="h",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
CROWN_RADIUS = Param(
    "crown_radius",
    "Torispherical head: inside crown (dish) radius.",
    unit="mm",
    symbol="L",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
KNUCKLE_RADIUS = Param(
    "knuckle_radius",
    "Torispherical head: inside knuckle radius.",
    unit="mm",
    symbol="r",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
HALF_APEX_ANGLE = Param(
    "half_apex_angle",
    "Conical head: half of the apex angle, measured from the axis.",
    unit="deg",
    symbol="α",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=89.0,
)


class Head:
    """Inside surface of a head as a body of revolution.

    x is the distance along the axis from the tangent plane (0) to the apex (depth); radius(x) is the
    radius of the circular cross-section there. All lengths in the same unit.
    """

    def __init__(self, shape: str, radius: float, depth: float, **extra: float) -> None:
        self.shape, self.r0, self.depth = shape, radius, depth
        self.crown = extra.get("crown", 0.0)
        self.knuckle = extra.get("knuckle", 0.0)
        self.knuckle_height = extra.get("knuckle_height", 0.0)
        self.end_radius = extra.get("end_radius", 0.0)

    def radius(self, x: float) -> float:
        if self.shape == "flat" or x <= 0.0:
            return self.r0
        if x >= self.depth:
            return self.end_radius if self.shape == "conical" else 0.0
        if self.shape == "conical":
            return self.r0 + (self.end_radius - self.r0) * x / self.depth
        if self.shape == "torispherical":
            if x <= self.knuckle_height:
                return self.r0 - self.knuckle + math.sqrt(self.knuckle**2 - x**2)
            return math.sqrt(max(self.crown**2 - (x - self.depth + self.crown) ** 2, 0.0))
        # hemispherical and ellipsoidal
        return self.r0 * math.sqrt(max(1.0 - (x / self.depth) ** 2, 0.0))

    def volume_between(self, x: float) -> float:
        """Volume between the tangent plane and the plane at distance x from it."""
        x = min(max(x, 0.0), self.depth)
        if self.shape == "flat":
            return 0.0
        if self.shape == "conical":
            r1 = self.radius(x)
            return math.pi * x * (self.r0**2 + self.r0 * r1 + r1**2) / 3.0
        if self.shape == "torispherical":
            c, k, hk = self.r0 - self.knuckle, self.knuckle, self.knuckle_height
            z = min(x, hk)
            vol = math.pi * (
                c * c * z + c * (z * math.sqrt(k * k - z * z) + k * k * math.asin(z / k)) + k * k * z - z**3 / 3.0
            )
            if x > hk:
                # Spherical zone of the crown between hk and x; u is measured from the centre of the sphere.
                u0, u1 = hk - self.depth + self.crown, x - self.depth + self.crown
                vol += math.pi * (self.crown**2 * (u1 - u0) - (u1**3 - u0**3) / 3.0)
            return vol
        return math.pi * self.r0**2 * (x - x**3 / (3.0 * self.depth**2))

    @property
    def volume(self) -> float:
        return self.volume_between(self.depth)

    @property
    def area(self) -> float:
        """Inside surface area (for a flat head or the end of a truncated cone, the flat disc is included)."""
        r0 = self.r0
        if self.shape == "flat":
            return math.pi * r0**2
        if self.shape == "conical":
            slant = math.hypot(self.depth, r0 - self.end_radius)
            return math.pi * (r0 + self.end_radius) * slant + math.pi * self.end_radius**2
        if self.shape == "torispherical":
            c, k = r0 - self.knuckle, self.knuckle
            phi = math.asin(self.knuckle_height / k)
            return 2.0 * math.pi * k * (c * phi + self.knuckle_height) + 2.0 * math.pi * self.crown * (
                self.depth - self.knuckle_height
            )
        a, b = r0, self.depth
        if abs(a - b) < 1e-12 * a:
            return 2.0 * math.pi * a * a
        if b < a:  # oblate: the usual head
            e = math.sqrt(1.0 - (b / a) ** 2)
            return math.pi * a * a + math.pi * b * b / (2.0 * e) * math.log((1.0 + e) / (1.0 - e))
        e = math.sqrt(1.0 - (a / b) ** 2)  # prolate: deeper than a hemisphere
        return math.pi * a * a + math.pi * a * b * math.asin(e) / e


def make_head(shape: str, v, calc_id: str, diameter: float | None = None) -> Head:
    """Build a head from the inputs head_depth, crown_radius, knuckle_radius, half_apex_angle (lengths in mm)."""
    r0 = (v["inside_diameter"] if diameter is None else diameter) / 2.0

    def need(*names: str) -> None:
        missing = [n for n in names if v.get(n) is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{calc_id}: a {shape} head needs {' and '.join(missing)}.",
                hint="A torispherical head needs crown_radius and knuckle_radius; a conical head needs "
                "half_apex_angle; an ellipsoidal head takes head_depth, or is 2:1 without it.",
            )

    if shape == "flat":
        return Head(shape, r0, 0.0)
    if shape == "hemispherical":
        return Head(shape, r0, r0)
    if shape == "ellipsoidal":
        depth = v.get("head_depth")
        return Head(shape, r0, r0 / 2.0 if depth is None else depth)
    if shape == "torispherical":
        need("crown_radius", "knuckle_radius")
        crown, knuckle = v["crown_radius"], v["knuckle_radius"]
        if knuckle > r0 * (1 + 1e-12) or crown < r0 * (1 - 1e-12):
            raise CalcError(
                "invalid_value",
                f"{calc_id}: a torispherical head needs a knuckle radius not above D/2 and a crown radius not "
                "below D/2.",
                hint="The standard head has a crown radius about equal to D and a knuckle radius of 6 % of it.",
            )
        knuckle = min(knuckle, r0)
        crown = max(crown, r0)
        if crown - knuckle < 1e-12 * crown:
            return Head("hemispherical", r0, r0)
        # Angle between the axis and the line from the crown centre through the knuckle centre.
        sin_t = (r0 - knuckle) / (crown - knuckle)
        cos_t = math.sqrt(max(1.0 - sin_t * sin_t, 0.0))
        depth = crown - (crown - knuckle) * cos_t
        return Head(shape, r0, depth, crown=crown, knuckle=knuckle, knuckle_height=knuckle * cos_t)
    need("half_apex_angle")
    tan_a = math.tan(math.radians(v["half_apex_angle"]))
    end = (v.get("small_diameter") or 0.0) / 2.0
    if end >= r0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the small-end diameter of the cone must be smaller than the inside diameter.",
            hint="Leave small_diameter out for a cone that runs to its apex.",
        )
    return Head(shape, r0, (r0 - end) / tan_a, end_radius=end)


def _formula(v, ctx):
    shape = v["shape"]
    head = make_head(shape, v, CALC_ID)
    flange = v["straight_flange"] or 0.0
    r0 = head.r0
    out = {
        "head_depth_result": head.depth,
        "volume": (head.volume + math.pi * r0 * r0 * flange) * 1e-9,
        "inside_surface_area": (head.area + 2.0 * math.pi * r0 * flange) * 1e-6,
        "equivalent_cylinder_length": head.volume / (math.pi * r0 * r0),
    }
    if shape == "torispherical" and v["knuckle_radius"] < 0.06 * v["crown_radius"] * (1 - 1e-9):
        ctx.warn("small_knuckle", "The knuckle radius is below 6 % of the crown radius, sharper than the codes allow.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vessel head volume, surface area and depth",
        version="1.0.1",
        summary=(
            "Inside volume, inside surface area and depth of a vessel head: hemispherical, ellipsoidal of any "
            "depth, torispherical from its crown and knuckle radii, conical (to the apex or truncated) or flat, "
            "with an optional straight flange."
        ),
        keywords=(
            "head volume",
            "dished end volume",
            "head surface area",
            "torispherical head depth",
            "ellipsoidal head volume",
            "tank head capacity",
            "封头容积",
            "封头内表面积",
            "封头高度",
            "碟形封头深度",
            "椭圆封头容积",
        ),
        inputs=(
            Param("shape", "Shape of the head.", kind="choice", choices=SHAPES),
            INSIDE_DIAMETER,
            HEAD_DEPTH,
            CROWN_RADIUS,
            KNUCKLE_RADIUS,
            HALF_APEX_ANGLE,
            Param(
                "small_diameter",
                "Conical head: inside diameter at the small end of a truncated cone. Optional: left out, the "
                "cone runs to its apex.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "straight_flange",
                "Length of the straight (cylindrical) flange of the head, added to the volume and the area. "
                "Optional: left out, none is added.",
                unit="mm",
                symbol="l_sf",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("volume", "Inside volume of the head, with the straight flange if given.", "m**3", "V"),
            Output(
                "inside_surface_area",
                "Inside surface area of the head, with the straight flange if given. For a flat head and for "
                "the closed end of a truncated cone the flat disc is included.",
                "m**2",
                "A",
            ),
            Output("head_depth_result", "Inside depth of the head from the tangent line to the apex.", "mm", "h_i"),
            Output(
                "equivalent_cylinder_length",
                "Length of shell of the same diameter that holds the same volume as the head without flange.",
                "mm",
                "l_eq",
                intermediate=True,
            ),
        ),
        formulas=(
            "V = (2/3)·π·(D/2)²·h   (ellipsoidal; hemispherical with h = D/2)",
            "h_i = L − √((L − r)² − (D/2 − r)²)   (torispherical; volume and area by summing the spherical "
            "crown and the knuckle, a segment of a torus)",
            "V = π·h_i·(R² + R·R_d + R_d²)/3, h_i = (D − d)/(2·tan α)   (conical, R = D/2, R_d = d/2)",
            "A = π·a² + π·b²/(2·e)·ln((1 + e)/(1 − e)), a = D/2, b = h, e = √(1 − b²/a²)   (ellipsoidal)",
        ),
        assumptions=(
            "Inside dimensions; the head is an exact body of revolution of the named shape.",
            "An ellipsoidal head is a true semi-ellipsoid; pressed heads sold as 2:1 are often a two-radius "
            "approximation with a slightly different volume.",
        ),
        limitations=(
            "No allowance for nozzles, manways, internals or the thickness of linings.",
            "Outside area (for insulation or painting) needs the outside dimensions as input.",
        ),
        sources=(GEOMETRY,),
        related=("mechanical/V-1012", "mechanical/V-1013", "mechanical/V-2101", "mechanical/V-2102"),
        formula=_formula,
    )
)
