"""mechanical/H-1201 — heat flow from buried and embedded bodies."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._shapes import AHTT_SHAPE, IMAGES, sphere_near_plane

CALC_ID = "mechanical/H-1201"


def _need(v, *names: str) -> list[float]:
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: body {v['body']} needs {' and '.join(names)}.",
            hint="Give them, or choose another body.",
        )
    return [v[n] / 1000.0 for n in names]


def _formula(v, ctx):
    r, body = v["diameter"] / 2000.0, v["body"]
    area = 4.0 * math.pi * r**2
    if body == "sphere":
        shape = 4.0 * math.pi * r
    elif body == "disc_on_surface":
        shape, area = 4.0 * r, math.pi * r**2
    elif body == "ellipsoid":
        (length,) = _need(v, "length")
        ratio = 2.0 * r / length
        if abs(ratio - 1.0) < 1e-6:
            shape = 4.0 * math.pi * r
        elif ratio < 1.0:
            e = math.sqrt((1.0 - ratio) * (1.0 + ratio))
            # artanh(e) with 1 - e² = ratio², so that needles do not lose digits
            shape = 2.0 * math.pi * length * e / math.log((1.0 + e) / ratio)
            area = 2.0 * math.pi * r * (r + length / 2.0 * math.asin(e) / e)
        else:
            e = math.sqrt((ratio - 1.0) * (ratio + 1.0))
            shape = 2.0 * math.pi * length * e / math.atan(e)
            f = e / ratio
            area = 2.0 * math.pi * (r**2 + (length / 2.0) ** 2 / f * math.log((1.0 + f) * ratio))
    else:
        (depth,) = _need(v, "depth")
        if depth <= r * (1.0 + 1e-6):
            raise scope_error(CALC_ID, "the body reaches the surface.", "The depth is that of the centre.")
        if body == "cylinder_below_surface":
            _, length = _need(v, "depth", "length")
            shape, area = 2.0 * math.pi * length / math.acosh(depth / r), 2.0 * math.pi * r * length
            if length < 10.0 * depth:
                ctx.warn("short_cylinder", "The cylinder is shorter than ten depths: more heat flows than given here.")
        else:
            shape = sphere_near_plane(r, depth, body == "sphere_below_insulation")
    heat = v["conductivity"] * shape * (v["body_temperature"] - v["other_temperature"])
    return {
        "heat_flow": heat,
        "shape_factor": shape,
        "resistance": 1.0 / (v["conductivity"] * shape),
        "flux": heat / area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Buried sphere, disc, cylinder or ellipsoid: shape factor and heat flow",
        version="1.0.0",
        summary=(
            "Steady heat flow from a sphere, a disc on the surface, a long buried cylinder or an ellipsoid into a "
            "large solid such as soil, by its conduction shape factor."
        ),
        keywords=(
            "conduction shape factor",
            "buried sphere heat loss",
            "heat loss of a buried tank",
            "disc on the ground",
            "sphere in soil",
            "ellipsoid conduction",
            "导热形状因子",
            "埋地球罐散热",
            "埋地储罐热损失",
            "圆盘向地面传热",
            "埋地物体散热",
            "形状系数",
        ),
        inputs=(
            Param(
                "body",
                "Sphere far from any surface, sphere below a surface at one temperature, sphere below an insulated surface, disc on an otherwise insulated surface, long cylinder below a surface at one temperature, or ellipsoid of revolution far from any surface.",
                kind="choice",
                choices=(
                    "sphere",
                    "sphere_below_surface",
                    "sphere_below_insulation",
                    "disc_on_surface",
                    "cylinder_below_surface",
                    "ellipsoid",
                ),
            ),
            positive("diameter", "Diameter of the body; for the ellipsoid that of its round section.", "mm", "D"),
            positive("depth", "Depth of the centre below the surface.", "mm", "h", required=False),
            positive(
                "length", "Length of the cylinder, or of the ellipsoid along its axis.", "mm", "L", required=False
            ),
            temperature("body_temperature", "Temperature of the surface of the body.", "t_1"),
            temperature("other_temperature", "Temperature of the surface, or of the solid far away.", "t_2"),
            positive("conductivity", "Thermal conductivity of the solid or soil.", "W/(m*K)", "k"),
        ),
        outputs=(
            Output("heat_flow", "Heat flow from the body; negative if it takes up heat.", "W", "Q"),
            Output("shape_factor", "Shape factor.", "m", "S"),
            Output("resistance", "Thermal resistance between body and surroundings.", "K/W", "R_t"),
            Output("flux", "Mean heat flux on the surface of the body.", "W/m**2", "q"),
        ),
        formulas=(
            "Q = k·S·(t_1 − t_2), R_t = 1/(k·S), r = D/2",
            "S = 4·π·r (sphere), S = 4·r (disc_on_surface)",
            "S = 4·π·r·sinh(a)·Σ 1/sinh(n·a), cosh(a) = h/r (sphere_below_surface)",
            "S = 4·π·r·sinh(a)·Σ (−1)^(n+1)/sinh(n·a) (sphere_below_insulation)",
            "S = 2·π·L/arcosh(h/r) (cylinder_below_surface)",
            "S = 2·π·L·e/artanh(e), e = [1 − (D/L)²]^0.5, L > D (ellipsoid)",
            "S = 2·π·L·e/arctan(e), e = [(D/L)² − 1]^0.5, L < D (ellipsoid)",
            "q = Q/A",
        ),
        assumptions=(
            "The solid is large, uniform and in steady state; the body has one temperature on its whole surface.",
            "The surface of the ground takes the given temperature: the resistance to the air is left out.",
        ),
        limitations=(
            "A buried body needs months to years to reach the steady state.",
            "Frost, moving ground water and drying of the soil change the heat flow.",
            (
                "The cylinder is for lengths far above the depth: its ends are left out. For pipes with insulation "
                "see mechanical/P-812."
            ),
            "A layer of insulation on the body is a resistance in series: see mechanical/H-1003.",
        ),
        sources=(
            AHTT_SHAPE,
            IMAGES,
        ),
        related=(
            "mechanical/P-812",
            "mechanical/H-1003",
            "mechanical/H-1202",
            "mechanical/H-1405",
        ),
        formula=_formula,
    )
)
