"""mechanical/L-5216 — snow on roofs with solar panels, National Building Code of Canada 2025, 4.1.6.16."""

from __future__ import annotations

from math import cos, radians, sin

from calcbasis import CalcError, Calculation, Output, Param, register

from ._nbc_canada import nbc, warn_edition
from ._nbc_snow import GENERAL, GROUND, LOAD_FORMULA, LOW_NOTE, PLACE_NOTE, PLAN, RoofSnow, length
from .l5207_nbc_snow_load import slope_factor

CALC_ID = "mechanical/L-5216"


def _flush(roof, wp, wg):
    out = {"peak_factor": 2.0, "peak_load": roof.load(2.0, roof.exposure)}
    if wg is None or wg >= wp:
        return out | {"panel_load": 0.0, "peak_width": wp}
    return out | {
        "panel_load": roof.load(1.0, roof.exposure),
        "loaded_panel_width": wp - wg,
        "peak_width": wg,
    }


def _raised(roof, wp, wg, hg, sloped):
    one = roof.load(1.0, roof.exposure)
    band = 2.0 * hg if wg is None else min(2.0 * hg, 2.0 * wg)
    out = {"under_panel_width": min(band, wp)}
    if not sloped:
        return out | {"panel_load": one, "loaded_panel_width": wp, "peak_load": one, "peak_factor": 1.0}
    if wg is None or 2.0 * band >= wp:
        double = wp
    else:  # snow of the panel lands on the gap and on the next panel's loaded edge bands
        double = min(wp, wg + band + max(band - wg, 0.0))
    return out | {"panel_load": 0.0, "peak_load": 2.0 * one, "peak_factor": 2.0, "peak_width": double}


def _tilted(roof, wp, angle, hg, high, depth):
    clear = hg - depth
    near = 1.25 if clear <= 0.3 else 1.294 - 0.1471 * clear if clear <= 2.0 else 1.0
    return {
        "panel_load": 0.0,
        "peak_factor": 2.0,
        "peak_load": roof.load(2.0, roof.exposure),
        "peak_width": wp * cos(angle),
        "near_factor": near,
        "near_load": roof.load(near, roof.exposure),
        "near_distance": 5.0 * (high - depth),
    }


def _formula(v, ctx):
    roof = RoofSnow(v)
    wp, wg, hg = v["panel_width"], v["gap_width"], v["gap_height"]
    tilt, slope = v["panel_angle"], v["roof_angle"]
    if tilt > 0.0 and slope > 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the code gives tilted panels on flat roofs only.",
            hint="Give roof_angle 0 for a flat roof, or panel_angle 0 for panels parallel to a sloped roof.",
        )
    angle = radians(tilt)
    high = hg + wp * sin(angle) + v["panel_thickness"] * cos(angle)
    depth = roof.basic * roof.exposure * roof.ground / roof.density
    cs = slope_factor(slope, v["surface"] == "slippery")
    out = {
        "snow_load": roof.load(1.0, roof.exposure, cs),
        "obstructed_load": roof.load(1.0, roof.exposure),
        "slope_factor": cs,
        "basic_factor": roof.basic,
        "exposure_factor": roof.exposure,
        "snow_density": roof.density,
        "snow_depth": depth,
        "panel_top": high,
    }
    warn_edition(ctx)
    if tilt > 0.0:
        if high <= depth:
            ctx.warn("panels_in_snow", "The panels do not reach above the uniform snow: the roof load applies.")
            return out | {"panel_class": 0}
        ctx.warn(
            "check_sliding_gap",
            "Where panels, supports or back plates keep snow from sliding under the panels, the code asks for the "
            "larger volume of snow in the gaps as a uniform load. That is not calculated.",
        )
        return out | {"panel_class": 3} | _tilted(roof, wp, angle, hg, high, depth)
    if high > depth:
        return out | {"panel_class": 2} | _raised(roof, wp, wg, hg, slope > 0.0)
    if slope == 0.0:
        ctx.warn("panels_in_snow", "Flush panels on a flat roof do not change the snow load.")
        return out | {"panel_class": 1}
    return out | {"panel_class": 1} | _flush(roof, wp, wg)


register(
    Calculation(
        id=CALC_ID,
        name="Snow on roofs with solar panels (NBC Canada 2025)",
        version="1.0.0",
        summary="Snow load on solar panels and on the roof between and below them in Canada, for flush, raised and tilted panels, to the National Building Code 2025.",
        keywords=(
            "NBCC 2025 solar panels snow",
            "photovoltaic roof snow load Canada",
            "tilted solar panels snow drift",
            "parallel raised panels",
            "加拿大光伏屋面雪荷载",
            "太阳能板积雪 加拿大",
        ),
        inputs=(
            *GROUND,
            *PLAN,
            Param(
                "roof_angle",
                "Slope of the roof; 0 for a flat roof.",
                unit="deg",
                symbol="α",
                default=0.0,
                default_reason="Flat roof.",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "surface",
                "Surface of the roof: slippery only where snow can slide completely off it.",
                kind="choice",
                choices=("normal", "slippery"),
                default="normal",
                default_reason="Safe side.",
            ),
            length("panel_width", "Width of a panel, or of a closed row, along its slope.", "w_p"),
            Param(
                "panel_angle",
                "Angle between panel and roof; 0 for panels parallel to the roof.",
                unit="deg",
                symbol="θ",
                default=0.0,
                default_reason="Parallel panels.",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "gap_height",
                "Height of the lower side of the panel above the roof, at its lowest edge.",
                unit="m",
                symbol="h_g",
                hard_min=0.0,
            ),
            length(
                "gap_width",
                "Gap between the rows along the roof slope. Left out for a single row.",
                "w_g",
                required=False,
            ),
            Param(
                "panel_thickness",
                "Thickness of the panel.",
                unit="m",
                symbol="t",
                default=0.0,
                default_reason="Thin against the snow depth.",
                hard_min=0.0,
            ),
            *GENERAL,
        ),
        outputs=(
            Output("panel_class", "1 parallel flush, 2 parallel raised, 3 tilted, 0 tilted below the snow.", "1", "N"),
            Output("panel_load", "Load on the panels.", "kPa", "S_p"),
            Output("peak_load", "Largest load on the roof beside the panels.", "kPa", "S_max"),
            Output("peak_width", "Width of that load along the slope, per row.", "m", "x_2"),
            Output("near_load", "Tilted: load on the other roof areas near the panels.", "kPa", "S_n"),
            Output("near_distance", "Tilted: distance from the lowest edge to which it reaches.", "m", "x_n"),
            Output("obstructed_load", "Uniform load of a roof area upslope of panels, C_s = 1.", "kPa", "S_1"),
            Output("snow_load", "Uniform load of the roof without panels.", "kPa", "S"),
            Output("under_panel_width", "Raised: loaded edge strip of the roof below a panel.", "m", "x_u"),
            Output("loaded_panel_width", "Loaded width of a panel, measured from its lower edge.", "m", "x_p"),
            Output("peak_factor", "Accumulation factor of the largest load, or number of uniform loads.", "1", "C_2"),
            Output("near_factor", "Tilted: accumulation factor near the panels.", "1", "C_n"),
            Output("panel_top", "Height of the highest edge above the roof.", "m", "h_e"),
            Output("snow_depth", "Depth of the uniform snow, C_b C_w S_s/γ.", "m", "d_s"),
            Output("slope_factor", "Slope factor of the roof without panels.", "1", "C_s"),
            Output("basic_factor", "Basic roof snow load factor.", "1", "C_b"),
            Output("exposure_factor", "Wind exposure factor.", "1", "C_w"),
            Output("snow_density", "Specific weight of the snow.", "kN/m^3", "γ", True),
        ),
        formulas=(
            LOAD_FORMULA,
            "d_s = C_b C_w S_s/γ, h_e = h_g + w_p sin θ + t cos θ; flush for h_e ≤ d_s, raised or tilted above",
            "flush, w_g ≥ w_p: panels C_a = 0, C_a = 2 over w_p below each panel",
            "flush, w_g < w_p: C_a = 0 on the upper w_g of each panel, 1 on the rest, 2 in the gaps",
            "raised, flat roof: C_a = 1 on panels and open roof, and below the panels within min(2 h_g, 2 w_g) of an edge",
            "raised, sloped roof: the panel load moves down by w_p and adds to the roof load",
            "tilted: C_a = 2 over w_p cos θ in front of the lowest edge",
            "tilted, within 5 (h_e − d_s): C_a = 1.25 for h_g − d_s ≤ 0.3 m, 1.294 − 0.1471 (h_g − d_s) up to 2.0 m, 1.0 above",
        ),
        assumptions=(
            "C_s = 1.0 in the loads beside and on the panels, because panels keep the snow from sliding.",
            "The roof load without panels (snow_load, and its drifts) must be checked too; the worse one governs.",
        ),
        limitations=(
            "The area with C_s = 1.0 widens upslope at 45° from each side edge of the panels; its plan is not returned.",
            "On a raised array the gap at the outer edges is open: the loaded strip there is 2 h_g.",
            LOW_NOTE,
            PLACE_NOTE,
        ),
        sources=(nbc("4.1.6.2, 4.1.6.16, Note A-4.1.6.16", "Snow loads of roofs with solar panels."),),
        related=("mechanical/L-5207", "mechanical/L-5212", "mechanical/L-5211"),
        formula=_formula,
    )
)
