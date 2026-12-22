"""mechanical/F-8004 — pressure the pump must reach to move a cylinder."""

from __future__ import annotations

from calcbasis import Calculation, Check, Output, Param, register

from ._common import BORE, MECHANICS, areas, efficiency, pressure
from ._companion import ESPOSITO_RELIEF, POWER_MOTION_RELIEF

CALC_ID = "mechanical/F-8004"


def _drop(name: str, description: str, symbol: str) -> Param:
    return pressure(name, description, symbol, required=False, default=0.0, default_reason="loss left out")


def _formula(v, ctx):
    piston, ring, _ = areas(v["bore_diameter"], v["rod_diameter"])
    drive, other = (piston, ring) if v["motion"] == "extend" else (ring, piston)
    load = 100.0 * v["load_force"] / v["cylinder_efficiency"] / drive
    back = v["return_pressure_drop"] * other / drive
    pump = load + back + v["supply_pressure_drop"]
    out = {
        "pump_pressure": pump,
        "valve_setting": pump * v["setting_factor"],
        "cylinder_pressure": load + back,
        "load_pressure": load,
        "back_pressure_share": back,
        "useful_share": 100.0 * v["load_force"] / drive / pump if pump > 0.0 else 0.0,
    }
    if v["available_pressure"] is not None and pump > v["available_pressure"]:
        ctx.warn(
            "pressure_not_enough",
            f"The movement needs {pump:.1f} bar at the pump, more than the {v['available_pressure']:.1f} bar "
            "available. Take a larger bore or lower the losses.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump pressure for a cylinder: load, line losses and relief valve setting",
        version="1.0.0",
        summary=(
            "Pressure the pump must deliver to move a loaded cylinder: load over piston area, pressure loss between "
            "pump and cylinder, and the return line loss that acts on the other side of the piston, with a setting "
            "for the relief valve above it."
        ),
        keywords=(
            "pump pressure",
            "system pressure",
            "working pressure",
            "relief valve setting",
            "unloading valve setting",
            "back pressure",
            "pressure losses",
            "泵压力",
            "系统压力",
            "工作压力",
            "溢流阀设定压力",
            "背压",
            "压力损失",
        ),
        inputs=(
            Param(
                "motion",
                "extend: oil on the piston side. retract: oil on the rod side.",
                kind="choice",
                choices=("extend", "retract"),
            ),
            Param(
                "load_force",
                "Force the load asks for in this movement; 0 for an empty stroke.",
                unit="kN",
                symbol="F",
                hard_min=0.0,
            ),
            BORE,
            Param("rod_diameter", "Diameter of the piston rod.", unit="mm", symbol="d", hard_min=0.0),
            efficiency(
                "cylinder_efficiency",
                "Efficiency of the cylinder, for the friction of its seals.",
                "η",
                required=False,
                default=1.0,
                default_reason="friction left out or already in the load",
            ),
            _drop("supply_pressure_drop", "Pressure loss from the pump to the cylinder: valve, lines, filter.", "Δp_1"),
            _drop(
                "return_pressure_drop",
                "Pressure loss from the cylinder to the tank, with the flow that really returns.",
                "Δp_2",
            ),
            Param(
                "setting_factor",
                "Setting of the relief or unloading valve over the pump pressure.",
                symbol="k",
                required=False,
                default=1.1,
                default_reason="a direct-acting valve starts to open about 10 % below its setting",
                hard_min=1.0,
                soft_max=2.0,
                range_reason="higher settings waste power and load the parts",
            ),
            pressure("available_pressure", "Pressure the pump can deliver.", "p_max", required=False),
        ),
        checks=(
            Check(
                "rod_smaller_than_bore",
                "hard",
                "The rod diameter must be smaller than the bore.",
                lambda v: v["rod_diameter"] < v["bore_diameter"],
                hint="Check that the bore and the rod diameter were not swapped.",
            ),
        ),
        outputs=(
            Output("pump_pressure", "Pressure at the pump outlet.", "bar", "p_P"),
            Output("valve_setting", "Setting of the relief or unloading valve.", "bar", "p_set"),
            Output("cylinder_pressure", "Pressure at the driving side of the cylinder.", "bar", "p_1"),
            Output("useful_share", "Share of the pump pressure that carries the load.", "1", "x_u"),
            Output("load_pressure", "Pressure for the load and the friction.", "bar", "p_L", intermediate=True),
            Output("back_pressure_share", "Pressure to overcome the return loss.", "bar", "p_b", intermediate=True),
        ),
        formulas=(
            "A_1 = π·D²/4, A_2 = π·(D² − d²)/4",
            "extend: p_1 = F/(η·A_1) + Δp_2·A_2/A_1",
            "retract: p_1 = F/(η·A_2) + Δp_2·A_1/A_2",
            "p_P = p_1 + Δp_1",
            "p_set = k·p_P",
            "x_u = F/(A·p_P)",
        ),
        assumptions=("Steady movement; the acceleration force is part of the load force if it matters.",),
        limitations=(
            "The losses change with flow and viscosity: work out the fast empty stroke and the slow loaded one apart.",
            "The setting must stay below the rated pressure of every part of the system.",
        ),
        sources=(ESPOSITO_RELIEF, POWER_MOTION_RELIEF, MECHANICS),
        related=("mechanical/F-8001", "mechanical/F-5003", "mechanical/F-3004", "mechanical/F-4101"),
        formula=_formula,
    )
)
