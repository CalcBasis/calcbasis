"""mechanical/C-8501 — Vibration of the ground at a distance from a machine foundation (GB 50040)."""

from __future__ import annotations

import math
from itertools import pairwise

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive
from ._machine import SCOPE

CALC_ID = "mechanical/C-8501"
_RADII = (0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0)
_XI = {
    "clay_silt_sand": (
        (0.70, 0.95),
        (0.55, 0.55),
        (0.45, 0.45),
        (0.40, 0.40),
        (0.35, 0.35),
        (0.25, 0.30),
        (0.23, 0.30),
        (0.15, 0.20),
    ),
    "saturated_soft": (
        (0.70, 0.95),
        (0.50, 0.55),
        (0.40, 0.40),
        (0.35, 0.40),
        (0.23, 0.30),
        (0.22, 0.30),
        (0.20, 0.25),
        (0.10, 0.20),
    ),
    "rock": (
        (0.80, 0.95),
        (0.70, 0.80),
        (0.65, 0.70),
        (0.60, 0.65),
        (0.55, 0.60),
        (0.50, 0.55),
        (0.45, 0.50),
        (0.25, 0.35),
    ),
}
# in s/m
_ALPHA = {
    "shale_limestone": (0.385e-3, 0.485e-3),
    "sandstone": (0.580e-3, 0.775e-3),
    "hard_clay": (0.385e-3, 0.525e-3),
    "medium_dense_gravel": (0.850e-3, 1.100e-3),
    "plastic_clay_or_medium_dense_coarse_sand": (0.965e-3, 1.200e-3),
    "soft_clay_silt_or_loose_medium_sand": (1.255e-3, 1.450e-3),
    "muddy_clay_or_saturated_fine_sand": (1.200e-3, 1.300e-3),
    "recent_clay_or_dry_loose_sand": (1.800e-3, 2.050e-3),
}
_SHAPE = ((10.0, 1.00), (12.0, 0.96), (14.0, 0.92), (16.0, 0.88), (20.0, 0.80))


def _line(points, x):
    if x <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in pairwise(points):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def _formula(v, ctx):
    area = v["base_area"]
    radius = math.sqrt(area / math.pi)
    shape = 1.0
    if v["shape"] == "rectangle":
        shape = _line(_SHAPE, area)
        radius *= shape
    place = {"slow": 0, "middle": 1, "fast": 2}[v["decay"]]

    def pick(low: float, high: float) -> float:
        return (low, (low + high) / 2.0, high)[place]

    xi = v["wave_share"]
    if xi is None:
        xi = _line([(r, pick(*pair)) for r, pair in zip(_RADII, _XI[v["ground"]], strict=True)], radius)
    alpha = v["absorption"]
    if alpha is None:
        if v["soil"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give soil or absorption.",
                hint="The energy that the soil absorbs depends on its kind.",
            )
        alpha = pick(*_ALPHA[v["soil"]])
    f0, start = v["frequency"], v["displacement"]

    def left(r: float) -> float:
        near = radius / r
        return (near * xi + math.sqrt(near) * (1.0 - xi)) * math.exp(-f0 * alpha * (r - radius))

    result = {"equivalent_radius": radius, "shape_factor": shape, "wave_share_used": xi, "absorption_used": alpha}
    far = v["distance"]
    if far is None and v["allowed_displacement"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give distance or allowed_displacement.",
            hint="With a distance you get the vibration there, with a limit the distance.",
        )
    if far is not None:
        if far < radius * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the point is closer than the radius {radius:.3g} m of the equal circle.",
                hint="distance starts at the centre of the foundation.",
            )
        part = left(far)
        result |= {
            "ground_displacement": part * start,
            "remaining_share": 100.0 * part,
            "ground_velocity": 2.0 * math.pi * f0 * part * start / 1000.0,
        }
    limit = v["allowed_displacement"]
    if limit is not None:
        if far is not None:
            use = 100.0 * result["ground_displacement"] / limit
            result["utilization"] = use
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn("vibration_too_large", f"The vibration of the ground is {use:.4g} % of the limit.")
        near, away = radius, 2.0 * radius
        if start <= limit:
            result["least_distance"] = radius
        else:
            while left(away) * start > limit:
                away *= 2.0
                if away > 1e5:
                    raise CalcError(
                        "out_of_scope",
                        f"{CALC_ID}: the vibration does not fall below the limit within 100 km.",
                        hint="Check the units of displacement and limit.",
                    )
            for _ in range(80):
                half = (near + away) / 2.0
                near, away = (half, away) if left(half) * start > limit else (near, half)
            result["least_distance"] = away
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Vibration of the ground at a distance from a machine foundation (GB 50040)",
        version="1.0.0",
        summary="Displacement and velocity of the ground at a distance from a vibrating machine foundation, and the distance at which a limit is kept, to GB 50040-2020, Appendix C.",
        keywords=(
            "ground vibration",
            "attenuation with distance",
            "machine foundation",
            "surface wave",
            "energy absorption coefficient",
            "distance to sensitive equipment",
            "GB 50040",
            "地面振动衰减",
            "振动传播",
            "能量吸收系数",
            "动力机器基础",
            "环境振动",
            "防振距离",
            "精密设备",
        ),
        inputs=(
            positive("displacement", "Amplitude of the foundation, vertical or horizontal.", "um", "u_0"),
            positive(
                "frequency",
                "Frequency of the machine. For a hammer the natural frequency of its foundation.",
                "Hz",
                "f_0",
            ),
            positive("base_area", "Area of the base.", "m**2", "A"),
            Param(
                "shape",
                "Shape of the base.",
                kind="choice",
                choices=("rectangle", "round"),
                default="rectangle",
                default_reason="most blocks are rectangular",
            ),
            positive("distance", "Distance from the centre of the foundation.", "m", "r", False),
            positive("allowed_displacement", "Allowed amplitude of the ground.", "um", "u_a", False),
            Param(
                "ground",
                "Ground for the share of the waves (Table C.0.2). saturated_soft: soft clay or silt with high ground water.",
                kind="choice",
                choices=("clay_silt_sand", "saturated_soft", "rock"),
            ),
            Param(
                "soil",
                "Soil for the energy absorption (Table C.0.3).",
                kind="choice",
                choices=(
                    "shale_limestone",
                    "sandstone",
                    "hard_clay",
                    "medium_dense_gravel",
                    "plastic_clay_or_medium_dense_coarse_sand",
                    "soft_clay_silt_or_loose_medium_sand",
                    "muddy_clay_or_saturated_fine_sand",
                    "recent_clay_or_dry_loose_sand",
                ),
                required=False,
            ),
            Param(
                "decay",
                "Where to read the ranges of the tables. slow: the vibration reaches farthest.",
                kind="choice",
                choices=("slow", "middle", "fast"),
                default="slow",
                default_reason="the larger vibration",
            ),
            Param(
                "wave_share",
                "Factor ξ_0 when you know it. It replaces the table.",
                unit="1",
                symbol="ξ_t",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "absorption",
                "Energy absorption coefficient when you know it from a test. It replaces the table.",
                unit="s/m",
                symbol="α_t",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("ground_displacement", "Amplitude of the ground at the distance.", "um", "u_r"),
            Output("ground_velocity", "Velocity of the ground at the distance.", "mm/s", "v_r"),
            Output("remaining_share", "Share of the vibration that is left.", "percent", "κ_r"),
            Output("utilization", "Amplitude over the allowed one.", "percent", "η"),
            Output("least_distance", "Distance from the centre at which the limit is kept.", "m", "r_a"),
            Output("equivalent_radius", "Radius of the equal circle.", "m", "r_0"),
            Output("shape_factor", "Factor for a rectangular base.", "1", "μ_1"),
            Output("wave_share_used", "Factor for the share of the waves.", "1", "ξ_0"),
            Output("absorption_used", "Energy absorption coefficient.", "s/m", "α_0"),
        ),
        formulas=(
            "r_0 = μ_1·√(A/π), μ_1 = 1 for a round base",
            "rectangle: μ_1 = 1.00, 0.96, 0.92, 0.88, 0.80 for A ≤ 10, 12, 14, 16, ≥ 20 m²",
            "u_r = u_0·(r_0/r·ξ_0 + √(r_0/r)·(1 − ξ_0))·e^(−f_0·α_0·(r − r_0))",
            "v_r = 2·π·f_0·u_r",
        ),
        assumptions=(
            "The ground is flat and even, and the vibration is steady with one frequency.",
            "Between the columns of the tables the values run on a line.",
        ),
        limitations=(
            SCOPE,
            "Measurements on site come first. Layers, rock and ground water can make the vibration larger at some distance.",
            "The second column of the table for ξ_0 is printed as r_0 = 1.9 m. Between 0.5 and 2 this must be 1.0 m, which is used here.",
            "The tables have notes on the depth of ground water and the cover on rock that shift the values. Enter your own values then.",
        ),
        sources=(gb50040("Appendix C", "Decay of ground vibration with distance."),),
        related=(
            "mechanical/C-8502",
            "mechanical/C-8101",
            "mechanical/C-8301",
            "mechanical/C-8008",
        ),
        formula=_formula,
    )
)
