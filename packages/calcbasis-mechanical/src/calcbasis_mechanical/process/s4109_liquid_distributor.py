"""mechanical/S-4109 — orifice distributor of a packed column."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, register

from ._common import DISTRIBUTOR, MECHANICS, G, positive, share

CALC_ID = "mechanical/S-4109"


def _formula(v, ctx):
    if (v["hole_diameter"] is None) == (v["liquid_head"] is None):
        raise CalcError(
            "invalid_value" if v["hole_diameter"] is not None else "missing_input",
            f"{CALC_ID}: give either hole_diameter or liquid_head.",
            hint="With one of them the calculation finds the other.",
        )
    flow, area = v["liquid_flow"] / 3600.0, math.pi * (v["column_diameter"] / 1000.0) ** 2 / 4.0
    points = v["points"] or math.ceil(v["point_density"] * area * (1.0 - 1e-9))
    single = flow / points
    k = v["orifice_coefficient"]
    if v["hole_diameter"] is not None:
        hole = v["hole_diameter"] / 1000.0
        head = (single / (k * math.pi * hole**2 / 4.0)) ** 2 / (2.0 * G)
    else:
        head = v["liquid_head"] / 1000.0
        hole = math.sqrt(4.0 * single / (math.pi * k * math.sqrt(2.0 * G * head)))
    low = head * v["turndown"] ** 2
    wave = v["level_tolerance"] / 1000.0
    out = {
        "points": points,
        "hole": hole * 1000.0,
        "head": head * 1000.0,
        "head_at_turndown": low * 1000.0,
        "point_flow": single * 3.6e6,
        "points_per_area": points / area,
        "liquid_load": v["liquid_flow"] / area,
    }
    if wave < low:
        out["flow_spread"] = math.sqrt(1.0 + wave / low) - math.sqrt(1.0 - wave / low)
    if low < 0.05 * (1.0 - 1e-9):
        ctx.warn(
            "shallow", "At the lowest flow the liquid stands less than 50 mm (about 2 in) deep; waves upset the flow."
        )
    if not 43.0 <= points / area <= 108.0:
        ctx.warn("point_density_range", "Most packings work with 43 to 108 points per m² (4 to 10 per square foot).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Liquid distributor of a packed column",
        version="1.0.0",
        summary=(
            "Number of pour points of an orifice distributor, the hole diameter for a liquid depth or the depth "
            "for a hole, and how much the flow differs between the points when the liquid is not level."
        ),
        keywords=(
            "liquid distributor",
            "packed column distributor",
            "pour point density",
            "drip points",
            "orifice distributor holes",
            "distributor turndown",
            "液体分布器",
            "布液点密度",
            "喷淋点",
            "填料塔分布器",
            "分布器孔径",
        ),
        inputs=(
            positive("liquid_flow", "Liquid flow at normal load.", "m**3/h", "Q"),
            positive("column_diameter", "Inside diameter of the column.", "mm", "D"),
            positive(
                "point_density",
                "Pour points per area of the column.",
                "1/m**2",
                "z_g",
                required=False,
                default=75.0,
                default_reason="7 per square foot, the middle of the usual range",
            ),
            Param(
                "points",
                "Number of points, instead of the density.",
                unit="1",
                symbol="n_g",
                whole=True,
                required=False,
                hard_min=1,
                hard_max=100000,
            ),
            positive("hole_diameter", "Diameter of the holes. Give this or liquid_head.", "mm", "d_g", required=False),
            positive(
                "liquid_head",
                "Depth of the liquid above the holes. Give this or hole_diameter.",
                "mm",
                "h_g",
                required=False,
            ),
            share(
                "orifice_coefficient",
                "Flow coefficient of the holes.",
                "K_o",
                required=False,
                default=0.707,
                default_reason="punched holes",
            ),
            share(
                "turndown",
                "Lowest flow over normal flow.",
                "x_t",
                required=False,
                default=1.0,
                default_reason="no part load",
            ),
            positive(
                "level_tolerance",
                "How far the depth differs from the mean, up and down, by waves or tilt.",
                "mm",
                "y",
                required=False,
                default=6.35,
                default_reason="a quarter inch, as in the source",
            ),
        ),
        checks=(
            Check(
                "hole_fits",
                "hard",
                "A hole must be smaller than the column",
                lambda v: v["hole_diameter"] is None or v["hole_diameter"] < v["column_diameter"],
                hint="Check the units of the hole.",
            ),
        ),
        outputs=(
            Output("points", "Number of pour points.", "1", "n"),
            Output("hole", "Diameter of the holes.", "mm", "d_o"),
            Output("head", "Depth of the liquid at normal flow.", "mm", "h"),
            Output("head_at_turndown", "Depth at the lowest flow.", "mm", "h_t"),
            Output(
                "flow_spread",
                "Difference between the highest and the lowest point flow over the mean, at the lowest flow.",
                "1",
                "x_q",
            ),
            Output("point_flow", "Flow per point.", "L/h", "q"),
            Output("points_per_area", "Pour points per area.", "1/m**2", "z"),
            Output("liquid_load", "Liquid flow per area.", "m/h", "u_l"),
        ),
        formulas=(
            "n = z_g·π·D²/4, rounded up, or n = n_g",
            "q = Q/n = K_o·(π·d_o²/4)·√(2·g·h), solved for d_o or h; d_o = d_g or h = h_g",
            "h_t = h·x_t²",
            "x_q = √(1 + y/h_t) − √(1 − y/h_t)",
            "z = 4·n/(π·D²), u_l = 4·Q/(π·D²)",
        ),
        assumptions=(
            ("All holes are equal, and the liquid runs out freely."),
            ("The points are spread evenly over the whole section of the column, also near the wall."),
        ),
        limitations=(
            ("Packings with a large surface need more points; ask the supplier."),
            ("Dirt closes small holes. Put a strainer before the distributor."),
            ("The sum of tilt, waves and flow in the trough counts for the difference in depth."),
        ),
        sources=(
            DISTRIBUTOR,
            MECHANICS,
        ),
        related=(
            "mechanical/S-4106",
            "mechanical/S-4103",
            "mechanical/S-4107",
        ),
        formula=_formula,
    )
)
