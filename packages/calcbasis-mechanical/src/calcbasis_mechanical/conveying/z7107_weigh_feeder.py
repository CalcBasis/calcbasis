"""mechanical/Z-7107 — weigh feeder: belt load, belt speed and range."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import WEIGH_FEEDER

CALC_ID = "mechanical/Z-7107"


def _formula(v, ctx):
    low, high = v["least_speed"], v["greatest_speed"]
    if low >= high:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: least_speed is not below greatest_speed.", hint="Check both speeds."
        )
    line = v["shape_factor"] * v["bulk_density"] * v["skirt_width"] * v["layer_height"] / 1e6
    speed = v["mass_flow"] / 3.6 / line
    out = {
        "line_load": line,
        "belt_speed": speed,
        "least_flow": 3.6 * line * low,
        "greatest_flow": 3.6 * line * high,
        "speed_share": speed / high,
    }
    if speed > high * (1.0 + 1e-9):
        ctx.warn("too_fast", "The flow needs a higher belt speed than the drive has: raise the gate.")
    elif speed < low * (1.0 - 1e-9):
        ctx.warn("too_slow", "The flow needs a lower belt speed than the drive has: lower the gate.")
    if v["weigh_length"] is not None:
        out["scale_load"] = line * v["weigh_length"] / 1000.0
        out["scale_time"] = v["weigh_length"] / 1000.0 / speed
        if v["zero_shift"] is not None:
            out["zero_error"] = 100.0 * v["zero_shift"] / out["scale_load"]
    if v["drum_diameter"] is not None:
        out["drum_speed"] = 60000.0 * speed / (math.pi * v["drum_diameter"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Weigh feeder: belt load, belt speed and range",
        version="1.0.0",
        summary="Load per metre of a weigh feeder from gate height and width, the belt speed for a set flow, the flows at its least and greatest speed, the load on the scale, the drum speed and the error from a change of the empty weight.",
        keywords=(
            "weigh feeder",
            "loss in weight",
            "gravimetric feeder",
            "belt speed",
            "turndown",
            "定量给料机",
            "皮带秤给料",
            "称重给料",
            "带速",
            "调节比",
            "计量",
        ),
        inputs=(
            Param("mass_flow", "Flow that is set.", unit="t/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "skirt_width", "Width between the skirts.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "layer_height",
                "Height of the material on the belt.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shape_factor",
                "Real over rectangular section of the layer.",
                symbol="k_f",
                required=False,
                default=1.0,
                default_reason="full rectangle",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "least_speed",
                "Lowest belt speed of the drive.",
                unit="m/s",
                symbol="v_min",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "greatest_speed",
                "Highest belt speed.",
                unit="m/s",
                symbol="v_max",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "weigh_length",
                "Length of belt that the scale weighs.",
                unit="mm",
                symbol="L_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "zero_shift",
                "Change of the empty weight on the scale since it was set to zero.",
                unit="kg",
                symbol="m_0",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "drum_diameter",
                "Diameter of the drive drum with half the belt thickness on both sides.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("line_load", "Material per length.", "kg/m", "q"),
            Output("belt_speed", "Belt speed for the set flow.", "m/s", "v"),
            Output("least_flow", "Flow at the lowest speed.", "t/h", "Q_min"),
            Output("greatest_flow", "Flow at the highest speed.", "t/h", "Q_max"),
            Output("speed_share", "Belt speed over the highest one.", "1", "k_v"),
            Output("scale_load", "Material on the scale.", "kg", "m_w"),
            Output("scale_time", "Time of the material on the scale.", "s", "t_w"),
            Output("zero_error", "Error of the flow from the change of the empty weight, in percent.", "1", "e_0"),
            Output("drum_speed", "Speed of the drive drum.", "rpm", "n"),
        ),
        formulas=(
            "q = k_f·ρ·b·h/10⁶, v = Q/(3.6·q)",
            "Q_min = 3.6·q·v_min, Q_max = 3.6·q·v_max",
            "m_w = q·L_w/1000, e_0 = 100·m_0/m_w, n = 60000·v/(π·D)",
        ),
        assumptions=(
            "The gate forms an even layer, and the material does not slip on the belt.",
            "The control changes the speed only. The layer stays as it is.",
        ),
        limitations=(
            "Flushing powders run through under the gate and are not dosed.",
            "The accuracy of the whole feeder also depends on belt tension and alignment: see mechanical/Z-4506.",
        ),
        sources=(WEIGH_FEEDER,),
        related=(
            "mechanical/Z-7106",
            "mechanical/Z-4506",
            "mechanical/Z-1101",
        ),
        formula=_formula,
    )
)
