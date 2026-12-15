"""mechanical/W-14 — arc energy, heat input and cooling time t8/5 (EN 1011)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, Source, register

EN_1011 = Source(
    title="EN 1011-1 and EN 1011-2, Welding — Recommendations for welding of metallic materials "
    "(heat input; cooling time t8/5 for unalloyed and low-alloy steels)",
    publisher="CEN",
    license_status="method_cited",
    note="Heat input formula and the two cooling-time formulas (three- and two-dimensional heat flow). "
    "Formulas cited; thermal efficiency and shape factor tables are not reproduced, both are inputs.",
)


def _formula(v, ctx):
    arc_energy = v["arc_voltage"] * v["welding_current"] / v["travel_speed"] / 1000.0  # kJ/mm
    heat_input = v["thermal_efficiency"] * arc_energy
    out = {"arc_energy": arc_energy, "heat_input": heat_input}
    thickness = v["plate_thickness"]
    if thickness is None:
        return out
    t0 = v["preheat_temperature"]
    low, high = 1.0 / (500.0 - t0), 1.0 / (800.0 - t0)
    three_d = (6700.0 - 5.0 * t0) * heat_input * (low - high) * v["shape_factor_3d"]
    two_d = (4300.0 - 4.3 * t0) * 1.0e5 * heat_input**2 / thickness**2 * (low**2 - high**2) * v["shape_factor_2d"]
    transition = math.sqrt((4300.0 - 4.3 * t0) / (6700.0 - 5.0 * t0) * 1.0e5 * heat_input * (low + high))
    out["transition_thickness"] = transition
    out["cooling_time_3d"] = three_d
    out["cooling_time_2d"] = two_d
    # Thick plate: heat flows in three dimensions and the thickness no longer matters.
    out["cooling_time"] = three_d if thickness >= transition else two_d
    out["heat_flow_dimensions"] = 3.0 if thickness >= transition else 2.0
    return out


register(
    Calculation(
        id="mechanical/W-14",
        name="Heat input and cooling time t8/5",
        version="1.0.0",
        summary=(
            "Arc energy and heat input of an arc weld from voltage, current, travel speed and the thermal "
            "efficiency of the process, and, when the plate thickness is given, the cooling time from 800 °C to "
            "500 °C (t8/5) by the EN 1011-2 formulas for two- and three-dimensional heat flow, with the "
            "transition thickness that decides which applies. t8/5 governs the hardness and toughness of the "
            "heat-affected zone of unalloyed and low-alloy steels."
        ),
        keywords=(
            "heat input",
            "arc energy",
            "t8/5",
            "cooling time",
            "transition thickness",
            "EN 1011",
            "travel speed",
            "热输入",
            "线能量",
            "冷却时间",
            "焊接速度",
        ),  # fmt: skip
        inputs=(
            Param("arc_voltage", "Arc voltage.", unit="V", symbol="U", hard_min=5.0, hard_max=100.0),
            Param("welding_current", "Welding current.", unit="A", symbol="I", hard_min=5.0, hard_max=3000.0),
            Param(
                "travel_speed",
                "Travel speed of the arc along the joint.",
                unit="mm/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "thermal_efficiency",
                "Thermal efficiency k of the process: the share of the arc energy that enters the work. EN 1011-1 "
                "uses about 1.0 for submerged arc, 0.8 for manual metal arc and MIG/MAG, 0.6 for TIG and plasma. "
                "No default: it depends on the process.",
                symbol="k",
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "plate_thickness",
                "Plate thickness d. Optional: give it to get the cooling time.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
            ),
            Param(
                "preheat_temperature",
                "Preheat or interpass temperature T_0 of the plate before the pass.",
                unit="degC",
                symbol="T_0",
                default=20.0,
                default_reason="Room temperature, that is, no preheat.",
                hard_min=-50.0,
                hard_max=400.0,
                range_reason="The formulas describe cooling to 500 °C, so the plate must be well below that.",
            ),
            Param(
                "shape_factor_3d",
                "Shape factor F_3 of the joint for three-dimensional heat flow.",
                symbol="F_3",
                default=1.0,
                default_reason="Run on plate. EN 1011-2 gives other values for fillet and butt joints.",
                hard_min=0.3,
                hard_max=1.5,
            ),
            Param(
                "shape_factor_2d",
                "Shape factor F_2 of the joint for two-dimensional heat flow.",
                symbol="F_2",
                default=1.0,
                default_reason="Run on plate. EN 1011-2 gives other values for fillet and butt joints.",
                hard_min=0.3,
                hard_max=1.5,
            ),
        ),  # fmt: skip
        outputs=(
            Output("heat_input", "Heat input Q = k · U · I / v.", "kJ/mm", "Q"),
            Output("arc_energy", "Arc energy U · I / v, without the efficiency.", "kJ/mm", "E"),
            Output("cooling_time", "Cooling time t8/5 for the plate thickness given.", "s", "t8/5"),
            Output("transition_thickness", "Thickness above which the heat flow is three-dimensional.", "mm", "d_t"),
            Output("heat_flow_dimensions", "3 or 2: which formula gave cooling_time.", "1"),
            Output("cooling_time_3d", "t8/5 by the three-dimensional formula.", "s", intermediate=True),
            Output("cooling_time_2d", "t8/5 by the two-dimensional formula.", "s", intermediate=True),
        ),
        formulas=(
            "Q = k · U · I / v   (kJ/mm with v in mm/s and U · I in kW)",
            "3D: t8/5 = (6700 − 5·T_0) · Q · (1/(500 − T_0) − 1/(800 − T_0)) · F_3",
            "2D: t8/5 = (4300 − 4.3·T_0) · 10⁵ · Q² / d² · (1/(500 − T_0)² − 1/(800 − T_0)²) · F_2",
            "d_t = √[ (4300 − 4.3·T_0) / (6700 − 5·T_0) · 10⁵ · Q · (1/(500 − T_0) + 1/(800 − T_0)) ]",
        ),
        assumptions=(
            "Unalloyed or low-alloy steel; the constants in the formulas are for these steels.",
            "Single pass on a plate that is large compared with the heated zone.",
        ),
        limitations=(
            "Not for austenitic stainless steels, aluminium or other metals.",
            "Near the transition thickness neither formula is exact; the result is an estimate.",
            "Permissible ranges of t8/5 for a steel come from the steel maker or from procedure tests.",
        ),
        checks=(
            Check(
                "shape_factors_default",
                "soft",
                "The shape factors are 1 (run on plate). For a fillet or butt joint take F_2 and F_3 from EN 1011-2.",
                lambda v: (
                    v.get("plate_thickness") is None or v["shape_factor_3d"] != 1.0 or v["shape_factor_2d"] != 1.0
                ),
            ),
        ),
        sources=(EN_1011,),
        related=("mechanical/W-07", "mechanical/W-22"),
        formula=_formula,
    )
)
