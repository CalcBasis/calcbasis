"""mechanical/G-7305 — forces in sag rods, diagonal rods and struts of a sloping purlin roof."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g7301_purlin_biaxial_bending import minor_axis

CALC_ID = "mechanical/G-7305"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
RODS = {"one": ("one_at_midspan", 2.0), "two": ("two_at_third_points", 3.0)}

STATICS = Source(
    title="Rod lines, diagonal rods and struts between purlins, statics",
    license_status="own_derivation",
    note="Every purlin is a continuous beam over the rod lines in the plane of the roof, as in mechanical/G-7301. A rod "
    "line collects the forces of all purlins below it, and the diagonal rods of the last panel bring them to the frames.",
)


def _formula(v, ctx):
    key, parts = RODS[v["rod_lines"]]
    alpha = math.radians(v["roof_slope"])
    parallel = v["purlin_load"] * math.sin(alpha)
    one = minor_axis(key, parallel, v["span"] / 1e3)[2]
    count = round(v["purlins"])
    collected = one * count
    beta = math.atan2(v["purlin_spacing"], v["span"] / parts)
    if v["rod_lines"] == "one":
        diagonal, strut = collected / (2.0 * math.sin(beta)), 0.0
    else:
        diagonal, strut = collected / math.sin(beta), collected / math.tan(beta)
    if math.degrees(beta) < 25.0:
        ctx.warn("flat_diagonal", "The diagonal rods are flatter than 25°, so their force is large.")
    out = {
        "force_per_purlin": one,
        "sag_rod_force": collected,
        "diagonal_rod_force": diagonal,
        "strut_force": strut,
        "diagonal_angle": math.degrees(beta),
        "slope_load": parallel,
    }
    if v["design_strength"] is not None:
        out["sag_rod_area"] = collected * 1e3 / v["design_strength"]
        out["diagonal_rod_area"] = diagonal * 1e3 / v["design_strength"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sag rods of a purlin roof: rod, diagonal rod and strut forces",
        version="1.0.0",
        summary=(
            "Tension in the sag rods between purlins of a sloping roof, collected up the slope, with the force in the "
            "diagonal rods of the last panel, the strut between them and the rod areas needed."
        ),
        keywords=(
            "sag rod force",
            "purlin sag rod design",
            "diagonal sag rod tension",
            "sag rod strut",
            "tie rod between purlins",
            "sloping roof purlin restraint force",
            "拉条 斜拉条 内力",
            "檩条 撑杆 压力",
            "屋面 拉条 面积",
        ),
        inputs=(
            Param(
                "purlin_load",
                "Vertical design load on one purlin per length of purlin.",
                unit="kN/m",
                symbol="q",
                **_POS,
            ),
            Param("roof_slope", "Angle of the roof to the horizontal.", unit="deg", symbol="α", hard_max=60.0, **_POS),
            Param("span", "Purlin span between frames.", unit="mm", symbol="L", **_POS),
            Param("purlin_spacing", "Distance between purlins along the slope.", unit="mm", symbol="s", **_POS),
            Param(
                "purlins",
                "Number of purlins whose load runs into the diagonal rods.",
                symbol="n",
                whole=True,
                hard_min=1.0,
                hard_max=60.0,
            ),
            Param(
                "rod_lines",
                "one: at midspan. two: at the third points, with a strut between them in the panel of the diagonals.",
                kind="choice",
                choices=("one", "two"),
            ),
            Param(
                "design_strength",
                "Design strength of the rod for its threaded area.",
                unit="MPa",
                symbol="f",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("sag_rod_force", "Tension in the highest straight rod.", "kN", "N_s"),
            Output("diagonal_rod_force", "Tension in each diagonal rod.", "kN", "N_d"),
            Output("strut_force", "Compression in the strut between two rod lines.", "kN", "N_c"),
            Output("sag_rod_area", "Threaded area needed for the straight rod.", "mm^2", "A_s"),
            Output("diagonal_rod_area", "Threaded area needed for a diagonal rod.", "mm^2", "A_d"),
            Output("force_per_purlin", "Force one purlin gives to one rod line.", "kN", "N_1", intermediate=True),
            Output("diagonal_angle", "Angle between diagonal rod and purlin.", "deg", "β", intermediate=True),
            Output("slope_load", "Load down the slope per length.", "kN/m", "q_p", intermediate=True),
        ),
        formulas=(
            "q_p = q·sin α",
            "one line: N_1 = 0.625·q_p·L; two lines: N_1 = 0.367·q_p·L",
            "N_s = n·N_1",
            "tan β = s/(L/2) for one line, s/(L/3) for two",
            "one line: N_d = N_s/(2·sin β), N_c = 0",
            "two lines: N_d = N_s/sin β, N_c = N_s/tan β",
            "A_s = N_s/f, A_d = N_d/f",
        ),
        assumptions=(
            "The sheeting takes no load in the plane of the roof.",
            "Two diagonals meet at a single rod line; with two lines each has its own diagonal to the nearer frame.",
            "All n purlins carry the same load. N_s includes the purlin at the lower end of the diagonals.",
        ),
        limitations=(
            "Under wind suction the free flange is the lower one and needs its own restraint.",
            "The two roof sides balance each other at a ridge only if they carry the same load.",
            "The strut and the purlins that take rod forces must be checked for compression.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-7301", "mechanical/G-7302", "mechanical/G-7306"),
        formula=_formula,
    )
)
