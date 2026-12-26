"""mechanical/Y-7105 — pQ² diagram: working point of machine and gate."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import PQ_LINE, round_area

CALC_ID = "mechanical/Y-7105"


def _formula(v, ctx):
    static = 1e6 * v["accumulator_pressure"] * (v["piston_diameter"] / v["plunger_diameter"]) ** 2
    plunger = round_area(v["plunger_diameter"] / 1000.0)
    largest = v["valve_opening"] / 100.0 * v["dry_shot_speed"] * plunger
    opening = v["discharge_factor"] * v["gate_area"] / 1e6
    machine, gate = static / largest**2, 0.5 * v["metal_density"] / opening**2
    square = static / (machine + gate)
    flow = math.sqrt(square)
    pressure = gate * square
    return {
        "metal_pressure": pressure / 1e6,
        "flow": 1000.0 * flow,
        "gate_speed": flow / (v["gate_area"] / 1e6),
        "plunger_speed": flow / plunger,
        "fill_time": v["metal_volume"] / 1000.0 / flow,
        "static_pressure": static / 1e6,
        "largest_flow": 1000.0 * largest,
        "shot_power": pressure * flow / 1000.0,
        "best_gate": 1e6 * largest / v["discharge_factor"] * math.sqrt(v["metal_density"] / (4.0 * static)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="PQ² diagram: working point of machine and gate",
        version="1.0.0",
        summary="Pressure on the metal, flow, gate speed and fill time where the line of the shot cylinder meets the line of the gate in the pressure-flow-squared diagram.",
        keywords=(
            "PQ2",
            "PQ squared diagram",
            "dry shot speed",
            "die casting machine",
            "gate speed",
            "压射系统",
            "PQ2图",
            "空压射速度",
            "压铸机匹配",
        ),
        inputs=(
            Param(
                "accumulator_pressure",
                "Pressure of the hydraulic fluid on the shot piston.",
                unit="MPa",
                symbol="p_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "piston_diameter",
                "Diameter of the hydraulic shot piston.",
                unit="mm",
                symbol="D_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plunger_diameter",
                "Diameter of the plunger in the sleeve.",
                unit="mm",
                symbol="D_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dry_shot_speed",
                "Largest speed of the plunger without metal.",
                unit="m/s",
                symbol="v_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "valve_opening",
                "Share of the largest speed that is set at the valve.",
                unit="percent",
                symbol="k_v",
                required=False,
                default=100.0,
                default_reason="valve fully open",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param("gate_area", "Area of the gate.", unit="mm**2", symbol="A_g", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "discharge_factor",
                "Loss factor of the gate.",
                symbol="c_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "metal_density",
                "Density of the liquid metal.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "metal_volume",
                "Volume that passes the gate.",
                unit="cm**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("metal_pressure", "Pressure on the metal while it fills.", "MPa", "p"),
            Output("flow", "Flow of metal.", "L/s", "Q"),
            Output("gate_speed", "Speed in the gate, flow over area.", "m/s", "v_g"),
            Output("plunger_speed", "Speed of the plunger.", "m/s", "v_p"),
            Output("fill_time", "Fill time.", "ms", "t"),
            Output("static_pressure", "Pressure on the metal at rest.", "MPa", "p_s"),
            Output("largest_flow", "Flow without back pressure.", "L/s", "Q_m"),
            Output("shot_power", "Power passed to the metal.", "kW", "P"),
            Output("best_gate", "Gate area with the largest power.", "mm**2", "A_o"),
        ),
        formulas=(
            "p_s = p_a·(D_h/D_p)², Q_m = k_v·v_d·π·D_p²/4",
            "p = p_s·(1 − Q²/Q_m²)",
            "p = ρ/2·(Q/(c_d·A_g))²",
            "A_o = Q_m/c_d·√(ρ/(4·p_s))",
        ),
        assumptions=(
            "The resistance of the hydraulics grows with the square of the speed and nothing else brakes the plunger.",
            "The pressure in the accumulator stays constant during the shot.",
        ),
        limitations=(
            "Losses in runners are counted only through the loss factor of the gate.",
            "The pressure after filling, from the intensifier, is not part of the diagram.",
            "Closing the valve lowers the largest flow in proportion, as assumed for a simple throttle.",
        ),
        sources=(PQ_LINE,),
        related=(
            "mechanical/Y-7101",
            "mechanical/Y-7104",
            "mechanical/Y-7103",
        ),
        formula=_formula,
    )
)
