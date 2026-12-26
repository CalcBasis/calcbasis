"""mechanical/Y-4302 — coolant nozzle: jet speed, flow and pressure."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NOZZLE, one_of

CALC_ID = "mechanical/Y-4302"


def _formula(v, ctx):
    rho, slip = v["density"], v["speed_factor"]
    if one_of(CALC_ID, v, ("pressure", "jet_speed")) == "pressure":
        pressure = v["pressure"]
        speed = slip * math.sqrt(2e6 * pressure / rho)
    else:
        speed = v["jet_speed"]
        pressure = rho * (speed / slip) ** 2 / 2e6
    if one_of(CALC_ID, v, ("nozzle_diameter", "wanted_flow")) == "nozzle_diameter":
        size = v["nozzle_diameter"]
        flow = v["nozzles"] * v["contraction"] * math.pi / 4.0 * size**2 * speed * 0.06
    else:
        flow = v["wanted_flow"]
        size = math.sqrt(flow / (v["nozzles"] * v["contraction"] * math.pi / 4.0 * speed * 0.06))
    out = {
        "speed": speed,
        "nozzle_pressure": pressure,
        "flow": flow,
        "diameter": size,
        "jet_force": rho * flow / 60000.0 * speed,
    }
    if v["pump_efficiency"] is not None:
        out["pump_power"] = pressure * flow / 60.0 / (v["pump_efficiency"] / 100.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Coolant nozzle: jet speed, flow and pressure",
        version="1.0.0",
        summary="Jet speed and flow of coolant nozzles from the pressure, or the pressure for a wanted jet speed such as that of a grinding wheel, with the nozzle size for a flow and the pump power.",
        keywords=(
            "coolant nozzle",
            "jet speed",
            "high pressure coolant",
            "grinding coolant",
            "pump power",
            "冷却液喷嘴",
            "射流速度",
            "高压冷却",
            "磨削冷却",
        ),
        inputs=(
            Param(
                "pressure",
                "Pressure at the nozzle.",
                unit="MPa",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "jet_speed",
                "Jet speed wanted, to get the pressure.",
                unit="m/s",
                symbol="v_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the coolant.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1000.0,
                default_reason="water based",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed_factor",
                "Real jet speed over that of Bernoulli's equation.",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "contraction",
                "Section of the jet over that of the opening.",
                symbol="ε",
                required=False,
                default=1.0,
                default_reason="rounded nozzle",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "nozzle_diameter",
                "Diameter of a nozzle.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_flow",
                "Flow wanted from all nozzles, to get the diameter.",
                unit="L/min",
                symbol="Q_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nozzles",
                "Number of nozzles.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one nozzle",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "pump_efficiency",
                "Efficiency of the pump.",
                unit="percent",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("speed", "Jet speed.", "m/s", "v"),
            Output("nozzle_pressure", "Pressure at the nozzle.", "MPa", "p_r"),
            Output("flow", "Flow of all nozzles.", "L/min", "Q"),
            Output("diameter", "Diameter of a nozzle.", "mm", "d_r"),
            Output("jet_force", "Force of all jets on a wall square to them.", "N", "F_j"),
            Output("pump_power", "Power of the pump for this pressure.", "kW", "P"),
        ),
        formulas=(
            "v = φ·√(2·p/ρ)",
            "Q = N·ε·π·d²/4·v",
            "F_j = ρ·Q·v",
            "P = p·Q/η",
        ),
        assumptions=("The speed in the pipe before the nozzle is small against that of the jet.",),
        limitations=(
            "Losses in hoses, filters and the spindle come on top of the pressure at the nozzle.",
            "The jet widens with distance: place the nozzle close to the cut.",
        ),
        sources=(NOZZLE,),
        related=(
            "mechanical/Y-1309",
            "mechanical/Y-3001",
        ),
        formula=_formula,
    )
)
