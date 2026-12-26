"""mechanical/Z-6401 — capacity, width and lump size of an apron conveyor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import APRON_CODE, FLOW, one_of, scope_error

CALC_ID = "mechanical/Z-6401"


# largest lump by width between the skirts, both in mm
LUMPS = (
    (450, 150),
    (600, 200),
    (750, 300),
    (900, 400),
    (1000, 500),
    (1200, 600),
    (1400, 700),
    (1600, 800),
    (1800, 900),
)


def _formula(v, ctx):
    one_of(CALC_ID, v, ("speed", "flow"))
    one_of(CALC_ID, v, ("skirt_height", "layer_depth"))
    depth = v["layer_depth"] if v["skirt_height"] is None else v["skirt_height"] * 2.0 / 3.0
    if v["skirt_height"] is not None and not 300.0 <= v["skirt_height"] <= 1200.0:
        ctx.warn("skirt_height", "The code names skirts of 300 to 1200 mm.")
    load = v["filling"] * v["bulk_density"] * v["width"] * depth / 1e6
    speed = v["speed"] if v["flow"] is None else v["flow"] / (0.06 * load)
    if speed > 30.0:
        ctx.warn(
            "fast_apron", "The code names speeds up to about 30 m/min, and below 10 m/min for feeders under a bin."
        )
    out = {
        "capacity": 0.06 * load * speed,
        "volume_flow": 60.0 * load / v["bulk_density"] * speed,
        "apron_speed": speed,
        "line_load": load,
        "depth": depth,
    }
    if v["width"] >= LUMPS[0][0]:
        out["largest_lump"] = max(lump for width, lump in LUMPS if width <= v["width"])
    if v["lump_size"] is not None:
        if v["lump_size"] > LUMPS[-1][1]:
            raise scope_error(CALC_ID, "the table of the code ends at lumps of 900 mm.", "Ask the maker.")
        out["least_width"] = next(width for width, lump in LUMPS if lump >= v["lump_size"])
        if v["width"] < out["least_width"]:
            ctx.warn("too_narrow", "The conveyor is too narrow for these lumps.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capacity, width and lump size of an apron conveyor",
        version="1.0.0",
        summary="Flow of an apron conveyor or feeder from the width between the skirts, the skirt height and the speed, the speed for a given flow, and the least width for a lump size.",
        keywords=(
            "apron conveyor capacity",
            "apron feeder",
            "pan conveyor",
            "skirt height",
            "lump size",
            "板式输送机输送量",
            "板式给料机",
            "裙板高度",
            "链板输送机",
            "板宽",
        ),
        inputs=(
            Param(
                "width", "Width between the skirt boards.", unit="mm", symbol="B", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "skirt_height",
                "Height of the skirt boards; the material is two thirds as deep. Give this or the depth.",
                unit="mm",
                symbol="h_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "layer_depth",
                "Depth of the material.",
                unit="mm",
                symbol="h_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "filling",
                "Share of this section that is filled.",
                symbol="φ",
                required=False,
                default=1.0,
                default_reason="full section",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "speed",
                "Speed of the apron. Give the speed or the flow.",
                unit="m/min",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Flow wanted, for the speed.",
                unit="t/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lump_size",
                "Largest lump, for the least width.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("capacity", "Mass flow.", "t/h", "Q_m"),
            Output("volume_flow", "Volume flow.", "m**3/h", "Q_V"),
            Output("apron_speed", "Speed of the apron.", "m/min", "v_a"),
            Output("line_load", "Material per metre.", "kg/m", "m_G"),
            Output("depth", "Depth of the material.", "mm", "h"),
            Output("largest_lump", "Largest lump for this width.", "mm", "a_max"),
            Output("least_width", "Least width of the table for the largest lump.", "mm", "B_min"),
        ),
        formulas=(
            "h = 2/3·h_s, m_G = φ·ρ·B·h",
            "Q_m = 60·m_G·v_a, Q_V = Q_m/ρ",
        ),
        assumptions=(
            "The load fills a rectangle between the skirts.",
            "Between two widths of the table the lump size of the smaller one holds.",
        ),
        limitations=(
            "The code covers ore up to 250 t/h; the relations themselves have no such limit.",
            "On a slope the load gets shallower: put this into the filling.",
        ),
        sources=(
            APRON_CODE,
            FLOW,
        ),
        related=(
            "mechanical/Z-6404",
            "mechanical/Z-6301",
            "mechanical/Z-1101",
        ),
        formula=_formula,
    )
)
