"""mechanical/F-9103 — free air used by a pneumatic cylinder and its tubing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import AUTOMATIONDIRECT_AIR, ROD_FITS, SMC_SELECTION, areas
from ._pneumatic import AIR_BORE, AIR_PRESSURE, AIR_ROD

CALC_ID = "mechanical/F-9103"


def _formula(v, ctx):
    a1, a2, _ = areas(v["bore_diameter"], v["rod_diameter"])
    p, atm = v["supply_pressure"], v["atmospheric_pressure"]
    double = v["action"] == "double_acting"
    swept = (a1 + (a2 if double else 0.0)) * v["stroke"] / 10000.0  # L
    ratio = (p + atm) / atm
    length, bore = v["tube_length"], v["tube_inside_diameter"]
    if (length is None) != (bore is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give tube_length and tube_inside_diameter together, or neither.",
            hint="The tube between the valve and the cylinder is filled and vented on every stroke.",
        )
    tube = 0.0
    if length is not None:
        lines = 2.0 if double else 1.0
        tube = lines * math.pi * bore**2 / 4.0 * length * 1e-3 * p / atm  # mm² x m to L
    else:
        ctx.warn(
            "tubing_not_included",
            "The air that fills the tubes between the valve and the cylinder is not included. It matters for small "
            "cylinders on long tubes; give tube_length and tube_inside_diameter.",
        )
    cylinder = swept * ratio
    rate = v["cycles_per_minute"]
    return {
        "air_consumption": (cylinder + tube) * rate * v["cylinder_count"],
        "air_per_cycle": cylinder + tube,
        "cylinder_air_per_cycle": cylinder,
        "tube_air_per_cycle": tube,
        "compression_ratio": ratio,
        "swept_volume": swept,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic cylinder air consumption",
        version="1.0.0",
        summary=(
            "Free air used by a pneumatic cylinder: the volume swept in both strokes times the absolute pressure "
            "ratio (p + p_atm)/p_atm, plus the air that fills the tubes between valve and cylinder, per cycle and "
            "per minute. It gives the running demand on the compressor; the peak flow for sizing the valve is "
            "higher."
        ),
        keywords=(
            "air consumption",
            "pneumatic cylinder",
            "free air",
            "compressor demand",
            "scfm",
            "NL/min",
            "ANR",
            "compressed air use",
            "气缸耗气量",
            "耗气量",
            "用气量",
            "自由空气",
        ),
        inputs=(
            AIR_BORE,
            AIR_ROD,
            Param("stroke", "Stroke.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            AIR_PRESSURE,
            Param(
                "cycles_per_minute",
                "Cycles per minute; one cycle is out and back.",
                unit="1/min",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "action",
                "double_acting (air in both strokes) or single_acting (air out, spring back).",
                kind="choice",
                choices=("double_acting", "single_acting"),
                default="double_acting",
                default_reason="the common type",
            ),
            Param(
                "tube_length",
                "Length of one tube between the valve and the cylinder.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "tube_inside_diameter",
                "Inside diameter of the tube.",
                unit="mm",
                symbol="d_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cylinder_count",
                "Number of equal cylinders working at this rate.",
                symbol="z",
                default=1,
                default_reason="one cylinder",
                hard_min=1,
                whole=True,
            ),
            Param(
                "atmospheric_pressure",
                "Absolute atmospheric pressure the free air is stated at.",
                unit="bar",
                symbol="p_atm",
                default=1.01325,
                default_reason="standard atmosphere at sea level; makers also round it to 1 bar",
                hard_min=0.5,
                hard_max=1.1,
            ),
        ),
        outputs=(
            Output("air_consumption", "Free air per minute, all cylinders.", "L/min", "Q"),
            Output("air_per_cycle", "Free air of one cylinder per cycle.", "L", "V"),
            Output("cylinder_air_per_cycle", "Part that fills the cylinder.", "L", "V_c"),
            Output("tube_air_per_cycle", "Part that fills the tubes.", "L", "V_t"),
            Output("compression_ratio", "Absolute pressure over atmospheric pressure.", "1", "r"),
            Output("swept_volume", "Volume swept per cycle.", "L", "V_s", intermediate=True),
        ),
        formulas=(
            "V_s = (A_1 + A_2)·L (single-acting: A_1·L)",
            "r = (p + p_atm)/p_atm",
            "V_c = V_s·r",
            "V_t = 2·(π·d_t²/4)·l·p/p_atm (single-acting: one tube)",
            "V = V_c + V_t",
            "Q = V·N·z",
        ),
        assumptions=(
            "The air in the cylinder and the tubes is at room temperature when the stroke ends.",
            "The cylinder reaches the full supply pressure at the end of each stroke.",
            "A vented tube keeps its air at atmospheric pressure, so it takes p/p_atm of its volume per filling.",
        ),
        limitations=(
            "Leakage, cushioning volumes and dead space at the stroke ends are not included.",
            "This is the average demand. Size valves and tubes for the flow during the stroke instead.",
        ),
        checks=(ROD_FITS,),
        sources=(SMC_SELECTION, AUTOMATIONDIRECT_AIR),
        related=("mechanical/F-9101", "mechanical/P-411", "mechanical/P-401"),
        formula=_formula,
    )
)
