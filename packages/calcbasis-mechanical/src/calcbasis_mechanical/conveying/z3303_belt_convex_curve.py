"""mechanical/Z-3303 — least radius of a convex vertical curve and its idler load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    BELT_KIND,
    BELT_WIDTH,
    LOWEST_TENSION,
    MODULUS,
    RATED_TENSION,
    TROUGH_ANGLE,
    TROUGH_STRAIN,
    belt_code,
    modulus_of,
    scope_error,
)

CALC_ID = "mechanical/Z-3303"


def _formula(v, ctx):
    width, high = v["belt_width"] / 1000.0, v["curve_tension"]
    low = high if v["low_tension"] is None else v["low_tension"]
    if low > high:
        raise CalcError("invalid_value", f"{CALC_ID}: low_tension is above curve_tension.", hint="Swap them.")
    if high >= v["rated_tension"]:
        raise scope_error(CALC_ID, "the tension at the curve reaches the rated tension.", "Use a stronger belt.")
    if low <= LOWEST_TENSION:
        raise scope_error(CALC_ID, "the code wants more than 4.5 kN/m at the curve.", "Raise the take-up weight.")
    stretch = width * modulus_of(CALC_ID, v, ctx) * math.sin(math.radians(v["trough_angle"]))
    edge = stretch / (4.5 * (v["rated_tension"] - high))
    centre = stretch / (9.0 * (low - LOWEST_TENSION))
    needed = max(edge, centre, 12.0 * width)
    radius = needed if v["radius"] is None else v["radius"]
    out = {"needed_radius": needed, "edge_radius": edge, "centre_radius": centre}
    if v["trough_angle"] > 30.0:
        ctx.warn("deep_trough", "The least radius of 12 belt widths was given for trough angles up to 30 deg.")
    if radius < needed:
        ctx.warn("tight_curve", "The radius built is smaller than the radius needed.")
    pitch, turn = v["idler_spacing"], v["slope_change"]
    if pitch is not None:
        if pitch >= radius:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the spacing must be less than the radius.", hint="Use metres."
            )
        out["idler_extra_load"] = 2.0 * high * width * math.sin(pitch / radius / 2.0)
    if turn is not None:
        arc = radius * math.radians(turn)
        out["curve_length"] = arc
        if pitch is not None:
            out["idler_spacings"] = max(3, math.ceil(arc / pitch - 1e-9))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least radius of a convex vertical curve and its idler load",
        version="1.0.0",
        summary="Radius of a convex curve at which the belt edges are not overstressed and the middle keeps its tension, with the extra load on the idlers from the belt tension.",
        keywords=(
            "convex curve radius",
            "belt edge stress",
            "idler load on curve",
            "vertical curve",
            "凸弧段半径",
            "带边应力",
            "托辊附加载荷",
            "凸形曲线",
            "中部起皱",
        ),
        inputs=(
            BELT_WIDTH,
            TROUGH_ANGLE,
            RATED_TENSION,
            BELT_KIND,
            MODULUS,
            Param(
                "curve_tension",
                "Highest belt tension at the curve per width.",
                unit="kN/m",
                symbol="T_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "low_tension",
                "Lowest tension at the curve per width, for the middle of the belt.",
                unit="kN/m",
                symbol="T_cl",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "idler_spacing",
                "Spacing of the idlers on the curve; the code asks for 40 to 50 % of the normal spacing and at least three spacings.",
                unit="m",
                symbol="P_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radius",
                "Radius built, for the idler load. Without it the radius needed is used.",
                unit="m",
                symbol="R_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slope_change",
                "Change of the slope over the curve, for its length.",
                unit="deg",
                symbol="Δδ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=40.0,
            ),
        ),
        outputs=(
            Output("needed_radius", "Largest of the radii below and 12 belt widths.", "m", "R_c"),
            Output("edge_radius", "Radius against overstress of the edges.", "m", "R_e"),
            Output("centre_radius", "Radius for enough tension in the middle.", "m", "R_m"),
            Output("idler_extra_load", "Extra load on each idler set from the belt tension.", "kN", "F_k"),
            Output("curve_length", "Length of the arc.", "m", "L_c"),
            Output("idler_spacings", "Least number of idler spacings on the arc.", "1", "n_k"),
        ),
        formulas=(
            "R_e = B·E·sin λ/(4.5·(T_m − T_c))",
            "R_m = B·E·sin λ/(9·(T_cl − 4.5 kN/m))",
            "R_c = max(R_e, R_m, 12·B)",
            "F_k = 2·T_c·B·sin(P_k/(2·R)), L_c = R·Δδ, n_k = max(3, L_c/P_k)",
        ),
        assumptions=(
            "Three equal rollers.",
            "The belt tension is the same on both sides of an idler set.",
        ),
        limitations=(
            "The extra load comes on top of the weight of belt and material: see mechanical/Z-4001.",
            "If the belt is so fast that the load leaves it, a curve does not help.",
        ),
        sources=(
            belt_code(
                "Clauses 8.8.4.7 and 8.9.2 and annex G, equations 38 to 40",
                "Read for both conditions, the least radius of 12 belt widths, the spacing of the idlers and the typical modulus of the belts.",
            ),
            TROUGH_STRAIN,
        ),
        related=(
            "mechanical/Z-3301",
            "mechanical/Z-3305",
            "mechanical/Z-4001",
            "mechanical/Z-3001",
        ),
        formula=_formula,
    )
)
