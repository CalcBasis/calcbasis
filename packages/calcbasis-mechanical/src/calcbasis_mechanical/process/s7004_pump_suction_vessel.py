"""mechanical/S-7004 — suction vessel of a pump."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS, G, positive

CALC_ID = "mechanical/S-7004"


def _formula(v, ctx):
    area = math.pi * (v["vessel_diameter"] / 1000.0) ** 2 / 4.0
    head = (v["vessel_pressure"] - v["vapor_pressure"]) * 1000.0 / (v["liquid_density"] * G)
    need = v["npsh_required"] + v["npsh_margin"] + v["friction_head"]
    pump = need - head - v["bottom_height"]
    low = max(pump, v["submergence"] / 1000.0, 0.0)
    volume = v["pump_flow"] / 60.0 * v["working_time"]
    out = {
        "low_level": low * 1000.0,
        "npsh_level": max(pump, 0.0) * 1000.0,
        "working_volume": volume,
        "normal_level": (low + volume / area) * 1000.0,
        "npsh_available": head + v["bottom_height"] + low - v["friction_head"],
        "retained_volume": area * low,
        "minimum_elevation": max(need - head - v["submergence"] / 1000.0, 0.0),
    }
    if pump > v["submergence"] / 1000.0:
        ctx.warn("npsh_governs", "The pump sets the low level; raise the vessel to need less dead volume.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump suction vessel: low level and working volume",
        version="1.0.0",
        summary=(
            "Lowest level that a vessel must keep so that its pump neither cavitates nor draws gas, and the level "
            "that adds a working volume for a given time. Shows how high the vessel must stand so that the pump "
            "no longer sets the level."
        ),
        keywords=(
            "pump suction drum",
            "minimum level NPSH",
            "low level trip pump",
            "suction vessel elevation",
            "day tank pump",
            "reflux drum pump level",
            "泵入口缓冲罐",
            "最低液位",
            "防气蚀液位",
            "低液位联锁",
            "罐底标高",
        ),
        inputs=(
            positive("pump_flow", "Flow of the pump.", "m**3/h", "Q"),
            positive("vessel_diameter", "Inside diameter of the upright vessel.", "mm", "D"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ"),
            positive("vessel_pressure", "Absolute pressure on the liquid.", "kPa", "p_s"),
            Param(
                "vapor_pressure",
                "Absolute vapour pressure at the highest temperature. Equal to the vessel pressure for a boiling liquid.",
                unit="kPa",
                symbol="p_v",
                hard_min=0.0,
            ),
            positive("npsh_required", "NPSH the pump requires at this flow.", "m", "H_r"),
            Param(
                "bottom_height",
                "Bottom of the vessel above the centre of the pump; negative if below.",
                unit="m",
                symbol="z",
            ),
            Param(
                "friction_head", "Loss of head in the suction line at this flow.", unit="m", symbol="h_f", hard_min=0.0
            ),
            Param(
                "npsh_margin",
                "Margin of NPSH above the requirement; ask the pump maker.",
                unit="m",
                symbol="H_m",
                hard_min=0.0,
            ),
            Param(
                "submergence",
                "Depth over the outlet that keeps gas out, see mechanical/P-346.",
                unit="mm",
                symbol="S",
                required=False,
                default=0.0,
                default_reason="not checked",
                hard_min=0.0,
            ),
            Param(
                "working_time",
                "Time the pump runs from the normal to the low level.",
                unit="min",
                symbol="t",
                required=False,
                default=5.0,
                default_reason="example value; choose it for the process",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("low_level", "Lowest level above the bottom.", "mm", "h_min"),
            Output("npsh_level", "Level the pump needs.", "mm", "h_p"),
            Output("normal_level", "Normal level above the bottom.", "mm", "h_n"),
            Output("working_volume", "Volume between the two levels.", "m**3", "V_w"),
            Output("retained_volume", "Volume that always stays in the vessel.", "m**3", "V_d"),
            Output("npsh_available", "NPSH at the pump at the lowest level.", "m", "H_a"),
            Output(
                "minimum_elevation",
                "Bottom above the pump at which the submergence alone sets the level.",
                "m",
                "z_min",
            ),
        ),
        formulas=(
            "h_p = max[0, H_r + H_m + h_f − (p_s − p_v)/(ρ·g) − z]",
            "h_min = max(h_p, S)",
            "V_w = Q·t, h_n = h_min + 4·V_w/(π·D²)",
            "V_d = π·D²·h_min/4",
            "H_a = (p_s − p_v)/(ρ·g) + z + h_min − h_f",
            "z_min = max[0, H_r + H_m + h_f − (p_s − p_v)/(ρ·g) − S]",
        ),
        assumptions=(
            ("Upright vessel, steady flow; the velocity head at the pump is left out."),
            ("The levels count from the lowest point of the cylinder; the lower head is on the safe side."),
        ),
        limitations=(
            ("The required NPSH rises with the flow; use the largest flow."),
            ("During a pressure drop in the vessel the liquid may boil and the available NPSH falls for a while."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/P-337",
            "mechanical/P-346",
            "mechanical/S-7001",
            "mechanical/S-1106",
        ),
        formula=_formula,
    )
)
