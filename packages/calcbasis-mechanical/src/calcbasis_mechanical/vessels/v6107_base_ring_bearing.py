"""mechanical/V-6107 — concrete bearing stress under the base ring of a skirt, and base ring thickness."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6107"
G = 9.80665

THEORY = Source(
    title="Bearing pressure under an annular base ring from weight and overturning moment (simplified method): "
    "Brownell, L. E., and Young, E. H., Process Equipment Design, Wiley, 1959, chapter 10; also in Moss, "
    "Pressure Vessel Design Manual, and NB/T 47041",
    license_status="method_cited",
    note="The ring is treated as the cross-section of a beam: bearing pressure W/A ± M/Z with the area "
    "A = π·(D_o² − D_i²)/4 and the section modulus Z = π·(D_o⁴ − D_i⁴)/(32·D_o). A base ring without gussets "
    "is a cantilever strip of length l loaded by the bearing pressure, which gives the thickness "
    "t = l·√(3·f_c/S). Both follow from statics and beam theory and are restated from memory; the books "
    "and the standard were not read. When the pressure on the tension side becomes negative the concrete "
    "cannot pull: the anchor bolts take the tension and the neutral axis shifts (Brownell and Young's full "
    "method), which this calculation does not do.",
)


def _formula(v, ctx):
    d_o, d_i = v["ring_outside_diameter"], v["ring_inside_diameter"]
    if d_i >= d_o:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the inside diameter {d_i:g} mm is not smaller than the outside diameter {d_o:g} mm.",
            hint="Give the outside and inside diameters of the base ring.",
        )
    weight = v["mass"] * G
    moment = v["overturning_moment"] * 1e6
    area = math.pi * (d_o**2 - d_i**2) / 4.0
    modulus = math.pi * (d_o**4 - d_i**4) / (32.0 * d_o)
    direct, bending = weight / area, moment / modulus
    f_max, f_min = direct + bending, direct - bending
    out = {
        "bearing_stress": f_max,
        "minimum_pressure": f_min,
        "weight_pressure": direct,
        "moment_pressure": bending,
        "bearing_area": area,
        "section_modulus": modulus / 1e9,
    }
    if f_min < 0.0:
        ctx.warn(
            "uplift_side",
            f"The pressure on the tension side is negative ({f_min:.4g} MPa): the ring lifts there and the "
            "anchor bolts carry the tension (mechanical/V-6104). The largest bearing stress returned assumes "
            "the whole ring stays in contact; the method with a shifted neutral axis gives the exact value.",
        )
    allowable = v["allowable_bearing_stress"]
    if allowable is not None:
        out["utilisation"] = f_max / allowable
        if f_max > allowable:
            ctx.warn(
                "bearing_overstressed",
                f"Bearing stress {f_max:.4g} MPa exceeds the allowable {allowable:.4g} MPa: widen the base ring.",
            )
    projection, plate = v["cantilever_projection"], v["allowable_plate_stress"]
    if (projection is None) != (plate is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the base ring thickness needs cantilever_projection and allowable_plate_stress together.",
            hint="Give both, or neither for the bearing stress alone.",
        )
    if projection is not None:
        out["base_ring_thickness"] = projection * math.sqrt(3.0 * f_max / plate)
    return out


def _positive(name, text, unit, symbol, required=True):
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Concrete bearing stress under a skirt base ring",
        version="1.0.0",
        summary=(
            "Largest and smallest bearing pressure on the foundation under the annular base ring of a "
            "vertical vessel from its weight and overturning moment, the utilisation against the allowable "
            "bearing stress of the concrete, and the thickness of a base ring without gussets."
        ),
        keywords=(
            "concrete bearing stress",
            "base ring",
            "base plate",
            "skirt base",
            "bearing pressure",
            "foundation pressure",
            "base ring thickness",
            "混凝土承压应力",
            "基础环",
            "基础承压",
            "裙座基础环厚度",
            "底板",
        ),
        inputs=(
            Param(
                "mass",
                "Mass of the vessel for the load case: usually operating or full of test water, since the "
                "bearing is largest with the largest weight.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
            ),
            Param(
                "overturning_moment",
                "Overturning moment at the base from wind or earthquake for the same load case.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
            ),
            _positive("ring_outside_diameter", "Outside diameter of the base ring.", "mm", "D_o"),
            _positive("ring_inside_diameter", "Inside diameter of the base ring.", "mm", "D_i"),
            _positive(
                "allowable_bearing_stress",
                "Allowable bearing stress of the concrete or grout (optional). No default: it depends on the "
                "concrete grade and the design code of the foundation.",
                "MPa",
                "f_c,all",
                required=False,
            ),
            _positive(
                "cantilever_projection",
                "Width of base ring projecting beyond the skirt wall, the larger of the outer and inner "
                "projections (optional, with the next input).",
                "mm",
                "l",
                required=False,
            ),
            _positive(
                "allowable_plate_stress",
                "Allowable bending stress of the base ring plate (optional).",
                "MPa",
                "S",
                required=False,
            ),
        ),
        outputs=(
            Output("bearing_stress", "Largest bearing pressure, on the compression side.", "MPa", "f_c"),
            Output("minimum_pressure", "Pressure on the opposite side; negative means uplift.", "MPa", "f_min"),
            Output("utilisation", "Bearing stress over allowable.", "", "f_c/f_c,all"),
            Output("base_ring_thickness", "Thickness of a base ring without gussets.", "mm", "t_b"),
            Output("weight_pressure", "Uniform pressure from the weight, W/A.", "MPa", "W/A", intermediate=True),
            Output("moment_pressure", "Pressure amplitude from the moment, M/Z.", "MPa", "M/Z", intermediate=True),
            Output("bearing_area", "Area of the base ring.", "mm**2", "A", intermediate=True),
            Output("section_modulus", "Section modulus of the base ring.", "m**3", "Z", intermediate=True),
        ),
        formulas=(
            "A = π·(D_o² − D_i²)/4;  Z = π·(D_o⁴ − D_i⁴)/(32·D_o)",
            "f_c = W/A + M/Z;  f_min = W/A − M/Z, with W = m·g",
            "t_b = l·√(3·f_c/S)",
        ),
        assumptions=(
            "The base ring is rigid and stays in full contact, so the pressure varies linearly across it.",
            "The base ring without gussets bends as a cantilever under the largest bearing pressure, taken "
            "as uniform over the projection.",
        ),
        limitations=(
            "With uplift on the tension side the linear distribution over the whole ring is only an "
            "approximation; the neutral-axis method is not implemented.",
            "Gusseted base rings, compression rings and anchor chairs are not covered, and no check of the "
            "concrete to a building code is made.",
        ),
        sources=(THEORY,),
        related=("mechanical/V-6104", "mechanical/V-6101", "mechanical/V-6304"),
        formula=_formula,
    )
)
