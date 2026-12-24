"""mechanical/Q-2009 — bypass line and orifice for the least flow of a pump."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, VALVE, G, scope_error

CALC_ID = "mechanical/Q-2009"


def _formula(v, ctx):
    flow = v["least_flow"] - v["process_flow"]
    if flow <= 0.0:
        raise scope_error(CALC_ID, "the process alone takes more than the least flow.", "No bypass is needed.")
    rho = v["density"]
    drop = rho * G * (v["head_at_least_flow"] - v["return_static_head"] - v["line_loss"]) / 1000.0
    if drop <= 0.0:
        raise scope_error(
            CALC_ID, "the head does not drive the bypass flow.", "Use a wider line or a lower return point."
        )
    jet = math.sqrt(2000.0 * drop / rho)
    if drop > 1000.0:
        ctx.warn(
            "large_drop", "More than 10 bar in one orifice: split the drop over several, against noise and erosion."
        )
    out = {
        "bypass_flow": flow,
        "orifice_pressure_drop": drop,
        "orifice_diameter": 1000.0 * math.sqrt(4.0 * flow / 3600.0 / (math.pi * v["discharge_coefficient"] * jet)),
        "flow_coefficient": flow * math.sqrt(100.0 / drop * rho / 1000.0),
        "jet_velocity": jet,
    }
    if v["efficiency"] is not None:
        out["wasted_power"] = rho * G * flow / 3600.0 * v["head_at_least_flow"] / v["efficiency"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bypass line and orifice for the least flow of a pump",
        version="1.0.0",
        summary="Flow that a bypass must return to keep a pump above its least flow, the pressure that an orifice or valve in the line must take, its bore and flow coefficient, and the power that the bypass wastes.",
        keywords=(
            "minimum flow bypass",
            "pump recirculation line",
            "bypass orifice",
            "minimum flow valve",
            "最小流量旁通",
            "泵回流管线",
            "最小流量阀",
            "回流孔板",
        ),
        inputs=(
            Param(
                "least_flow",
                "Least flow that the pump may run at.",
                unit="m**3/h",
                symbol="Q_min",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("process_flow", "Smallest flow that the process takes.", unit="m**3/h", symbol="Q_p", hard_min=0.0),
            Param(
                "head_at_least_flow",
                "Head of the pump at its least flow.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "return_static_head",
                "Height of the return point above the suction level, with any pressure there as head.",
                unit="m",
                symbol="H_s",
                required=False,
                default=0.0,
                default_reason="returns to the suction tank",
            ),
            Param(
                "line_loss",
                "Friction loss of the bypass line at the bypass flow, without the orifice.",
                unit="m",
                symbol="h_f",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the orifice.",
                symbol="C_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "efficiency",
                "Efficiency of the pump at its least flow.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("bypass_flow", "Flow through the bypass.", "m**3/h", "Q_b"),
            Output("orifice_pressure_drop", "Pressure that the orifice or valve must take.", "kPa", "Δp"),
            Output("orifice_diameter", "Bore of a single orifice.", "mm", "d"),
            Output("flow_coefficient", "Flow coefficient of a valve in its place.", "m**3/h", "K_v"),
            Output("jet_velocity", "Velocity of the free jet by this pressure drop.", "m/s", "v_j"),
            Output("wasted_power", "Shaft power that goes into the bypass flow.", "kW", "P_b"),
        ),
        formulas=(
            "Q_b = Q_min − Q_p",
            "Δp = ρ·g·(H − H_s − h_f)",
            "v_j = √(2·Δp/ρ), d = √[4·Q_b/(π·C_d·v_j)]",
            "K_v = Q_b·√[(100 kPa/Δp)·ρ/1000], P_b = ρ·g·Q_b·H/η",
        ),
        assumptions=(
            "The orifice is small against the pipe, so the velocity before it does not count.",
            "The liquid does not boil or cavitate in the orifice.",
        ),
        limitations=(
            "Choked and flashing flow need the pressure behind the orifice and are not checked.",
            "With an orifice that is always open the pump must deliver process and bypass flow together at full load.",
        ),
        sources=(
            BALANCE,
            VALVE,
        ),
        related=(
            "mechanical/P-344",
            "mechanical/P-316",
            "mechanical/Q-2008",
            "mechanical/Q-2011",
        ),
        formula=_formula,
    )
)
