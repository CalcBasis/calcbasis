"""mechanical/K-3014 — crane girder with a lower end."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3014"


def _formula(v, ctx):
    force, first, last = v["reaction"], v["taper_start"], v["taper_end"]
    low, high = v["end_depth"], v["full_depth"]
    wide, thick, web = v["flange_width"], v["flange_thickness"], v["web_thickness"]
    if last <= first or high <= low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the girder does not get deeper away from its support.",
            hint="taper_end must be larger than taper_start, and full_depth larger than end_depth.",
        )
    if low <= 2.0 * thick or web >= wide:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: flanges and webs do not fit into the section.",
            hint="end_depth must be more than two flanges, and web_thickness less than flange_width.",
        )
    slope = (high - low) / ((last - first) * 1000.0)
    stretch = 1.0 + slope**2  # 1/cos² of the slope

    def modulus(depth):
        return (wide * depth**3 - (wide - web) * (depth - 2.0 * thick) ** 3) / (6.0 * depth)

    def moment(x):
        return force * x - v["own_weight"] * x**2 / 2.0

    def stress(x):
        return stretch * moment(x) * 1e6 / modulus(low + slope * (x - first) * 1000.0)

    n = 400
    step = (last - first) / n
    k = max(range(n + 1), key=lambda i: stress(first + i * step))
    a, b = first + max(k - 1, 0) * step, first + min(k + 1, n) * step
    for _ in range(80):
        c, d = a + (b - a) / 3.0, b - (b - a) / 3.0
        if stress(c) < stress(d):
            a = c
        else:
            b = d
    spot = max((first, last, (a + b) / 2.0), key=stress)
    flange = [moment(x) * 1000.0 / (depth - thick) for x, depth in ((first, low), (last, high))]
    out = {
        "slope": math.degrees(math.atan(slope)),
        "end_shear": force * 1000.0 / (web * (low - 2.0 * thick)),
        "start_moment": moment(first),
        "start_stress": stress(first),
        "end_stress": stress(last),
        "largest_stress": stress(spot),
        "place": spot,
        "start_kink": flange[0] * slope,
        "end_kink": flange[1] * slope,
    }
    if (v["bend_radius"] is None) != (v["web_spacing"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: bend_radius and web_spacing belong together.",
            hint="Enter both for a rounded bend, or leave both empty.",
        )
    if v["bend_radius"] is not None:
        line = max(flange) * math.sqrt(stretch) * 1000.0 / v["bend_radius"]  # N/mm along the arc
        out["bend_load"] = line
        out["bend_stress"] = 6.0 * line * v["web_spacing"] ** 2 / (8.0 * wide * thick**2)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane girder with a lower end",
        version="1.0.0",
        summary="Largest bending stress along the sloped end of a crane girder, web shear at the support, and the forces where the bottom flange bends, for a sharp or a rounded bend.",
        keywords=(
            "tapered end crane girder stress",
            "variable depth box girder end",
            "bottom flange kink force girder",
            "curved flange radial pressure girder end",
            "主梁 变高度 端部 强度",
            "箱形梁 梁端 折线 圆弧 过渡",
            "主梁端部变截面 下翼缘折角",
        ),
        inputs=(
            positive("reaction", "Support force of the girder.", "kN", "R"),
            optional_zero("own_weight", "Load spread along the girder.", "kN/m", "q", "included in the support force"),
            positive("taper_start", "Support to the place where the girder starts to get deeper.", "m", "x_1"),
            positive("taper_end", "Support to the place where it has its full depth.", "m", "x_2"),
            positive("end_depth", "Depth at the support.", "mm", "h_1"),
            positive("full_depth", "Full depth.", "mm", "h_2"),
            positive("flange_width", "Width of each flange.", "mm", "b"),
            positive("flange_thickness", "Thickness of each flange.", "mm", "t_f"),
            positive("web_thickness", "Thickness of all webs together.", "mm", "t_w"),
            positive(
                "bend_radius",
                "Radius of the bottom flange where it bends. Empty: sharp bend.",
                "mm",
                "r",
                required=False,
            ),
            positive(
                "web_spacing",
                "Clear distance between the webs of a box girder, for the rounded bend.",
                "mm",
                "b_0",
                required=False,
            ),
        ),
        outputs=(
            Output("largest_stress", "Largest bending stress along the slope.", "MPa", "σ_max"),
            Output("place", "Distance of this stress from the support.", "m", "x_m"),
            Output("start_stress", "Bending stress where the slope starts.", "MPa", "σ_1"),
            Output("end_stress", "Bending stress where the slope ends.", "MPa", "σ_2"),
            Output("start_moment", "Bending moment where the slope starts.", "kN*m", "M_1"),
            Output("end_shear", "Shear stress in the webs at the support.", "MPa", "τ"),
            Output("slope", "Slope of the bottom flange.", "deg", "α"),
            Output("start_kink", "Force that pulls the flange off the webs where the slope starts.", "kN", "K_1"),
            Output("end_kink", "Force that presses the flange on the webs where the slope ends.", "kN", "K_2"),
            Output("bend_load", "Load across the flange along a rounded bend.", "N/mm", "p"),
            Output("bend_stress", "Bending stress in the flange between the webs at a rounded bend.", "MPa", "σ_b"),
        ),
        formulas=(
            "tan α = (h_2 − h_1)/(x_2 − x_1), h(x) = h_1 + (x − x_1)·tan α",
            "M(x) = R·x − q·x²/2",
            "W(h) = [b·h³ − (b − t_w)·(h − 2·t_f)³]/(6·h)",
            "σ(x) = M(x)/[W(h(x))·cos²α], σ_1 = σ(x_1), σ_2 = σ(x_2), σ_max = σ(x_m) = max σ(x)",
            "τ = R/[t_w·(h_1 − 2·t_f)]",
            "K_1 = M(x_1)·tan α/(h_1 − t_f), K_2 = M(x_2)·tan α/(h_2 − t_f)",
            "p = max[M(x_1)/(h_1 − t_f), M(x_2)/(h_2 − t_f)]/(r·cos α)",
            "σ_b = 6·p·b_0²/(8·b·t_f²)",
        ),
        assumptions=(
            "The top flange is straight, and the bottom flange slopes evenly between the two places.",
            "Both flanges are equal. The girder rests on simple supports.",
            "At a rounded bend the flange spans between two webs like a simple beam.",
        ),
        limitations=(
            "Run it with the trolley close to the slope and with the trolley at the end stop. They give different support forces.",
            "Loads between the support and the slope are not in the moment, apart from the spread load.",
            "Put a stiffener or diaphragm at each sharp bend and design it and its welds for the bend force.",
            "An arc of radius r needs a length of r·tan(α/2) on each side of the bend. Check that it fits into the slope.",
            "Web buckling, wheel load on the rail and fatigue at the bends are separate checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-3007", "mechanical/K-3004", "mechanical/K-3104", "mechanical/K-3302"),
        formula=_formula,
    )
)
