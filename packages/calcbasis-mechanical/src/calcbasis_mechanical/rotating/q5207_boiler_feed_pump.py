"""mechanical/Q-5207 — flow and head of a boiler feed pump."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, G, scope_error

CALC_ID = "mechanical/Q-5207"


def _formula(v, ctx):
    mass = (1.0 + v["flow_reserve"]) * (v["steam_flow"] * (1.0 + v["blowdown"]) + v["spray_flow"]) + v[
        "recirculation_flow"
    ]
    weight = v["density"] * G / 1000.0  # kPa per m
    static = v["boiler_pressure"] - v["tank_pressure"] + weight * v["height"]
    if static <= 0.0:
        raise scope_error(CALC_ID, "the water runs into the boiler by itself.", "Check the pressures; both are gauge.")
    rise = static + v["discharge_loss"] + v["suction_loss"]
    flow = 1000.0 * mass / v["density"] / v["pumps"]
    out = {
        "pump_flow": flow,
        "feedwater_mass_flow": mass,
        "head": rise / weight,
        "pressure_rise": rise,
        "static_share": static / rise,
    }
    if v["efficiency"] is not None:
        out["shaft_power"] = rise * flow / 3600.0 / v["efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flow and head of a boiler feed pump",
        version="1.0.0",
        summary="Flow of a boiler feed pump from steam output, blowdown, spray water and minimum flow, its head from boiler pressure, the lift of the safety valve, losses and height, and its shaft power.",
        keywords=(
            "boiler feed pump",
            "feedwater pump head",
            "feed pump capacity",
            "blowdown flow",
            "锅炉给水泵",
            "给水泵扬程",
            "给水泵流量",
            "排污量",
        ),
        inputs=(
            Param(
                "steam_flow",
                "Largest steam output of the boilers that the pump feeds.",
                unit="t/hour",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "blowdown",
                "Blowdown over the steam output.",
                symbol="b",
                required=False,
                default=0.0,
                default_reason="no blowdown",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "spray_flow",
                "Feedwater taken for steam cooling before the boiler.",
                unit="t/hour",
                symbol="D_s",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "recirculation_flow",
                "Flow that always returns to the feed tank.",
                unit="t/hour",
                symbol="D_r",
                required=False,
                default=0.0,
                default_reason="none or closed at full load",
                hard_min=0.0,
            ),
            Param(
                "flow_reserve",
                "Reserve on the flow, as 0.1 for 10 %.",
                symbol="s_Q",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "pumps",
                "Number of pumps that run together.",
                symbol="z",
                required=False,
                default=1.0,
                default_reason="one pump",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "boiler_pressure",
                "Gauge pressure in the drum against which the pump must feed, usually that of the safety valve.",
                unit="kPa",
                symbol="p_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tank_pressure",
                "Gauge pressure in the feed tank.",
                unit="kPa",
                symbol="p_0",
                required=False,
                default=0.0,
                default_reason="open tank",
                hard_min=0.0,
            ),
            Param("height", "Water level in the drum above that in the feed tank.", unit="m", symbol="H_z"),
            Param(
                "discharge_loss",
                "Pressure loss from the pump to the drum with valves and heaters.",
                unit="kPa",
                symbol="Δp_d",
                hard_min=0.0,
            ),
            Param(
                "suction_loss",
                "Pressure loss of the suction line.",
                unit="kPa",
                symbol="Δp_s",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "density",
                "Density of the feedwater at the pump.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency of the pump.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("pump_flow", "Flow of one pump.", "m**3/h", "Q"),
            Output("feedwater_mass_flow", "Mass flow of all pumps with reserve.", "t/hour", "G"),
            Output("head", "Head of the pump.", "m", "H"),
            Output("pressure_rise", "Pressure rise in the pump.", "kPa", "Δp"),
            Output("shaft_power", "Shaft power of one pump.", "kW", "P"),
            Output("static_share", "Part of the head that does not depend on the flow.", "1", "w"),
        ),
        formulas=(
            "G = (1 + s_Q)·[D·(1 + b) + D_s] + D_r",
            "Q = G/(z·ρ)",
            "Δp = p_b − p_0 + ρ·g·H_z + Δp_d + Δp_s, H = Δp/(ρ·g)",
            "P = Δp·Q/η",
        ),
        assumptions=(
            "The density is that of the hot water at the pump and holds for the whole line.",
            "All pumps that run share the flow evenly.",
        ),
        limitations=(
            "What reserve and what number of standby pumps a boiler code asks for must come from that code.",
            "The suction head of hot water near boiling needs its own check, also when the pressure in the feed tank falls.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/Q-1101",
            "mechanical/Q-2008",
            "mechanical/Q-2009",
            "mechanical/P-337",
        ),
        formula=_formula,
    )
)
