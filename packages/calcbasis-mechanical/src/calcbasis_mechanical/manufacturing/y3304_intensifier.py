"""mechanical/Y-3304 — water jet intensifier: pressure, oil flow and strokes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import INTENSIFIER, NPTEL_JET, one_of, round_area, scope_error

CALC_ID = "mechanical/Y-3304"


def _formula(v, ctx):
    if one_of(CALC_ID, v, ("piston_diameter", "area_ratio")) == "area_ratio":
        ratio = v["area_ratio"]
    else:
        ratio = (v["piston_diameter"] / v["plunger_diameter"]) ** 2 - 1.0
    if ratio <= 1.0:
        raise scope_error(CALC_ID, "the oil side is not larger than the water side.", "Take a larger piston.")
    pressure = v["efficiency"] * ratio * v["oil_pressure"]
    swept = v["water_flow"] / (1.0 - v["compression"])  # L/min pushed by the plunger
    out = {
        "water_pressure": pressure,
        "ratio": ratio,
        "oil_flow": ratio * swept,
        "oil_power": v["oil_pressure"] * ratio * swept / 60.0,
        "water_power": pressure * v["water_flow"] / 60.0,
        "stroke_rate": swept * 1.0e6 / (round_area(v["plunger_diameter"]) * v["stroke"]),
    }
    if v["discharge_factor"] is not None:
        speed = math.sqrt(2.0 * pressure * 1.0e6 / 1000.0)  # m/s
        area = v["water_flow"] / 60000.0 / (v["discharge_factor"] * speed) * 1.0e6  # mm²
        out["orifice"] = math.sqrt(4.0 * area / math.pi)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water jet intensifier: pressure, oil flow and strokes",
        version="1.0.0",
        summary="Water pressure of a double-acting intensifier from the oil pressure and the ratio of areas, oil flow and power for a water flow, strokes per minute, and the largest orifice it can feed.",
        keywords=(
            "intensifier",
            "water jet",
            "pressure ratio",
            "strokes",
            "orifice",
            "增压器",
            "增压比",
            "水射流",
            "高压泵",
            "行程次数",
        ),
        inputs=(
            Param(
                "oil_pressure", "Pressure of the oil.", unit="MPa", symbol="p_o", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "plunger_diameter",
                "Diameter of the water plunger.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "piston_diameter",
                "Diameter of the oil piston. Give this or area_ratio.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area_ratio",
                "Area under oil over area of the plunger.",
                symbol="i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("stroke", "Stroke of the piston.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "water_flow",
                "Water flow, measured at low pressure.",
                unit="L/min",
                symbol="Q_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compression",
                "Volume that the water loses under pressure, share.",
                symbol="κ",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "efficiency",
                "Mechanical efficiency of the intensifier.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="no friction",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "discharge_factor",
                "Discharge factor of the orifice, for its diameter.",
                symbol="c_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("water_pressure", "Pressure of the water.", "MPa", "p_w"),
            Output("ratio", "Ratio of the areas.", "1", "i"),
            Output("oil_flow", "Flow of oil.", "L/min", "Q_o"),
            Output("oil_power", "Power of the oil.", "kW", "P_o"),
            Output("water_power", "Power of the water jet.", "kW", "P_w"),
            Output("stroke_rate", "Single strokes per minute.", "1/min", "n_s"),
            Output("orifice", "Orifice that passes the flow at this pressure.", "mm", "d_n"),
        ),
        formulas=(
            "i = (D² − d²)/d²",
            "p_w = η·i·p_o",
            "n_s = Q_w/((1 − κ)·s·π·d²/4)",
            "Q_o = i·Q_w/(1 − κ), P_o = p_o·Q_o",
        ),
        assumptions=(
            "Double-acting unit: the oil presses on the ring around the plunger rod on either side.",
            "The flow through the orifice is worked out for water of 1000 kg/m³.",
        ),
        limitations=(
            "At 400 MPa water loses more than a tenth of its volume, so give the compression for the strokes and the oil flow.",
            "The pressure dips at each reversal unless an attenuator evens it out.",
        ),
        sources=(
            NPTEL_JET,
            INTENSIFIER,
        ),
        related=(
            "mechanical/Y-3303",
            "mechanical/Y-3306",
            "mechanical/F-3013",
        ),
        formula=_formula,
    )
)
