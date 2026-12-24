"""mechanical/C-9508 — Pour in layers: time until the next layer (GB 50496)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50496, geometry, not_negative, positive

CALC_ID = "mechanical/C-9508"
SCOPE = "Follows GB 50496-2018 for the layers. The times are our own derivation from the volumes."


def _formula(v, ctx):
    length, width, height = v["length"], v["width"], v["height"]
    layer, output = v["layer_thickness"] / 1000.0, v["output"]
    if layer > height * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a layer is thicker than the slab.",
            hint="layer_thickness is in mm and height in m.",
        )
    allowed = v["setting_time"] - v["age_at_placing"]
    if allowed <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the concrete sets before it is placed.",
            hint="setting_time counts from mixing, like age_at_placing.",
        )
    volume = length * width * height
    if v["method"] == "full_layers":
        area, count = length * width, math.ceil(height / layer - 1e-9)
    else:
        run = height * v["front_slope"]
        front = math.hypot(height, run)
        if run > length * (1.0 + 1e-9):
            front *= length / run
            ctx.warn("short_block", "The slope is longer than the block. Full layers fit better.")
        area = front * width
        count = math.ceil(volume / (area * layer) - 1e-9)
    interval = area * layer / output
    result = {
        "interval": interval,
        "allowed_interval": allowed,
        "utilization": 100.0 * interval / allowed,
        "needed_output": area * layer / allowed,
        "layer_area": area,
        "layer_volume": area * layer,
        "layer_count": float(count),
        "pour_time": volume / output,
        "volume": volume,
        "largest_area": output * allowed / layer,
    }
    if interval > allowed * (1.0 + 1e-9):
        ctx.warn(
            "cold_joint",
            f"The next layer comes after {interval:.3g} h, but the concrete sets after {allowed:.3g} h. Treat the surface as a construction joint, or raise the output.",
        )
    if not 300.0 * (1.0 - 1e-9) <= v["layer_thickness"] <= 500.0 * (1.0 + 1e-9):
        ctx.warn("layer_thickness", "The standard recommends layers of 300 to 500 mm.")
    if v["vibrator_length"] is not None and v["layer_thickness"] > 1.25 * v["vibrator_length"] * (1.0 + 1e-9):
        ctx.warn(
            "vibrator_too_short",
            "A layer should not be thicker than 1.25 times the working length of the vibrator (commentary of 5.4.1).",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pour in layers: time until the next layer (GB 50496)",
        version="1.0.0",
        summary="Time between two layers of a large pour against the setting time of the concrete, the output that is needed, and the number of layers, for full layers and for a sloped front, to GB 50496-2018, 5.4.1.",
        keywords=(
            "mass concrete",
            "pour",
            "layer",
            "cold joint",
            "initial setting time",
            "pump output",
            "concreting time",
            "sloped layer",
            "大体积混凝土",
            "分层浇筑",
            "初凝时间",
            "冷缝",
            "斜面分层",
            "浇筑强度",
            "施工缝",
            "GB 50496",
        ),
        inputs=(
            Param(
                "method",
                "full_layers: each layer covers the whole area. sloped: the concrete runs down a slope and the front moves along the length.",
                kind="choice",
                choices=("full_layers", "sloped"),
            ),
            positive("length", "Length of the pour.", "m", "L"),
            positive("width", "Width of the pour.", "m", "B"),
            positive("height", "Thickness of the slab.", "m", "H"),
            positive(
                "layer_thickness",
                "Thickness of a layer. For the sloped method at right angles to the slope.",
                "mm",
                "t",
            ),
            positive(
                "output", "Concrete that arrives per hour from all pumps, stops included (C-9507).", "m**3/h", "Q"
            ),
            positive(
                "setting_time",
                "Initial setting time of the concrete from a test at the temperature of the site, from mixing.",
                "h",
                "t_s",
            ),
            not_negative("age_at_placing", "Age of the concrete when it is placed: transport and waiting.", "h", "t_0"),
            positive(
                "front_slope",
                "Length of the slope for a height of 1, for the sloped method.",
                "1",
                "m_f",
                default=6.0,
                default_reason="pumped concrete runs far; measure it on site",
            ),
            positive("vibrator_length", "Working length of the vibrator.", "mm", "l_v", False),
        ),
        outputs=(
            Output("utilization", "Interval over the allowed time.", "percent", "η"),
            Output("interval", "Time until the next layer covers a layer.", "h", "t_i"),
            Output("allowed_interval", "Time left until the concrete sets.", "h", "t_a"),
            Output("needed_output", "Output that keeps the interval.", "m**3/h", "Q_n"),
            Output("layer_area", "Area of one layer.", "m**2", "A_l"),
            Output("largest_area", "Largest area of a layer for this output.", "m**2", "A_max"),
            Output("layer_volume", "Volume of one layer.", "m**3", "V_l"),
            Output("layer_count", "Number of layers.", "1", "n"),
            Output("pour_time", "Time for the whole pour.", "h", "T"),
            Output("volume", "Volume of the pour.", "m**3", "V"),
        ),
        formulas=(
            "A_l = L·B, n = H/t, full layers",
            "A_l = B·H·√(1 + m_f²), n = V/(A_l·t), sloped",
            "t_i = A_l·t/Q, t_a = t_s − t_0",
            "η = t_i/t_a, Q_n = A_l·t/t_a",
            "A_max = Q·t_a/t",
            "V = L·B·H, T = V/Q",
        ),
        assumptions=(
            "The concrete arrives evenly.",
            "Each layer starts where the one below it started, so every spot waits the same time.",
            "In the sloped method the full slope is the largest layer. It holds between the start and the end of the pour.",
        ),
        limitations=(
            SCOPE,
            "The setting time changes with the weather and the admixture. Test it.",
            "Compaction and finishing need workers and vibrators for the whole front.",
            "The heat in the concrete needs its own checks (C-9501 to C-9504).",
        ),
        sources=(
            gb50496("5.4.1", "Thickness of layers and time between them."),
            geometry,
        ),
        related=(
            "mechanical/C-9507",
            "mechanical/C-9509",
            "mechanical/C-9501",
        ),
        formula=_formula,
    )
)
