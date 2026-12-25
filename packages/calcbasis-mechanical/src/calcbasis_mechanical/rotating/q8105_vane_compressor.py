"""mechanical/Q-8105 — sliding vane compressor: displacement and built-in ratio."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CLEARANCE_CYCLE, VANE_CELL, ordered, path_work, scope_error

CALC_ID = "mechanical/Q-8105"


def _formula(v, ctx):
    outer, inner = v["cylinder_diameter"] / 20.0, v["rotor_diameter"] / 20.0  # radii in cm
    if inner >= outer:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the rotor must be smaller than the cylinder.", hint="Check the diameters."
        )
    if inner < 0.5 * outer:
        raise scope_error(
            CALC_ID, "the rotor is smaller than half of the cylinder.", "Real rotors must hold the vanes."
        )
    shift, count = outer - inner, v["vanes"]
    half = math.pi / count
    if v["vane_thickness"] / 10.0 * count > math.pi * inner:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the vanes take more than half of the rotor.", hint="Check vane_thickness."
        )

    def reach(angle):  # from the axis of the rotor to the cylinder; the gap is widest at 0
        return shift * math.cos(angle) + math.sqrt(outer**2 - (shift * math.sin(angle)) ** 2)

    def swept(angle):
        """Area of the sector of the cylinder from 0 to an angle, seen from the axis of the rotor."""
        beyond = angle + math.asin(shift * math.sin(angle) / outer)  # the same point seen from the axis of the cylinder
        return 0.5 * (outer**2 * beyond + outer * shift * math.sin(beyond))

    def cell(middle):
        first, last = middle - half, middle + half
        area = swept(last) - swept(first) - inner**2 * half
        return v["length"] / 10.0 * (area - v["vane_thickness"] / 20.0 * (reach(first) + reach(last) - 2.0 * inner))

    largest = cell(0.0)
    # the leading vane passes the edge of the outlet
    opening = math.pi - math.radians(v["outlet_angle"]) - half
    if opening <= 0.0:
        raise scope_error(
            CALC_ID, "the outlet opens before the cell begins to shrink.", "Lower outlet_angle or use more vanes."
        )
    left = cell(opening)
    if left <= 0.01 * largest:
        raise scope_error(CALC_ID, "the cell has almost vanished when the outlet opens.", "Raise outlet_angle.")
    ratio = largest / left
    n = v["exponent"]
    out = {
        "cell_volume": largest,
        "displacement": count * largest,
        "flow": v["volumetric_efficiency"] * v["speed"] * count * largest * 60.0 / 1e6,
        "volume_ratio": ratio,
        "built_in_ratio": ratio**n,
        "eccentricity": 10.0 * shift,
    }
    if v["suction_pressure"] is not None:
        out["inner_pressure"] = v["suction_pressure"] * ratio**n
    if v["discharge_pressure"] is not None:
        if v["suction_pressure"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: the extra work needs both pressures.", hint="Give suction_pressure."
            )
        ordered(CALC_ID, v["suction_pressure"], v["discharge_pressure"])
        wanted = v["discharge_pressure"] / v["suction_pressure"]

        def work(volumes):  # over suction pressure times cell volume
            inside = path_work(1.0, 1.0, 1.0 / volumes, n)
            return inside + wanted / volumes - 1.0

        best = work(wanted ** (1.0 / n))
        if wanted < 1.001:
            raise scope_error(CALC_ID, "the pressures are almost equal.", "Leave discharge_pressure out.")
        out["work_extra"] = work(ratio) / best - 1.0
        if out["work_extra"] > 0.1:
            ctx.warn(
                "port_mismatch", "The outlet port costs more than 10 % extra work at this pressure: move its edge."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sliding vane compressor: displacement and built-in ratio",
        version="1.0.0",
        summary="Displacement of a sliding vane compressor or vacuum pump from the cylinder, the rotor and the number of vanes, the volume of a cell when the outlet opens, the built-in pressure ratio, the flow, and the extra power when the line pressure differs from the built-in one.",
        keywords=(
            "sliding vane compressor",
            "rotary vane",
            "built-in volume ratio",
            "cell volume",
            "over-compression",
            "滑片压缩机",
            "旋片",
            "内容积比",
            "内压比",
            "过压缩",
        ),
        inputs=(
            Param(
                "cylinder_diameter",
                "Inner diameter of the cylinder.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rotor_diameter",
                "Diameter of the rotor, which touches the cylinder at one line.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the rotor.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("vanes", "Number of vanes.", symbol="z", whole=True, hard_min=2.0, hard_max=30.0),
            Param(
                "vane_thickness",
                "Thickness of the vanes.",
                unit="mm",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="neglected",
                hard_min=0.0,
            ),
            Param(
                "outlet_angle",
                "Angle from the line of contact back to the edge of the outlet port.",
                unit="deg",
                symbol="θ_o",
                hard_min=0.0,
                hard_max=180.0,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "volumetric_efficiency",
                "Flow over displacement.",
                symbol="λ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("exponent", "Exponent of the compression.", symbol="n", hard_min=1.0, hard_max=2.0),
            Param(
                "suction_pressure",
                "Absolute suction pressure.",
                unit="kPa",
                symbol="p_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Absolute pressure in the discharge line.",
                unit="kPa",
                symbol="p_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("cell_volume", "Largest volume of a cell.", "cm**3", "V_c"),
            Output("displacement", "Displacement per turn.", "cm**3", "V_h"),
            Output("flow", "Flow at the state of the suction.", "m**3/h", "Q"),
            Output("volume_ratio", "Largest volume of a cell over its volume when the outlet opens.", "1", "v_i"),
            Output("built_in_ratio", "Built-in pressure ratio.", "1", "π_i"),
            Output("inner_pressure", "Pressure in the cell when the outlet opens.", "kPa", "p_i"),
            Output(
                "work_extra",
                "Extra work because the line pressure differs from the inner one, over the work with a matching port.",
                "1",
                "e",
            ),
            Output("eccentricity", "Distance between the axes of rotor and cylinder.", "mm", "e_x"),
        ),
        formulas=(
            "e_x = (D − d)/2, ρ(θ) = e_x·cos θ + √[(D/2)² − e_x²·sin²θ]",
            "V(θ) = L·{∫[ρ² − (d/2)²]/2 dφ − s·(mean height of the two vanes)}",
            "V_h = z·V(0), Q = λ·N·V_h",
            "v_i = V(0)/V(open), π_i = v_i^n",
        ),
        assumptions=(
            "Rotor and cylinder are round and touch at one line.",
            "The vanes stand radially and always touch the cylinder.",
            "The inlet closes when a cell has its largest volume.",
        ),
        limitations=(
            "Leaks past vanes and end plates are in the volumetric efficiency.",
            "Oil that is injected fills a small part of the cell and lowers the exponent.",
            "Vanes that lean forward change the cell a little.",
        ),
        sources=(
            VANE_CELL,
            CLEARANCE_CYCLE,
        ),
        related=(
            "mechanical/F-2103",
            "mechanical/Q-8101",
            "mechanical/Q-8103",
            "mechanical/Q-8104",
        ),
        formula=_formula,
    )
)
