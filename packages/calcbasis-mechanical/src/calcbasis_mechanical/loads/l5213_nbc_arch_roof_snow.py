"""mechanical/L-5213 — snow on arch roofs and domes, National Building Code of Canada 2025, 4.1.6.10."""

from __future__ import annotations

from math import asin, degrees

from calcbasis import CalcError, Calculation, Output, Param, register

from ._nbc_canada import nbc, warn_edition
from ._nbc_snow import GENERAL, GROUND, LOAD_FORMULA, LOW_NOTE, PLACE_NOTE, RoofSnow, length
from .l5207_nbc_snow_load import slope_factor

CALC_ID = "mechanical/L-5213"
STEPS = 2000


def _formula(v, ctx):
    rise, span = v["rise"], v["span"]
    dome = v["roof_shape"] == "dome"
    along = span if dome else v["arch_length"]
    if along is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: an arch roof needs its length.", hint="Give arch_length, across the span."
        )
    ratio = rise / span
    if ratio > 0.5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a circular arc rises at most half its span.",
            hint="Other shapes need their own slopes.",
        )
    roof = RoofSnow({**v, "roof_width": span, "roof_length": along})
    half = span / 2.0
    radius = (half**2 + rise**2) / (2.0 * rise)
    slippery = v["surface"] == "slippery"
    edge = degrees(asin(min(half / radius, 1.0)))
    x30 = radius / 2.0

    def slope(x):
        return degrees(asin(min(x / radius, 1.0)))

    steep = min(ratio / 0.06, 2.0)  # h/(0.06 b) up to h/b = 0.12, 2 above

    def factor(x):
        """C_a downwind on the axis parallel to the wind, with C_w = 1.0."""
        scale = min(x / x30, 1.0) if edge > 30.0 else x / half
        return roof.wind * steep / roof.basic * scale

    x = v["distance"] if v["distance"] is not None else half
    y = v["cross_distance"]
    if y > 0.0 and not dome:
        raise CalcError(
            "conflicting_inputs", f"{CALC_ID}: cross_distance is for domes.", hint="Leave it out for an arch roof."
        )
    if x**2 + y**2 > half**2 * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the point is outside the roof.",
            hint="Distances are measured from the peak in plan.",
        )
    out = {
        "balanced_load": roof.load(1.0, roof.exposure),
        "balanced_load_at_point": roof.load(1.0, roof.exposure, slope_factor(slope((x * x + y * y) ** 0.5), slippery)),
        "edge_angle": edge,
        "slope_at_point": slope((x * x + y * y) ** 0.5),
        "rise_ratio": ratio,
        "basic_factor": roof.basic,
        "exposure_factor": roof.exposure,
        "drift_wind_factor": roof.wind,
        "arc_radius": radius,
    }
    if ratio <= 0.05:
        ctx.warn("no_unbalanced_case", "h/b is not above 0.05: only the full and partial loads apply.")
    else:

        def unbalanced(s):
            return roof.load(factor(s), 1.0, slope_factor(slope(s), slippery))

        points = [half * i / STEPS for i in range(STEPS + 1)]
        points += [p for p in (x30, radius * 0.25881904510252074) if p < half]
        worst = max(points, key=unbalanced)
        at = factor(x) * (1.0 - y / half if dome else 1.0)
        out |= {
            "unbalanced_load": roof.load(at, 1.0, slope_factor(out["slope_at_point"], slippery)),
            "unbalanced_factor": at,
            "largest_unbalanced_load": unbalanced(worst),
            "largest_position": worst,
        }
        if edge > 30.0:
            out["position_30_degrees"] = x30
    warn_edition(ctx)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Snow on arch roofs and domes (NBC Canada 2025)",
        version="1.0.0",
        summary="Balanced and unbalanced snow load on a circular arch roof or a dome in Canada, at any point and at its largest, to the National Building Code 2025.",
        keywords=(
            "NBCC 2025 arch roof snow",
            "curved roof snow load Canada",
            "dome snow load Canada",
            "unbalanced snow arch",
            "加拿大拱形屋面雪荷载",
            "加拿大穹顶雪荷载",
        ),
        inputs=(
            *GROUND,
            Param(
                "roof_shape",
                "Arch roof over a rectangle, or dome over a circle.",
                kind="choice",
                choices=("arch", "dome"),
                default="arch",
                default_reason="Barrel roofs are more common.",
            ),
            length("rise", "Rise of the arch from the eaves to the peak.", "h"),
            length("span", "Width of the arch, or diameter of the dome.", "b"),
            length("arch_length", "Length of the arch roof across the span.", "l", required=False),
            Param(
                "surface",
                "Surface: slippery only where snow and ice can slide completely off the roof.",
                kind="choice",
                choices=("normal", "slippery"),
                default="normal",
                default_reason="Safe side.",
            ),
            Param(
                "distance",
                "Horizontal distance from the peak, downwind, of the point where the load is wanted. Left out, the edge.",
                unit="m",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "cross_distance",
                "Dome only: distance of the point from the axis parallel to the wind.",
                unit="m",
                symbol="y",
                default=0.0,
                default_reason="Point on the axis.",
                hard_min=0.0,
            ),
            *GENERAL,
        ),
        outputs=(
            Output("balanced_load", "Uniform load at the peak.", "kPa", "S"),
            Output("largest_unbalanced_load", "Largest load of the unbalanced case, on the axis.", "kPa", "S_max"),
            Output("largest_position", "Distance of that point from the peak.", "m", "x_m"),
            Output("unbalanced_load", "Unbalanced load at the point; the upwind half has none.", "kPa", "S_u"),
            Output("balanced_load_at_point", "Uniform load at the point, with its slope.", "kPa", "S_x"),
            Output("unbalanced_factor", "Accumulation factor at the point.", "1", "C_a"),
            Output("edge_angle", "Slope at the edge.", "deg", "α_e"),
            Output("slope_at_point", "Slope at the point.", "deg", "α"),
            Output("position_30_degrees", "Distance from the peak where the slope is 30°.", "m", "x_30"),
            Output("rise_ratio", "Rise over span.", "1", "h/b"),
            Output("basic_factor", "Basic roof snow load factor.", "1", "C_b"),
            Output("exposure_factor", "Wind exposure factor of the uniform load.", "1", "C_w"),
            Output("drift_wind_factor", "Winter wind factor.", "1", "F_ws", True),
            Output("arc_radius", "Radius of the arc.", "m", "R", True),
        ),
        formulas=(
            LOAD_FORMULA,
            "α_e ≤ 30°: C_a = F_ws x h/(0.03 C_b C_w b²) for 0.05 < h/b ≤ 0.12, F_ws 4 x/(C_b C_w b) above",
            "α_e > 30°, x < x_30: C_a = F_ws x h/(0.06 C_b C_w x_30 b) for h/b ≤ 0.12, F_ws 2 x/(C_b C_w x_30) above",
            "α_e > 30°, x ≥ x_30: C_a = F_ws h/(0.06 C_b C_w b) for h/b ≤ 0.12, F_ws 2/(C_b C_w) above",
            "dome: C_a(x, y) = C_a(x, 0) (1 − y/r)",
            "R = (b²/4 + h²)/(2 h), sin α = x/R",
        ),
        assumptions=(
            "The roof is a circular arc, so the slopes follow from rise and span.",
            "In the unbalanced case C_w is 1.0, as the table of the code sets it.",
        ),
        limitations=(
            "Curved roofs steeper than 10° at the peak follow the rules of gable roofs instead: mechanical/L-5207.",
            "Arch roofs also need the partial loading: the full uniform load on any part and half of it on the rest.",
            LOW_NOTE,
            PLACE_NOTE,
        ),
        sources=(
            nbc("4.1.6.2, 4.1.6.3, 4.1.6.10, Table 4.1.6.10", "Load cases of arch roofs, curved roofs and domes."),
        ),
        related=("mechanical/L-5207", "mechanical/L-5211", "mechanical/L-5009"),
        formula=_formula,
    )
)
