"""mechanical/L-5215 — snow sliding onto a lower roof, National Building Code of Canada 2025, 4.1.6.11."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._nbc_canada import nbc, warn_edition
from ._nbc_snow import GENERAL, GROUND, LOAD_FORMULA, LOW_NOTE, PLACE_NOTE, RoofSnow, length
from .l5207_nbc_snow_load import slope_factor

CALC_ID = "mechanical/L-5215"


def _formula(v, ctx):
    roof = RoofSnow(v)
    angle, slippery = v["upper_angle"], v["upper_surface"] == "slippery"
    warn_edition(ctx)
    cs = slope_factor(v["lower_angle"], v["lower_surface"] == "slippery")
    upper = roof.load(1.0, roof.exposure, cs)
    out = {
        "upper_roof_load": upper,
        "slope_factor": cs,
        "basic_factor": roof.basic,
        "exposure_factor": roof.exposure,
    }
    reason = None
    if v["snow_guard"] == "yes":
        reason = "A parapet or another effective means keeps the snow on the upper roof."
    elif angle == 0.0:
        reason = "The upper roof does not slope towards the lower one."
    elif not slippery and angle < 20.0:
        reason = "The upper roof is not slippery and flatter than 20°."
    if reason:
        ctx.warn("no_sliding", reason + " No sliding snow has to be added.")
        weight = 0.0
    else:
        weight = 0.5 * upper * v["upper_slope_length"]
    peak = 2.0 * weight / v["drift_length"]
    out |= {"sliding_weight": weight, "sliding_peak_load": peak}
    if v["drift_peak_load"] is not None:
        out["total_peak_load"] = v["drift_peak_load"] + peak
    x = v["distance"]
    if x is not None:
        out["sliding_load_at_distance"] = peak * max(1.0 - x / v["drift_length"], 0.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Snow sliding onto a lower roof (NBC Canada 2025)",
        version="1.0.0",
        summary="Extra load on a lower roof from snow that slides off a sloped upper roof in Canada, as a triangle over the length of the drift, to the National Building Code 2025.",
        keywords=(
            "NBCC 2025 sliding snow",
            "snow sliding onto lower roof Canada",
            "sliding snow surcharge",
            "加拿大屋面滑雪荷载",
            "高屋面滑落积雪 加拿大",
        ),
        inputs=(
            *GROUND,
            *(
                length(name, text, symbol)
                for name, text, symbol in (
                    ("roof_width", "One plan dimension of the upper roof, for its basic factor.", "w"),
                    ("roof_length", "The other plan dimension of the upper roof.", "l"),
                )
            ),
            length(
                "upper_slope_length",
                "Horizontal length of the upper roof that slopes towards the lower one, from ridge to eave.",
                "l_u",
            ),
            Param(
                "upper_angle",
                "Slope of the upper roof.",
                unit="deg",
                symbol="α_u",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "upper_surface",
                "Surface of the upper roof, such as metal or membrane (slippery) or shingles (normal).",
                kind="choice",
                choices=("normal", "slippery"),
                default="slippery",
                default_reason="Safe side.",
            ),
            Param(
                "snow_guard",
                "A parapet or another effective means that holds the snow on the upper roof.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Safe side.",
            ),
            Param(
                "lower_angle",
                "Slope of the lower roof; the code takes C_s from it.",
                unit="deg",
                symbol="α_l",
                default=0.0,
                default_reason="Flat lower roof.",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "lower_surface",
                "Surface of the lower roof: slippery only where snow can slide completely off it.",
                kind="choice",
                choices=("normal", "slippery"),
                default="normal",
                default_reason="Safe side.",
            ),
            length("drift_length", "Length of the drift on the lower roof (drift_length of mechanical/L-5207).", "x_d"),
            Param(
                "drift_peak_load",
                "Peak load of the drift on the lower roof (drift_peak_load of mechanical/L-5207), to add both.",
                unit="kPa",
                symbol="S_0",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "distance",
                "Distance from the step of a point where the sliding load is wanted.",
                unit="m",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
            *GENERAL,
        ),
        outputs=(
            Output("sliding_peak_load", "Sliding load at the step.", "kPa", "p_0"),
            Output("total_peak_load", "Drift and sliding load together at the step.", "kPa", "S_tot"),
            Output("sliding_weight", "Weight of the sliding snow per metre of eave.", "kN/m", "Q_s"),
            Output("sliding_load_at_distance", "Sliding load at the given distance.", "kPa", "p_x"),
            Output("upper_roof_load", "Uniform load of the upper roof used for the weight.", "kPa", "S"),
            Output("slope_factor", "Slope factor, from the lower roof.", "1", "C_s"),
            Output("basic_factor", "Basic roof snow load factor of the upper roof.", "1", "C_b"),
            Output("exposure_factor", "Wind exposure factor of the upper roof.", "1", "C_w"),
        ),
        formulas=(
            LOAD_FORMULA,
            "Q_s = 0.5 S l_u, with C_a = 1.0 and C_s of the lower roof",
            "p_0 = 2 Q_s/x_d, p_x = p_0 (1 − x/x_d)",
        ),
        assumptions=(
            "The weight of the snow is the whole specified load of the upper roof, with the rain in it and the importance factor.",
            "The sliding snow falls to zero at the end of the drift, as drawn in the code.",
        ),
        limitations=(
            "The impact of falling snow and snow that slides over the lower roof are not included.",
            LOW_NOTE,
            PLACE_NOTE,
        ),
        sources=(nbc("4.1.6.2, 4.1.6.11, Figure 4.1.6.11", "Snow loads due to sliding."),),
        related=("mechanical/L-5207", "mechanical/L-5211", "mechanical/L-5013"),
        formula=_formula,
    )
)
