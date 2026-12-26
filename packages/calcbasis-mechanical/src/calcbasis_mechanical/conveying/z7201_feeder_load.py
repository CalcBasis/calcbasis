"""mechanical/Z-7201 — load of a mass-flow hopper on its feeder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FEEDER_LOADS, WALL_STRESS, G, hopper_pressure, scope_error

CALC_ID = "mechanical/Z-7201"


STIFFNESS = {"rigid": 0.0, "stiff": 0.1, "medium": 0.45, "flexible": 0.9}


def _formula(v, ctx):
    width, top = v["outlet_width"] / 1000.0, v["top_width"] / 1000.0
    if top <= width:
        raise CalcError("invalid_value", f"{CALC_ID}: the hopper must be wider at its top.", hint="Check both widths.")
    round_ = v["outlet"] == "round"
    if round_:
        area = math.pi / 4.0 * width**2
    elif v["outlet_length"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: a slot needs outlet_length.", hint="Give its length.")
    else:
        area = width * v["outlet_length"]
    inner, wall = math.radians(v["internal_friction_angle"]), math.radians(v["wall_friction_angle"])
    slope = math.radians(v["half_angle"])
    if wall > inner:
        raise scope_error(
            CALC_ID, "the wall cannot rub more than the material itself.", "Limit it to internal friction."
        )
    twice = wall + math.asin(min(1.0, math.sin(wall) / math.sin(inner)))
    if 2.0 * slope + twice >= math.pi:
        raise scope_error(CALC_ID, "with so flat a hopper the material does not slide on the wall.", "Make it steeper.")
    sine, shape = math.sin(inner), 2.0 if round_ else 1.0
    ratio = 2.0 * (1.0 + sine * math.cos(twice)) / (2.0 - sine * (1.0 + math.cos(2.0 * slope + twice)))
    j = shape * (ratio * (1.0 + math.tan(wall) / math.tan(slope)) - 1.0)
    unit = v["bulk_density"] * G / 1000.0  # kN/m³
    start = unit * hopper_pressure(STIFFNESS[v["support"]], width, top, slope, v["surcharge_height"])
    flow = shape * (1.0 + sine) * unit * hopper_pressure(j, width, top, slope, v["surcharge_height"])
    if flow > start:
        ctx.warn("flow_governs", "The load in flow exceeds that after filling: use the larger one for both cases.")
    return {
        "initial_load": start * area,
        "flow_load": flow * area,
        "load_ratio": start / flow,
        "initial_pressure": start,
        "flow_pressure": flow,
        "outlet_area": area,
        "wall_pressure_ratio": ratio,
        "flow_exponent": j,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Load of a mass-flow hopper on its feeder",
        version="1.0.0",
        summary="Vertical load on a feeder below a mass-flow hopper after the first filling and during flow, after Roberts, for a slot or a round outlet, with the pressures at the outlet.",
        keywords=(
            "feeder load",
            "hopper outlet pressure",
            "initial load",
            "flow load",
            "mass flow hopper",
            "给料机载荷",
            "仓压",
            "初始载荷",
            "流动载荷",
            "料斗出口压力",
        ),
        inputs=(
            Param("outlet", "Shape of hopper and outlet.", kind="choice", choices=("slot", "round")),
            Param(
                "outlet_width",
                "Width of the slot or diameter of the round outlet.",
                unit="mm",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_length",
                "Length of the slot; only for a slot.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "top_width",
                "Width or diameter of the hopper at its upper edge.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "half_angle",
                "Slope of the hopper wall against the vertical.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "internal_friction_angle",
                "Effective angle of internal friction.",
                unit="deg",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=80.0,
            ),
            Param(
                "wall_friction_angle",
                "Wall friction angle in the hopper.",
                unit="deg",
                symbol="φ_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=70.0,
            ),
            Param(
                "surcharge_height",
                "Height of material that acts on the upper edge of the hopper: pressure there over the specific weight.",
                unit="m",
                symbol="h_s",
                hard_min=0.0,
            ),
            Param(
                "support",
                "How the feeder is held and how the material yields, for the load after filling.",
                kind="choice",
                choices=("rigid", "stiff", "medium", "flexible"),
                required=False,
                default="rigid",
                default_reason="gives the highest load",
            ),
        ),
        outputs=(
            Output("initial_load", "Load after the first filling, before the feeder has run.", "kN", "Q_i"),
            Output("flow_load", "Load while material flows, and after a stop with the bin still full.", "kN", "Q_f"),
            Output("load_ratio", "Load after filling over load in flow.", "1", "i"),
            Output("initial_pressure", "Mean vertical pressure at the outlet after filling.", "kPa", "p_i"),
            Output("flow_pressure", "Vertical pressure on the feeder in flow.", "kPa", "p_f"),
            Output("outlet_area", "Area of the outlet.", "m**2", "A_o", intermediate=True),
            Output(
                "wall_pressure_ratio",
                "Pressure on the hopper wall over the mean vertical pressure in flow.",
                "1",
                "k_h",
                intermediate=True,
            ),
            Output("flow_exponent", "Exponent of the pressure in flow.", "1", "j_f", intermediate=True),
        ),
        formulas=(
            "p = γ·B/(2·(j − 1)·tan α) + (γ·h_s − γ·D/(2·(j − 1)·tan α))·(B/D)^j",
            "j_f = (m + 1)·(k_h·(1 + tan φ_w/tan α) − 1)",
            "k_h = 2·(1 + sin δ·cos 2η)/(2 − sin δ·(1 + cos 2(α + η)))",
            "2·η = φ_w + asin(sin φ_w/sin δ)",
            "Q_i = p_i·A_o, Q_f = (m + 1)·(1 + sin δ)·p·A_o",
        ),
        assumptions=(
            "The hopper is steep and smooth enough for mass flow over the whole outlet.",
            "The load after filling follows the exponent that Roberts gives for the support: 0 rigid, 0.1 stiff, 0.45 medium, 0.9 flexible.",
        ),
        limitations=(
            "Impact during filling and uneven filling are not covered.",
            "For funnel flow the full height above the outlet counts and the load does not drop when the flow starts.",
            "The weight of material between the skirts comes on top.",
        ),
        sources=(
            FEEDER_LOADS,
            WALL_STRESS,
        ),
        related=(
            "mechanical/Z-7202",
            "mechanical/Z-7106",
            "mechanical/T-9301",
            "mechanical/L-1304",
        ),
        formula=_formula,
    )
)
