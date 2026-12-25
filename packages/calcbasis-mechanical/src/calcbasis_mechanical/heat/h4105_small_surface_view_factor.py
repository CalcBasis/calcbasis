"""mechanical/H-4105 — view factor from a small surface."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import fraction, positive, scope_error, temperature
from ._radiation import emissive_power

CALC_ID = "mechanical/H-4105"


CATALOG = Source(
    title="A Catalog of Radiation Heat Transfer Configuration Factors, 3rd edition",
    publisher="J. R. Howell, The University of Texas at Austin",
    license_status="method_cited",
    section="Factors B-3, B-4, B-14, B-15, B-31, B-41 and B-42",
    url="https://www.thermalradiation.net/indexCat.html",
    note="Read for the closed forms; those of rectangles and of the cylinder are combined here for a small surface that is "
    "not opposite a corner or an end. All of them were checked by numerical integration. "
    "It showed that the first term of factor B-42 (sphere cut by the horizon) is printed with the wrong sign; it is "
    "taken as negative here.",
)

NEEDS = {
    "parallel_rectangle": ("width", "height"),
    "perpendicular_rectangle": ("width", "height"),
    "parallel_disc": ("diameter",),
    "perpendicular_disc": ("diameter",),
    "cylinder": ("diameter", "length"),
    "sphere": ("diameter",),
}


def facing(x: float, y: float) -> float:
    p, q = math.hypot(1.0, x), math.hypot(1.0, y)
    return (x / p * math.atan(y / p) + y / q * math.atan(x / q)) / (2.0 * math.pi)


def standing(x: float, y: float) -> float:
    q = math.hypot(1.0, y)
    return (math.atan(x) - math.atan(x / q) / q) / (2.0 * math.pi)


def cylinder(length: float, h: float) -> float:
    x, y = (1.0 + h) ** 2 + length**2, (1.0 - h) ** 2 + length**2
    root = math.sqrt((h - 1.0) / (h + 1.0))
    first = math.atan(length / math.sqrt(h * h - 1.0)) / (math.pi * h)
    middle = (x - 2.0 * h) / (h * math.sqrt(x * y)) * math.atan(math.sqrt(x / y) * root)
    return first + length / math.pi * (middle - math.atan(root) / h)


def sphere(s: float, tilt: float) -> float:
    cosine, sine = math.cos(tilt), math.sin(tilt)
    if cosine >= 1.0 / s:
        return cosine / s**2
    if cosine <= -1.0 / s:
        return 0.0
    far = math.sqrt(s * s - 1.0)
    cot = min(max(far * cosine / sine, -1.0), 1.0)
    cut = math.sqrt(1.0 - cot * cot)
    return (
        math.atan(sine * cut / far) + cosine / s**2 * (math.pi - math.acos(cot)) - far * sine / s**2 * cut
    ) / math.pi


def _formula(v, ctx):
    target, c = v["target"], v["distance"]
    missing = [n for n in NEEDS[target] if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {target} needs {' and '.join(NEEDS[target])}.", hint="Give all of them."
        )
    r = v["diameter"] / 2.0 if "diameter" in NEEDS[target] else None
    if target.endswith("rectangle"):
        function = facing if target.startswith("parallel") else standing
        x1, y1 = v["width_start"] / c, v["height_start"] / c
        x2, y2 = x1 + v["width"] / c, y1 + v["height"] / c
        if function is standing and y1 < 0.0:
            raise scope_error(
                CALC_ID, "part of the rectangle lies behind the plane of the small surface.", "Leave that part out."
            )
        if max(abs(x1), abs(x2), abs(y1), abs(y2)) > 1e4:
            raise scope_error(CALC_ID, "the rectangle is more than 10 000 distances wide.", "Check the sizes.")
        factor = function(x2, y2) - function(x1, y2) - function(x2, y1) + function(x1, y1)
    elif target.endswith("disc"):
        e = v["offset"]
        z = c * c + e * e + r * r
        root = math.sqrt(z * z - 4.0 * e * e * r * r)
        if target == "parallel_disc":
            factor = 0.5 * (1.0 - (z - 2.0 * r * r) / root)
        elif e < r:
            raise scope_error(CALC_ID, "the small surface stands below the disc.", "The offset must reach its edge.")
        else:
            factor = c / (2.0 * e) * (z / root - 1.0)
    elif c <= r * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the small surface lies inside the target.", "The distance runs to the centre.")
    elif target == "cylinder":
        start = v["length_start"] / r
        factor = cylinder(start + v["length"] / r, c / r) - cylinder(start, c / r)
    else:
        factor = sphere(c / r, math.radians(v["tilt"]))
    out = {"view_factor": factor}
    if v["target_temperature"] is not None:
        out["irradiation"] = factor * v["target_emissivity"] * emissive_power(v["target_temperature"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="View factor from a small surface to a rectangle, disc, cylinder or sphere",
        version="1.0.0",
        summary=(
            "Share of the radiation of a small surface, such as a sensor, a person or a point on a wall, that "
            "reaches a rectangle or disc facing it or standing at a right angle, a cylinder in front of it, or a "
            "sphere in any direction, and what it receives from a black body there."
        ),
        keywords=(
            "view factor differential element",
            "configuration factor point to rectangle",
            "small surface to disc view factor",
            "element to cylinder view factor",
            "element to sphere view factor",
            "radiation on a point from a flame",
            "微元面角系数",
            "点对矩形角系数",
            "点对圆盘角系数",
            "点对圆柱角系数",
            "点对球角系数",
            "火焰对目标角系数",
        ),
        inputs=(
            Param(
                "target",
                "What the small surface sees: rectangle or disc parallel to it, rectangle or disc at a right angle to it, cylinder across its normal, or sphere.",
                kind="choice",
                choices=(
                    "parallel_rectangle",
                    "perpendicular_rectangle",
                    "parallel_disc",
                    "perpendicular_disc",
                    "cylinder",
                    "sphere",
                ),
            ),
            positive(
                "distance",
                "Distance along the normal of the small surface to the plane of the parallel target, to the plane of the perpendicular rectangle or to the axis of the cylinder; for a sphere to its centre. For a perpendicular disc the height of its centre line, see offset.",
                "mm",
                "c",
            ),
            positive(
                "width",
                "Side of the rectangle; for a perpendicular one the side along the plane of the small surface.",
                "mm",
                "a",
                required=False,
            ),
            positive(
                "height",
                "Other side of the rectangle; for a perpendicular one the side that rises from that plane.",
                "mm",
                "b",
                required=False,
            ),
            Param(
                "width_start",
                "Where the width begins, from the foot of the small surface; half the width with a minus sign centres it.",
                unit="mm",
                symbol="a_0",
                default=0.0,
                default_reason="the foot lies at the corner",
            ),
            Param(
                "height_start",
                "Where the height begins, from the foot of the small surface.",
                unit="mm",
                symbol="b_0",
                default=0.0,
                default_reason="the foot lies at the corner",
            ),
            positive("diameter", "Diameter of the disc, cylinder or sphere.", "mm", "D", required=False),
            Param(
                "offset",
                "Distance of the small surface from the axis of the disc.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
                default=0.0,
                default_reason="on the axis",
            ),
            positive("length", "Length of the cylinder.", "mm", "l", required=False),
            Param(
                "length_start",
                "Where the cylinder begins, from the foot of the small surface along its axis.",
                unit="mm",
                symbol="l_0",
                default=0.0,
                default_reason="the foot lies at the end of the cylinder",
            ),
            Param(
                "tilt",
                "Angle between the normal of the small surface and the line to the centre of the sphere.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=180.0,
                default=0.0,
                default_reason="facing the sphere",
            ),
            temperature("target_temperature", "Temperature of the target, for the irradiation.", "t_2", required=False),
            fraction(
                "target_emissivity", "Emissivity of the target.", "ε_2", default=1.0, default_reason="black target"
            ),
        ),
        outputs=(
            Output("view_factor", "View factor from the small surface to the target.", "1", "F_d2"),
            Output("irradiation", "Radiation of the target that reaches the small surface.", "W/m**2", "E"),
        ),
        formulas=(
            (
                "parallel_rectangle: F_d2 = f(x_2, y_2) − f(x_1, y_2) − f(x_2, y_1) + f(x_1, y_1), x_1 = a_0/c, x_2 = "
                "(a_0 + a)/c, y_1 = b_0/c, y_2 = (b_0 + b)/c, f(x, y) = 1/(2·π)·(x/√(1 + x²)·arctan(y/√(1 + x²)) + "
                "y/√(1 + y²)·arctan(x/√(1 + y²)))"
            ),
            (
                "perpendicular_rectangle: F_d2 = g(x_2, y_2) − g(x_1, y_2) − g(x_2, y_1) + g(x_1, y_1), g(x, y) = "
                "1/(2·π)·(arctan(x) − arctan(x/√(1 + y²))/√(1 + y²))"
            ),
            "parallel_disc: F_d2 = ½·(1 − (Z − 2·r²)/√(Z² − 4·e²·r²)), Z = c² + e² + r², r = D/2",
            "perpendicular_disc: F_d2 = c/(2·e)·(Z/√(Z² − 4·e²·r²) − 1), e ≥ r",
            (
                "cylinder: F_d2 = G((l_0 + l)/r) − G(l_0/r), H = c/r, X = (1 + H)² + λ², Y = (1 − H)² + λ², G(λ) = "
                "1/(π·H)·arctan(λ/√(H² − 1)) + λ/π·((X − 2·H)/(H·√(X·Y))·arctan(√(X·(H − 1)/(Y·(H + 1)))) − "
                "1/H·arctan(√((H − 1)/(H + 1))))"
            ),
            "sphere, S = c/r, cos θ ≥ 1/S: F_d2 = cos θ/S²",
            (
                "sphere cut by the horizon of the small surface, |cos θ| < 1/S: F_d2 = −√(S² − 1)·sin θ/(π·S²)·√(1 − "
                "(S² − 1)·cot² θ) + 1/π·arctan(sin θ·√(1 − (S² − 1)·cot² θ)/√(S² − 1)) + cos θ/(π·S²)·(π − "
                "arccos(√(S² − 1)·cot θ))"
            ),
            "E = F_d2·ε_2·σ·T_2⁴, T_2 = t_2 + 273.15 K",
        ),
        assumptions=(
            "The small surface is small beside its distance, and the target radiates diffusely.",
            "The perpendicular rectangle stands on the plane of the small surface or above it.",
        ),
        limitations=(
            "Nothing stands between the two; radiation that the target reflects is left out of the irradiation.",
            "The part of a target behind the plane of the small surface is counted for the sphere only.",
            "For flames use the emissive power of their own code in place of temperature and emissivity.",
        ),
        sources=(CATALOG,),
        related=(
            "mechanical/H-4101",
            "mechanical/H-4102",
            "mechanical/H-4104",
            "mechanical/H-4004",
        ),
        formula=_formula,
    )
)
