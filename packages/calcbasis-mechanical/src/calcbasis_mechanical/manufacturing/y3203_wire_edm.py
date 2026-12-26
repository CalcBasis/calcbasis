"""mechanical/Y-3203 — wire EDM: feed, time, offset and wire."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, need

CALC_ID = "mechanical/Y-3203"


def _formula(v, ctx):
    area = v["height"] * v["contour_length"]
    cutting = area / v["area_rate"]
    if v["trim_cuts"] > 0:
        need(CALC_ID, v, ("trim_rate",), "with trim cuts")
        cutting += v["trim_cuts"] * area / v["trim_rate"]
    half = v["wire_diameter"] / 2.0
    out = {
        "feed_rate": v["area_rate"] / v["height"],
        "time": cutting + v["starts"] * v["threading_time"],
        "cut_area": area / 100.0,
        "offset": half + v["spark_gap"] + v["trim_stock"],
        "kerf": 2.0 * (half + v["spark_gap"]),
        "inside_radius": half + v["spark_gap"],
    }
    if v["wire_speed"] is not None:
        out["wire_length"] = v["wire_speed"] * cutting
        if v["wire_density"] is not None:
            section = math.pi * half**2
            out["wire_mass"] = v["wire_density"] * section * out["wire_length"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wire EDM: feed, time, offset and wire",
        version="1.0.0",
        summary="Feed rate and time of wire cutting from the area cut per minute, with trim cuts, threading, the wire offset from wire diameter and spark gap, and the length and mass of wire used.",
        keywords=(
            "wire EDM",
            "wire cutting",
            "area rate",
            "wire offset",
            "trim cuts",
            "wire consumption",
            "线切割",
            "慢走丝",
            "切割效率",
            "补偿量",
            "丝耗",
        ),
        inputs=(
            Param("height", "Height of the part.", unit="mm", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "contour_length", "Length of the contour.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "area_rate",
                "Area cut per minute in the main cut.",
                unit="mm**2/min",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trim_cuts",
                "Number of trim cuts.",
                symbol="i",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "trim_rate",
                "Mean area per minute of the trim cuts.",
                unit="mm**2/min",
                symbol="S_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "starts",
                "Threadings of the wire.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one contour",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "threading_time",
                "Time per threading.",
                unit="min",
                symbol="t_e",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "wire_diameter", "Diameter of the wire.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("spark_gap", "Spark gap on one side in the main cut.", unit="mm", symbol="g", hard_min=0.0),
            Param(
                "trim_stock",
                "Stock left per side for the trim cuts.",
                unit="mm",
                symbol="z",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "wire_speed",
                "Speed of a wire that is used once.",
                unit="m/min",
                symbol="v_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wire_density",
                "Density of the wire.",
                unit="g/cm**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("feed_rate", "Feed rate of the main cut.", "mm/min", "v_f"),
            Output("time", "Time.", "min", "t"),
            Output("cut_area", "Area of the contour.", "cm**2", "A"),
            Output("offset", "Offset of the wire centre in the main cut.", "mm", "l_o"),
            Output("kerf", "Width of the kerf.", "mm", "b"),
            Output("inside_radius", "Smallest inside corner radius of the main cut.", "mm", "r_i"),
            Output("wire_length", "Length of wire used.", "m", "L_w"),
            Output("wire_mass", "Mass of wire used.", "kg", "m_w"),
        ),
        formulas=(
            "v_f = S/H",
            "t = L·H·(1/S + i/S_t) + N·t_e",
            "l_o = d/2 + g + z, b = d + 2·g, r_i = d/2 + g",
            "L_w = v_w·L·H·(1/S + i/S_t)",
        ),
        assumptions=("The area rate is a mean over the contour with its corners.",),
        limitations=(
            "The area rate depends on material, height, wire and flushing; take it from the machine tables or a trial.",
            "A wire that runs back and forth is used many times; its wear is not covered.",
        ),
        sources=(MOTION,),
        related=(
            "mechanical/Y-3201",
            "mechanical/Y-3204",
            "mechanical/Y-3407",
        ),
        formula=_formula,
    )
)
