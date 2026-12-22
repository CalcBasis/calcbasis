"""mechanical/F-7002 — volume and oil level of a hydraulic reservoir."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-7002"

POWER_MOTION_TANK = Source(
    title="How to size a hydraulic tank",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://powermotiontech.com/hydraulics-at-work/article/21884901/how-to-size-a-hydraulic-tank",
    note="Read for the rules: 3 to 5 times the pump flow per minute plus 10 % air for open circuits, 5 to 8 times for "
    "HFC and HFD fluids, often only 1.5 to 2 times on mobile machines, and the example of a 20 gpm charge pump with "
    "60 to 100 gal.",
)


def _non_negative(name: str, description: str, unit: str, symbol: str, reason: str) -> Param:
    return Param(
        name,
        description,
        unit=unit,
        symbol=symbol,
        required=False,
        default=0.0,
        default_reason=reason,
        hard_min=0.0,
    )


def _formula(v, ctx):
    oil = v["pump_flow"] * v["residence_time"]
    rods = v["cylinder_count"] * math.pi * v["rod_diameter"] ** 2 / 4.0 * v["stroke"] / 1e6
    swing = rods + v["other_exchange_volume"]
    if swing >= oil:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cylinders and accumulators take {swing:.1f} L, more than the {oil:.1f} L of oil in the "
            "tank. No result is returned.",
            hint="Use a longer residence time, that is a larger tank.",
        )
    out = {
        "tank_volume": oil * (1.0 + v["air_share"]),
        "highest_oil_volume": oil,
        "lowest_oil_volume": oil - swing,
        "exchange_volume": swing,
        "rod_volume": rods,
    }
    if v["surface_area"] is not None:
        out["level_change"] = swing / v["surface_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic reservoir volume and oil level",
        version="1.0.0",
        summary=(
            "Size of a hydraulic tank from the pump flow and the minutes the oil should rest in it, with the air "
            "space, and the oil that leaves the tank when the cylinders extend or an accumulator fills, as a volume "
            "and as a change of level."
        ),
        keywords=(
            "hydraulic reservoir",
            "hydraulic tank",
            "tank size",
            "oil level",
            "residence time",
            "air space",
            "rod volume",
            "油箱容积",
            "液压油箱",
            "油箱选型",
            "油位变化",
            "液位",
        ),
        inputs=(
            positive("pump_flow", "Flow of all pumps that take oil from the tank.", "L/min", "Q"),
            positive(
                "residence_time",
                "Minutes of pump flow the tank should hold: 3 to 5 for open circuits, 5 to 8 for HFC and HFD fluids, "
                "often only 1.5 to 2 on mobile machines (Power & Motion).",
                "min",
                "t_v",
                soft_max=10.0,
                range_reason="published rules stay between 1.5 and 8 minutes; check the unit",
            ),
            Param(
                "air_share",
                "Air space above the highest oil level as a share of the oil.",
                symbol="x_a",
                required=False,
                default=0.1,
                default_reason="10 % air cushion (Power & Motion)",
                hard_min=0.0,
                hard_max=1.0,
            ),
            _non_negative("rod_diameter", "Rod diameter of the cylinders.", "mm", "d", "no cylinder"),
            _non_negative("stroke", "Stroke of the cylinders.", "mm", "H", "no cylinder"),
            Param(
                "cylinder_count",
                "Number of equal cylinders that extend together.",
                symbol="z",
                required=False,
                default=1.0,
                default_reason="one cylinder",
                hard_min=1.0,
                whole=True,
            ),
            _non_negative(
                "other_exchange_volume",
                "Other oil that leaves the tank for a time: accumulators, single-acting cylinders, lines that empty.",
                "L",
                "V_x",
                "none",
            ),
            positive("surface_area", "Area of the oil surface in the tank.", "m**2", "A_t", required=False),
        ),
        outputs=(
            Output("tank_volume", "Volume of the tank with the air space.", "L", "V_T"),
            Output("highest_oil_volume", "Oil with all rods in and accumulators empty.", "L", "V_max"),
            Output("lowest_oil_volume", "Oil with all rods out and accumulators full.", "L", "V_min"),
            Output("exchange_volume", "Oil that leaves and comes back.", "L", "ΔV"),
            Output("level_change", "Change of the oil level.", "mm", "Δh"),
            Output("rod_volume", "Volume of the rods.", "L", "V_r", True),
        ),
        formulas=(
            "V_max = Q·t_v",
            "V_T = V_max·(1 + x_a)",
            "V_r = z·π/4·d²·H",
            "ΔV = V_r + V_x, V_min = V_max − ΔV",
            "Δh = ΔV/A_t",
        ),
        assumptions=(
            "A double-acting cylinder with one rod takes its rod volume out of the tank when it extends.",
            "The oil surface has the same area at all levels.",
        ),
        limitations=(
            "The rule says nothing about heat; check the oil temperature with mechanical/F-7105.",
            "The suction opening has to stay well covered at the lowest level, also on a slope.",
        ),
        sources=(POWER_MOTION_TANK, MECHANICS),
        related=("mechanical/F-7105", "mechanical/F-3004", "mechanical/F-6101"),
        formula=_formula,
    )
)
