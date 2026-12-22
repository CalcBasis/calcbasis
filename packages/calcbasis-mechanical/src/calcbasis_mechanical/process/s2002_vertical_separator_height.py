"""mechanical/S-2002 — height of a vertical gas-liquid separator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import MECHANICS, RATIO_LINES, VERTICAL_CLEARANCES, VERTICAL_HEIGHTS, positive

CALC_ID = "mechanical/S-2002"

FOOT, INCH, POUND = 0.3048, 0.0254, 0.45359237


def nozzle_size(qg, ql, rho_g, rho_l):
    """Least inlet nozzle (m) at 60/sqrt(density) in ft/s with the density in lb/ft3; flows in m3/s."""
    flow = qg + ql
    rho = (qg * rho_g + ql * rho_l) / flow
    speed = 60.0 / math.sqrt(rho * FOOT**3 / POUND) * FOOT
    return math.sqrt(4.0 * flow / (math.pi * speed))


def _formula(v, ctx):
    d, ql = v["diameter"] / 1000.0, v["liquid_flow"] / 3600.0
    area = math.pi * d**2 / 4.0
    if v["nozzle_diameter"] is None:
        nozzle = nozzle_size(v["gas_flow"] / 3600.0, ql, v["gas_density"], v["liquid_density"])
    else:
        nozzle = v["nozzle_diameter"] / 1000.0
    pad = v["pad_thickness"] / 1000.0
    holdup = max(ql * v["holdup_time"] * 60.0 / area, 12.0 * INCH)
    surge = ql * v["surge_time"] * 60.0 / area
    if v["method"] == "svrcek_monnery":
        surge = max(surge, 6.0 * INCH)
        inlet = 12.0 * INCH + nozzle
        gas = (24.0 if pad > 0.0 else 36.0) * INCH + nozzle / 2.0
    else:
        surge = max(surge, 12.0 * INCH)
        inlet = 2.0 * nozzle
        gas = max(d, 24.0 * INCH)
    low = v["low_level"] / 1000.0
    top = pad + 12.0 * INCH if pad > 0.0 else 0.0
    height = low + holdup + surge + inlet + gas + top
    if v["height_step"] > 0.0:
        step = v["height_step"] / 1000.0
        height = max(height, step * math.ceil(height / step - 1e-9))
    ratio = height / d
    if ratio > 5.0:
        ctx.warn("slender", f"L/D is {ratio:.3g}, above 5: take a larger diameter.")
    elif ratio < 3.0:
        ctx.warn("stout", f"L/D is {ratio:.3g}, below 3: a horizontal vessel may be cheaper, or add liquid volume.")
    normal = low + holdup
    high = normal + surge
    out = {
        "height": height * 1000.0,
        "ratio": ratio,
        "normal_level": normal * 1000.0,
        "high_level": high * 1000.0,
        "nozzle_size": nozzle * 1000.0,
        "holdup_height": holdup * 1000.0,
        "surge_height": surge * 1000.0,
        "inlet_height": inlet * 1000.0,
        "gas_height": gas * 1000.0,
        "top_height": top * 1000.0,
    }
    if ql > 0.0:
        out["holdup"] = holdup * area / ql / 60.0
        out["surge"] = surge * area / ql / 60.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Height of a vertical gas-liquid separator",
        version="1.0.0",
        summary=(
            "Height between the head seams of an upright separator, built up from the liquid levels, the zone of "
            "the inlet nozzle, the room for droplets to fall and the mist eliminator."
        ),
        keywords=(
            "vertical separator height",
            "seam to seam length separator",
            "disengagement height",
            "Svrcek Monnery vertical",
            "knock-out drum height",
            "liquid holdup surge height",
            "立式分离器高度",
            "气相沉降高度",
            "液位高度分段",
            "立式气液分离罐高度",
            "缓冲高度",
        ),
        inputs=(
            positive("diameter", "Inside diameter, for example from mechanical/S-2001.", "mm", "D"),
            Param("gas_flow", "Gas flow at the conditions in the vessel.", unit="m**3/h", symbol="Q_g", hard_min=0.0),
            positive("gas_density", "Density of the gas.", "kg/m**3", "ρ_g"),
            Param("liquid_flow", "Liquid flow.", unit="m**3/h", symbol="Q_l", hard_min=0.0),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            Param(
                "holdup_time",
                "Time from the normal to the low level with the inlet shut.",
                unit="min",
                symbol="t_h",
                hard_min=0.0,
            ),
            Param(
                "surge_time",
                "Time from the normal to the high level with the outlet shut.",
                unit="min",
                symbol="t_s",
                hard_min=0.0,
            ),
            Param(
                "method",
                "svrcek_monnery: gas space of 36 in, or 24 in below a mist eliminator, plus half the nozzle. gpsa: gas space of one diameter, at least 24 in, and an inlet zone of two nozzle diameters.",
                kind="choice",
                choices=("svrcek_monnery", "gpsa"),
                required=False,
                default="svrcek_monnery",
                default_reason="the more detailed rule",
            ),
            positive(
                "nozzle_diameter",
                "Inside diameter of the inlet nozzle, if it is known. Otherwise the usual least size is used.",
                "mm",
                "d_g",
                required=False,
            ),
            Param(
                "pad_thickness",
                "Thickness of the mist eliminator; 0 without one.",
                unit="mm",
                symbol="s_p",
                hard_min=0.0,
                required=False,
                default=0,
                default_reason="no mist eliminator",
            ),
            positive(
                "low_level",
                "Height of the low level above the lower head seam.",
                "mm",
                "h_1",
                required=False,
                default=304.8,
                default_reason="12 in",
            ),
            Param(
                "height_step",
                "Round the height up to a multiple of this step; 0 for no rounding.",
                unit="mm",
                symbol="s_h",
                hard_min=0.0,
                required=False,
                default=0,
                default_reason="no rounding",
            ),
        ),
        checks=(
            Check(
                "liquid_heavier",
                "hard",
                "The liquid must be denser than the gas",
                lambda v: v["liquid_density"] > v["gas_density"],
                hint="Check whether the two densities were swapped.",
            ),
            Check(
                "some_flow",
                "hard",
                "There must be a gas or a liquid flow",
                lambda v: v["gas_flow"] + v["liquid_flow"] > 0.0,
                hint="Give at least one flow.",
            ),
        ),
        outputs=(
            Output("height", "Height between the head seams.", "mm", "H"),
            Output("ratio", "Height over diameter.", "1", "x_D"),
            Output("normal_level", "Height of the normal level.", "mm", "h_n"),
            Output("high_level", "Height of the high level.", "mm", "h_h"),
            Output("nozzle_size", "Inlet nozzle used.", "mm", "d_n"),
            Output("holdup_height", "From the low to the normal level.", "mm", "H_h"),
            Output("surge_height", "From the normal to the high level.", "mm", "H_s"),
            Output(
                "inlet_height",
                "From the high level to the middle of the inlet nozzle (svrcek_monnery), or the zone of the nozzle (gpsa).",
                "mm",
                "H_i",
            ),
            Output("gas_height", "From the inlet to the mist eliminator or the upper head seam.", "mm", "H_d"),
            Output("top_height", "Mist eliminator with 12 in above it.", "mm", "H_m"),
            Output("holdup", "Real time between the normal and the low level.", "min", "t_n"),
            Output("surge", "Real time between the normal and the high level.", "min", "t_u"),
        ),
        formulas=(
            "d_n = √[4·(Q_g + Q_l)/(π·v_n)], v_n = 60/√ρ_m (ft/s, lb/ft³)",
            "H_h = max[4·Q_l·t_h/(π·D²), 12 in], H_s = max[4·Q_l·t_s/(π·D²), 6 in (gpsa: 12 in)]",
            "H_i = 12 in + d_n (gpsa: 2·d_n)",
            "H_d = 36 in + d_n/2, 24 in + d_n/2 with s_p > 0 (gpsa: max(D, 24 in))",
            "H_m = s_p + 12 in (0 if s_p = 0)",
            "H = h_1 + H_h + H_s + H_i + H_d + H_m, x_D = H/D",
            "h_n = h_1 + H_h, h_h = h_n + H_s",
            "t_n = π·D²·H_h/(4·Q_l), t_u = π·D²·H_s/(4·Q_l)",
        ),
        assumptions=(
            (
                "The diameter is large enough for the gas, see mechanical/S-2001. The liquid in the lower head is "
                "left out."
            ),
            ("The inlet has a deflector or another device that turns the feed away from the liquid."),
        ),
        limitations=(
            (
                "Another published guide asks for more: 36 in plus half the nozzle and at least 48 in above it, "
                "and 12 in plus half the nozzle and at least 18 in below it."
            ),
            (
                "In a wide vessel more gas height than the first rule gives evens the flow; compare with the "
                "second rule."
            ),
            (
                "The original article of Svrcek and Monnery was not read; the rules are those that two later "
                "sources restate."
            ),
        ),
        sources=(
            VERTICAL_HEIGHTS,
            VERTICAL_CLEARANCES,
            RATIO_LINES,
            MECHANICS,
        ),
        related=(
            "mechanical/S-2001",
            "mechanical/S-1102",
            "mechanical/S-2201",
            "mechanical/S-1201",
        ),
        formula=_formula,
    )
)
