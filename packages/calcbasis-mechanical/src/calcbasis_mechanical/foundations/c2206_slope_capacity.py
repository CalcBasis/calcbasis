"""mechanical/C-2206 — Bearing capacity of a footing on or near a slope (Meyerhof, FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import fhwa_soils, not_negative, positive
from ._ground import _between as between

CALC_ID = "mechanical/C-2206"

_TENS = tuple(10.0 * k for k in range(10))
_FIVES = tuple(5.0 * k for k in range(10))
_HALVES = tuple(0.5 * k for k in range(10))
_FLAT = (5.14, 4.24, 3.39, 2.47, 1.52, 0.51, 0.0)
_STABILITY = (0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 5.53)
# Figure 8-18b: N_cq by the slope angle, one row for each stability number, base at the surface
_SLOPE_CLAY = (
    tuple(5.14 - 2.0 * math.radians(a) for a in _TENS),
    (4.24, 4.05, 3.84, 3.55, 3.27, 2.97, 2.60, 2.27, 1.90, 1.49),
    (3.39, 3.28, 3.15, 2.94, 2.70, 2.43, 2.12, 1.79, 1.39, 0.99),
    (2.47, 2.41, 2.30, 2.16, 1.99, 1.78, 1.51, 1.22, 0.87, 0.50),
    (1.52, 1.46, 1.39, 1.31, 1.21, 1.07, 0.89, 0.67, 0.37, 0.0),
    (0.51, 0.51, 0.50, 0.46, 0.38, 0.28, 0.09, 0.0, 0.0, 0.0),
    (0.0,) * 10,
)
_SLOPE_CLAY_DEEP = (7.0, 6.74, 6.39, 5.94, 5.39, 4.82, 4.19, 3.50, 2.79, 2.03)
# Figure 8-18e: N_cq by b/B or b/H_s in steps of 0.5, for slopes of 0, 30, 60 and 90 degrees
_CREST_CLAY = {
    0.0: (
        (5.14,) * 10,
        (4.09, 4.82, 5.11, *(5.14,) * 7),
        (3.05, 4.06, 4.84, 5.12, *(5.14,) * 6),
        (2.0, 3.07, 3.98, 4.59, 4.98, *(5.14,) * 5),
    ),
    2.0: (
        (3.39,) * 10,
        (2.94, 3.16, 3.28, 3.34, *(3.39,) * 6),
        (2.12, 2.62, 3.0, 3.2, 3.31, 3.37, *(3.39,) * 4),
        (0.99, 1.74, 2.28, 2.67, 2.98, 3.17, 3.28, 3.35, 3.39, 3.39),
    ),
    4.0: (
        (1.52,) * 10,
        (1.2, 1.38, 1.47, 1.5, *(1.52,) * 6),
        (0.53, 0.8, 1.08, 1.29, 1.39, 1.46, *(1.52,) * 4),
        (0.0, 0.0, 0.07, 0.57, 0.96, 1.2, 1.33, 1.41, 1.46, 1.52),
    ),
    5.53: ((0.0,) * 10,) * 4,
}
_CREST_CLAY_DEEP = (
    (7.0,) * 10,
    (5.94, 6.22, 6.52, 6.76, 6.93, *(7.0,) * 5),
    (4.19, 4.88, 5.5, 5.99, 6.4, 6.74, 6.97, *(7.0,) * 3),
    (2.03, 3.06, 3.98, 4.65, 5.25, 5.79, 6.27, 6.65, 6.87, 7.0),
)
# Figure 8-18c: N_gamma,q by the slope angle in steps of 5 degrees; base at the surface, and as deep as wide
_SLOPE_SAND = {
    30.0: ((17.5, 15.3, 12.8, 10.0, 7.6, 4.9, 2.3), (61.0, 56.5, 50.5, 44.0, 36.5, 30.0, 24.4)),
    40.0: (
        (98.0, 80.0, 62.0, 47.5, 34.5, 24.0, 15.6, 8.1, 3.8),
        (245.0, 215.0, 185.0, 154.0, 129.0, 102.0, 77.0, 54.0, 37.0),
    ),
    45.0: (
        (266.0, 200.0, 152.0, 115.0, 85.0, 57.0, 37.0, 21.6, 11.0, 4.8),
        (586.0, 499.0, 413.0, 331.0, 256.0, 187.0, 139.0, 99.0, 74.0, 53.0),
    ),
}
# Figure 8-18f: N_gamma,q by b/B, for the slope angles of the chart
_RATIOS = (0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0)
_CREST_SAND = {
    30.0: (
        (0.0, 30.0),
        ((15.4,) * 9, (2.6, 6.8, 10.8, 13.5, 15.2, *(15.4,) * 4)),
        ((57.0,) * 9, (23.5, 34.0, 39.5, 45.0, 48.0, 53.5, 57.0, 57.0, 57.0)),
    ),
    40.0: (
        (0.0, 20.0, 40.0),
        (
            (94.0,) * 9,
            (33.0, 42.5, 53.0, 63.0, 71.5, 83.0, 89.0, 93.0, 94.0),
            (3.3, 19.5, 34.5, 47.0, 58.0, 75.0, 88.0, 93.0, 94.0),
        ),
        (
            (244.0,) * 9,
            (127.0, 140.0, 152.0, 166.0, 178.0, 197.0, 212.0, 221.0, 229.0),
            (38.0, 60.0, 84.0, 108.0, 127.0, 157.0, 184.0, 199.0, 213.0),
        ),
    ),
}


def _over_angle(angle, table):
    """Interpolate the logarithm between the friction angles of the charts."""
    known = sorted(table)
    return math.exp(between(angle, known, [math.log(table[a]) for a in known]))


def _clay(place, slope, stability, near, by_width, by_height):
    angles = (0.0, 30.0, 60.0, 90.0)
    if place == "on_slope":
        shallow = between(stability, _STABILITY, [between(slope, _TENS, row) for row in _SLOPE_CLAY])
        deep = between(slope, _TENS, _SLOPE_CLAY_DEEP)
    else:
        rows = []
        for number, curves in _CREST_CLAY.items():
            x = min(by_width if number == 0.0 else by_height, 4.5)
            rows.append(between(slope, angles, [between(x, _HALVES, c) for c in curves]))
        shallow = between(stability, tuple(_CREST_CLAY), rows)
        deep = between(slope, angles, [between(min(by_width, 4.5), _HALVES, c) for c in _CREST_CLAY_DEEP])
    return shallow + (deep - shallow) * near if stability == 0.0 else shallow


def _sand(place, slope, angle, near, by_width):
    table = {}
    if place == "on_slope":
        for phi, (shallow, deep) in _SLOPE_SAND.items():
            if slope > phi + 1e-9:
                continue
            low, high = between(slope, _FIVES[: len(shallow)], shallow), between(slope, _FIVES[: len(deep)], deep)
            table[phi] = low + (high - low) * near
    else:
        x = min(by_width, 6.0)
        for phi, (angles, shallow, deep) in _CREST_SAND.items():
            if slope > phi + 1e-9:
                continue
            low, high = (between(slope, angles, [between(x, _RATIOS, c) for c in part]) for part in (shallow, deep))
            table[phi] = low + (high - low) * near
    if not table or angle < min(table) - 1e-9:
        return None
    return _over_angle(angle, table)


def _formula(v, ctx):
    b, depth, height, slope, place = v["width"], v["depth"], v["slope_height"], v["slope_angle"], v["place"]
    gamma, distance = v["unit_weight"], v["edge_distance"]
    if place == "crest" and distance is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a footing beside the crest needs edge_distance.",
            hint="Measure from the edge of the slope to the near edge of the base.",
        )
    distance = distance or 0.0
    near = min(depth / b, 1.0)
    if v["soil"] == "clay":
        strength = v["undrained_strength"]
        if strength is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: clay needs undrained_strength.",
                hint="The charts for clay use a friction angle of 0.",
            )
        stability = 0.0 if b < height * (1.0 - 1e-9) else gamma * height / strength
        if stability > 5.53:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the slope fails by itself; its stability number is {stability:.4g}, above 5.53.",
                hint="Make the slope flatter or lower, or improve the ground.",
            )
        factor = _clay(place, slope, stability, near, distance / b, distance / height)
        flat = between(stability, _STABILITY, _FLAT)
        if stability == 0.0:
            flat += 1.86 * near
        ultimate = factor * strength
        result = {"stability_number": stability}
    else:
        angle = v["friction_angle"]
        if angle is None:
            raise CalcError("missing_input", f"{CALC_ID}: sand needs friction_angle.", hint="The charts start at 30°.")
        top = 45.0 if place == "on_slope" else 40.0
        if not 30.0 <= angle <= top:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the chart covers friction angles of 30° to {top:g}°.",
                hint="Above this range enter the upper limit; it is on the safe side. Below it use a slope stability analysis.",
            )
        factor = _sand(place, slope, angle, near, distance / b)
        if factor is None or slope > angle:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the chart has no value for this slope and friction angle.",
                hint="A slope of more than 30° needs sand of 40°; a sand slope cannot be steeper than its friction angle.",
            )
        flat = _sand(place, 0.0, angle, near, distance / b)
        wet = v["water_factor"]
        ultimate = 0.5 * gamma * b * factor * wet
        result = {}
    ctx.warn("check_slope", "Check the stability of the whole slope with the load of the footing as well.")
    allowable = ultimate / v["safety_factor"]
    result = {
        "ultimate_capacity": ultimate,
        "allowable_capacity": allowable,
        "slope_factor": factor,
        "reduction": 100.0 * factor / flat if flat > 0.0 else 0.0,
        **result,
    }
    if v["pressure"] is not None:
        if allowable <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: nothing is left to carry the footing.",
                hint="Move the footing away from the slope or make the slope flatter.",
            )
        result["utilization"] = use = 100.0 * v["pressure"] / allowable
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The pressure is {use:.4g} % of the allowable pressure.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bearing capacity of a footing on or near a slope (Meyerhof, FHWA)",
        version="1.0.1",
        summary="Ultimate bearing capacity of a strip footing in a slope or beside its crest, in clay or in sand, with the Meyerhof factors of the FHWA manual.",
        keywords=(
            "footing on slope",
            "footing near slope",
            "sloping ground",
            "crest of slope",
            "Meyerhof slope factors",
            "Ncq",
            "bridge abutment footing",
            "斜坡地基承载力",
            "坡顶基础",
            "边坡附近基础",
            "坡肩距离",
            "承载力折减",
            "桥台基础",
            "FHWA",
        ),
        inputs=(
            Param(
                "place",
                "on_slope for a footing in the face of the slope, crest for one on the level ground above it.",
                kind="choice",
                choices=("on_slope", "crest"),
                default="crest",
                default_reason="the usual case",
            ),
            Param(
                "soil",
                "clay under quick loading (friction angle 0), or sand without cohesion.",
                kind="choice",
                choices=("clay", "sand"),
            ),
            positive("width", "Width of the footing.", "m", "B_f"),
            not_negative("depth", "Depth of the base below the ground.", "m", "D_f"),
            positive("slope_height", "Height of the slope.", "m", "H_s"),
            Param(
                "slope_angle",
                "Angle of the slope to the horizontal.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=90.0,
            ),
            not_negative("edge_distance", "Distance from the crest to the near edge of the base.", "m", "b", False),
            positive("unit_weight", "Unit weight of the soil.", "kN/m**3", "γ", hard_max=30.0),
            positive("undrained_strength", "Undrained shear strength of the clay.", "kPa", "c", False),
            Param(
                "friction_angle",
                "Friction angle of the sand.",
                unit="deg",
                symbol="φ",
                hard_min=20.0,
                hard_max=50.0,
                required=False,
            ),
            Param(
                "water_factor",
                "Sand: factor for ground water, 0.5 with water at the base or higher, 1 with water 1.5 widths below it.",
                unit="1",
                symbol="C_w",
                default=1.0,
                default_reason="no water near the footing",
                hard_min=0.5,
                hard_max=1.0,
            ),
            positive(
                "safety_factor",
                "Safety factor.",
                "1",
                "F_S",
                default=3.0,
                default_reason="the usual value for footings",
            ),
            positive("pressure", "Pressure below the base, for a check.", "kPa", "q", False),
        ),
        outputs=(
            Output("ultimate_capacity", "Ultimate bearing capacity.", "kPa", "q_ult"),
            Output("allowable_capacity", "Ultimate capacity over the safety factor.", "kPa", "q_all"),
            Output("slope_factor", "Factor of the chart, N_cq for clay or N_γq for sand.", "1", "N_s"),
            Output("reduction", "Capacity in percent of that on level ground from the same chart.", "percent", "R_s"),
            Output("stability_number", "Stability number of the slope, clay only.", "1", "N_0"),
            Output("utilization", "Pressure over the allowable one.", "percent", "η"),
        ),
        formulas=(
            "clay: q_ult = c·N_cq",
            "sand: q_ult = 0.5·γ·B_f·N_γq·C_w",
            "N_0 = 0 for B_f < H_s, else γ·H_s/c",
            "D_f/B_f from 0 to 1: straight line between the two sets of curves",
            "q_all = q_ult/F_S",
        ),
        assumptions=(
            "The footing is a long strip parallel to the slope, with a vertical load in its centre.",
            "The curves were read from the figure to about two to five percent; the logarithm of N_γq is interpolated over the friction angle.",
            "For clay with N_0 above 0 the gain from the depth is left out, since the chart has no curves for it.",
            "A base deeper than its width counts as deep as it is wide.",
        ),
        limitations=(
            SCOPE,
            "Soil with both cohesion and friction is not covered by the charts.",
            "The settlement of the slope is not computed.",
        ),
        sources=(
            fhwa_soils(
                "8.4.3.6, equation 8-10, Figure 8-18",
                "Modified factors after Meyerhof (1957) for footings on and near slopes.",
            ),
        ),
        related=(
            "mechanical/C-2201",
            "mechanical/C-2405",
            "mechanical/C-2406",
            "mechanical/C-2205",
        ),
        formula=_formula,
    )
)
