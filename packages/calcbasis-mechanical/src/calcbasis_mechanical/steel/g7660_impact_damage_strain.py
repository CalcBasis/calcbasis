"""mechanical/G-7660 — impact damage of a steel member and the strain limit for heat straightening, after FHWA-IF-99-004, chapter 3."""

from __future__ import annotations

from math import atan, degrees, sin

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7660"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_LIMIT = 100.0  # yield strains


def _formula(v, ctx):
    depth = v["depth"]
    angle = atan(v["rise_left"] / v["run_left"]) + atan(v["rise_right"] / v["run_right"])
    if angle == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the member shows no damage angle. No result is returned.",
            hint="Enter the offsets of the straight parts on both sides of the damage.",
        )
    out = {"damage_angle": degrees(angle)}
    if degrees(angle) <= 24.0:
        out["shortening"] = 0.005 * depth * degrees(angle)
    ordinates = [v["offset_before"], v["offset_middle"], v["offset_after"], v["spacing"]]
    given = sum(x is not None for x in ordinates)
    chord = v["zone_chord"]
    if 0 < given < 4:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the three offsets and their spacing belong together. No result is returned.",
            hint="Enter offset_before, offset_middle, offset_after and spacing, or none of them.",
        )
    if given == 4:
        before, middle, after, step = ordinates
        curvature = abs(before - 2.0 * middle + after) / step**2
        if curvature == 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the three offsets lie on a straight line. No result is returned.",
                hint="Measure the offsets inside the bent zone, where the curve is sharpest.",
            )
        radius = 1.0 / curvature
    elif chord is not None:
        radius = chord / (2.0 * sin(angle / 2.0))
    else:
        if depth > 304.8 or degrees(angle) >= 12.0:
            ctx.warn(
                "strain_check_needed",
                "Measure the curvature: this damage is outside the simple rule of 12 degrees and 305 mm depth.",
            )
        return out
    strain = depth / 2.0 / radius
    grade = v["yield_strength"] / v["elastic_modulus"]
    out |= {
        "radius": radius,
        "yield_radius": depth / 2.0 / grade,
        "largest_strain": strain,
        "strain_ratio": strain / grade,
        "utilization": strain / grade / _LIMIT,
    }
    if strain > _LIMIT * grade:
        ctx.warn(
            "strain_limit",
            "The strain is above 100 times the yield strain. Heat straightening is not proven for such damage.",
        )
    elif strain <= grade:
        ctx.warn("elastic", "The curvature stays within the elastic range at this place.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Impact damage of a steel bridge member: damage angle, curvature and strain limit",
        version="1.0.0",
        summary="Damage angle, radius of curvature and largest strain of a bent steel member from field offsets, compared with the limit of 100 yield strains for heat straightening.",
        keywords=(
            "heat straightening damage assessment",
            "impact damaged steel girder degree of damage",
            "strain ratio 100 times yield strain repair limit",
            "radius of curvature from offsets bent flange",
            "钢梁 撞击 损伤 评估",
            "热矫正 应变 限值 100倍屈服应变",
            "弯曲 损伤角 曲率半径 测量",
        ),
        inputs=(
            Param(
                "depth",
                "Depth of the element in the plane of the bend, such as the flange width for a sideways bend.",
                unit="mm",
                symbol="D",
                **_POS,
            ),
            Param(
                "rise_left",
                "Change of the offset over the straight part to the left of the damage.",
                unit="mm",
                symbol="r_1",
                hard_min=0.0,
            ),
            Param("run_left", "Length over which the left change is measured.", unit="mm", symbol="L_1", **_POS),
            Param(
                "rise_right",
                "Change of the offset over the straight part to the right of the damage.",
                unit="mm",
                symbol="r_2",
                hard_min=0.0,
            ),
            Param("run_right", "Length over which the right change is measured.", unit="mm", symbol="L_2", **_POS),
            Param(
                "offset_before",
                "Offset one step before the sharpest point of the bend.",
                unit="mm",
                symbol="y_a",
                required=False,
            ),
            Param(
                "offset_middle", "Offset at the sharpest point of the bend.", unit="mm", symbol="y_b", required=False
            ),
            Param(
                "offset_after",
                "Offset one step after the sharpest point of the bend.",
                unit="mm",
                symbol="y_c",
                required=False,
            ),
            Param("spacing", "Step between the three offsets.", unit="mm", symbol="s", required=False, **_POS),
            Param(
                "zone_chord",
                "Chord length of the bent zone. It gives an average radius when the three offsets are missing.",
                unit="mm",
                symbol="c_d",
                required=False,
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the steel.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("damage_angle", "Angle between the straight parts on both sides of the damage.", "deg", "φ_d"),
            Output("radius", "Radius of curvature.", "mm", "R"),
            Output("strain_ratio", "Largest strain over the yield strain.", "1", "μ"),
            Output("utilization", "Strain ratio over the limit of 100.", "1", "η"),
            Output(
                "shortening",
                "Expected shortening of the member after straightening, for damage up to 24 degrees.",
                "mm",
                "S",
            ),
            Output("largest_strain", "Largest strain at the edge of the element.", "1", "ε_max", intermediate=True),
            Output("yield_radius", "Radius at which the edge starts to yield.", "mm", "R_y", intermediate=True),
        ),
        formulas=(
            "φ_d = atan(r_1/L_1) + atan(r_2/L_2)",
            "1/R = |y_a − 2·y_b + y_c|/s²",
            "R = c_d/(2·sin(φ_d/2)), average radius",
            "ε_max = D/(2·R); R_y = E·D/(2·F_y)",
            "μ = R_y/R; η = μ/100",
            "S = 0.005·D·φ_d, with φ_d in degrees, up to 24°",
        ),
        assumptions=(
            "The section is symmetric about the bending axis, so the edge lies at half the depth.",
            "Plane sections. The offsets are measured from a straight line along the member.",
        ),
        limitations=(
            "The average radius hides a sharper bend. Use the three offsets at the sharpest point where possible.",
            "Cracks, gouges, local bulges and twisting need their own inspection.",
            "The manual advises against straightening the same place more than twice.",
            "The manual is from 1998. Check the current rules of the bridge owner and of AASHTO for heat straightening.",
        ),
        sources=(
            fhwa(
                "heat_straightening",
                "Chapter 3 and Eq. 4.2",
                "Equations 3.1 to 3.9 with Example 3.1, and the shortening of straightened plates.",
            ),
        ),
        related=(
            "mechanical/G-7661",
            "mechanical/G-7664",
        ),
        formula=_formula,
    )
)
