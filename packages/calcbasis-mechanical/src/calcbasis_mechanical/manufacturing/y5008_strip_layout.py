"""mechanical/Y-5008 — strip layout: bridge, pitch, width and use of material."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NESTING, SATHYABAMA, scope_error

CALC_ID = "mechanical/Y-5008"


def _formula(v, ctx):
    feed, thick, bridge = v["feed_size"], v["thickness"], v["bridge"]
    if v["part_area"] > feed * v["cross_size"] * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the part has more area than the rectangle around it.", "Check its sizes.")
    if bridge is None:
        if thick <= 0.8:
            raise scope_error(CALC_ID, "the rule for the bridge holds above 0.8 mm.", "Give the bridge yourself.")
        bridge = 1.25 * thick if feed + 1.25 * thick < 64.0 else 1.5 * thick
    edge = bridge if v["edge_bridge"] is None else v["edge_bridge"]
    pitch, width = feed + bridge, v["cross_size"] + 2.0 * edge
    out = {
        "used_bridge": bridge,
        "pitch": pitch,
        "strip_width": width,
        "pitch_use": v["part_area"] / (pitch * width),
    }
    if v["strip_length"] is not None:
        length = v["strip_length"]
        parts = math.floor((length - 2.0 * edge + bridge) / pitch * (1.0 + 1e-12))
        if parts < 1:
            raise scope_error(CALC_ID, "the strip is too short for one part.", "Give a longer strip.")
        out |= {
            "parts": parts,
            "strip_use": parts * v["part_area"] / (length * width),
            "end_scrap": max(length - 2.0 * edge + bridge - parts * pitch, 0.0),
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strip layout: bridge, pitch, width and use of material",
        version="1.0.0",
        summary="Bridge between blanks, feed pitch and width of the strip for a single row of parts, the number of parts from a strip and the use of the material.",
        keywords=(
            "strip layout",
            "bridge",
            "scrap",
            "material utilization",
            "搭边",
            "步距",
            "条料宽度",
            "材料利用率",
        ),
        inputs=(
            Param(
                "feed_size",
                "Size of the part along the strip.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cross_size",
                "Size of the part across the strip.",
                unit="mm",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "part_area",
                "Area of the part, less its holes if they count as scrap.",
                unit="mm**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bridge",
                "Bridge between two parts; leave out for the rule by thickness.",
                unit="mm",
                symbol="B",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "edge_bridge",
                "Bridge to the edges; leave out for the same as between the parts.",
                unit="mm",
                symbol="B_e",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "strip_length",
                "Length of a strip.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("used_bridge", "Bridge between two parts.", "mm", "B"),
            Output("pitch", "Feed for each stroke.", "mm", "C"),
            Output("strip_width", "Width of the strip.", "mm", "W"),
            Output("pitch_use", "Area of the part over the area of strip that one stroke uses.", "1", "η"),
            Output("parts", "Parts from one strip.", "1", "N"),
            Output("strip_use", "Area of all parts over the area of the strip.", "1", "η_L"),
            Output("end_scrap", "Strip left after the last part.", "mm", "e"),
        ),
        formulas=(
            "B = 1.25·t (C < 64 mm), B = 1.5·t (C ≥ 64 mm)",
            "C = l + B, W = w + 2·B_e",
            "η = A/(C·W)",
            "N = floor((L − B_e·2 + B)/C), η_L = N·A/(L·W)",
        ),
        assumptions=(
            "The parts lie in one row, all in the same position.",
            "The edge bridge is kept at both sides and at both ends of the strip.",
        ),
        limitations=(
            "Turning every second part or tilting it can save material; see mechanical/Y-5009 for round blanks.",
            "Notches or side cutters of a progressive die need more width.",
            "The bridge rule comes from one set of lecture notes; shops with thin or hard sheet use more.",
        ),
        sources=(
            SATHYABAMA,
            NESTING,
        ),
        related=(
            "mechanical/Y-5009",
            "mechanical/Y-5001",
            "mechanical/Y-5007",
        ),
        formula=_formula,
    )
)
