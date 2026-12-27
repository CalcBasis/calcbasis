"""mechanical/N-8413 — least spacing between rows of collectors."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-8413"


def _formula(v, ctx):
    tilt = math.radians(v["tilt"])
    length = v["collector_length"]
    height = v["height"] if v["height"] is not None else length * math.sin(tilt)
    base = length * math.cos(tilt)
    shadow = height * math.cos(math.radians(v["azimuth_difference"])) / math.tan(math.radians(v["solar_altitude"]))
    spacing = base + shadow
    if v["solar_altitude"] < 10.0:
        ctx.warn(
            "low_sun",
            "At a solar altitude below 10° the spacing grows very large. Check that this moment really has to stay clear.",
        )
    return {
        "spacing": spacing,
        "shadow": shadow,
        "clear_gap": shadow,
        "collector_height": height,
        "base_depth": base,
        "ground_ratio": length / spacing,
        "field_depth": (v["rows"] - 1.0) * spacing + base,
        "area_per_ground": length / spacing,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Least spacing between rows of solar collectors so that they do not shade each other",
        version="1.0.1",
        summary=(
            "Least distance between the rows of a field of tilted solar collectors so that the row in front does "
            "not shade the one behind at a given solar altitude, with the shadow it casts, the clear gap and the "
            "share of the ground the collectors cover."
        ),
        keywords=(
            "collector row spacing",
            "shading between rows",
            "solar altitude shadow",
            "ground cover ratio",
            "tilted collector field",
            "集热器间距",
            "前后排遮挡",
            "太阳高度角",
            "阴影长度",
            "布置间距",
        ),
        inputs=(
            Param(
                "collector_length",
                "Length of the collector along its slope.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "tilt",
                "Angle of the collectors to the horizontal.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "solar_altitude",
                "Solar altitude at the moment that has to stay clear, usually noon of the shortest day.",
                unit="deg",
                symbol="α",
                hard_min=1.0,
                hard_max=89.0,
            ),
            Param(
                "azimuth_difference",
                "Angle between the direction the sun comes from and the direction the collectors face. Zero when the sun is straight in front of them.",
                unit="deg",
                symbol="Δγ",
                hard_min=0.0,
                hard_max=85.0,
                default=0.0,
                default_reason="the sun straight in front of the collectors",
            ),
            Param(
                "height",
                "Height of the top of the collector over its foot, when it is known instead of the length along the slope. If both are given, this one is used.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "rows",
                "Number of rows in the field, to report the depth it takes.",
                unit="1",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
                default=2.0,
                default_reason="two rows",
            ),
        ),
        outputs=(
            Output("spacing", "Least distance from the foot of one row to the foot of the next.", "m", "D"),
            Output("shadow", "Length of the shadow on the ground behind the row.", "m", "S"),
            Output("clear_gap", "Clear ground between the back of one row and the foot of the next.", "m", "d"),
            Output("collector_height", "Height of the top of the collector over its foot.", "m", "h"),
            Output("base_depth", "Depth the collector itself takes on the ground.", "m", "b"),
            Output("ground_ratio", "Collector area over the ground the field takes.", "1", "GCR"),
            Output("field_depth", "Depth the whole field takes.", "m", "W_f"),
            Output("area_per_ground", "Collector area for each m² of ground.", "1", "r_A"),
        ),
        formulas=(
            "h = L·sin β, b = L·cos β",
            "S = h·cos(Δγ)/tan α",
            "D = b + S, d = S",
            "GCR = L/D",
            "W_f = (N − 1)·D + b",
        ),
        assumptions=(
            "The ground is level and every row is alike and parallel to the next.",
            "The rows are long enough that the shadow of their ends does not matter.",
            "Only the beam of the sun is meant: diffuse light reaches a shaded collector all the same.",
        ),
        limitations=(
            (
                "The spacing holds for the one moment that is given. Earlier and later in the day the sun is lower "
                "and the rows do shade each other; the usual rule is to keep the hours around noon clear on the "
                "shortest day."
            ),
            (
                "The solar altitude and the azimuth of the sun are inputs here. Work them out for the site and the "
                "day with the solar position calculation mechanical/H-4301."
            ),
            (
                "A larger spacing wastes roof or ground; a smaller one loses some yield in the winter. Which is "
                "better is an economic question, not a geometric one."
            ),
            (
                "Nothing but the row in front is in the way here: a parapet, a plant room or a tree needs its own "
                "shadow."
            ),
        ),
        sources=(
            own(
                "Least spacing between rows of tilted collectors",
                "Geometry of the shadow of a tilted row on level ground at a given solar altitude, with the azimuth of the sun across the row.",
            ),
        ),
        related=(
            "mechanical/N-8408",
            "mechanical/N-8409",
            "mechanical/H-4301",
            "mechanical/H-4302",
        ),
        formula=_formula,
    )
)
