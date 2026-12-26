"""mechanical/Y-2208 — coolant flow and pressure for deep hole drilling."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import COOLANT

CALC_ID = "mechanical/Y-2208"


def _formula(v, ctx):
    bore = v["duct_diameter"] / 1000.0
    flow = v["flute_area"] * 1.0e-6 * v["chip_speed"]
    speed = flow / (v["duct_count"] * math.pi / 4.0 * bore**2)
    reynolds = speed * bore / (v["viscosity"] * 1.0e-6)
    friction = max(64.0 / reynolds, 0.3164 / reynolds**0.25)
    pressure = (friction * v["duct_length"] / v["duct_diameter"] + v["loss_factor"]) * v["density"] * speed**2 / 2.0
    out = {
        "flow": flow * 60000.0,
        "duct_speed": speed,
        "reynolds": reynolds,
        "friction_factor": friction,
        "pressure": pressure / 1.0e5,
        "pump_power": pressure * flow / 1000.0,
    }
    if v["cutting_power"] is not None:
        out["temperature_rise"] = v["cutting_power"] * 1000.0 / (v["density"] * v["heat_capacity"] * flow)
        if out["temperature_rise"] > 15.0:
            ctx.warn("coolant_hot", "The coolant warms by more than 15 K on its way: raise the flow.")
    if v["removal_rate"] is not None:
        out["chip_share"] = v["removal_rate"] / 60.0e6 * v["chip_bulk_factor"] / flow
        if out["chip_share"] > 1.0:
            ctx.warn("chips_pack", "The loose chips take more room than the coolant: they will pack in the flute.")
    if reynolds > 1.0e5:
        ctx.warn("above_blasius", "Above a Reynolds number of 100 000 the friction factor comes out somewhat low.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Coolant flow and pressure for deep hole drilling",
        version="1.0.0",
        summary="Coolant flow that carries the chips out of a deep hole, the pump pressure for the duct of the drill, the pump power and the warming of the coolant.",
        keywords=(
            "gun drill",
            "deep hole drilling",
            "coolant pressure",
            "coolant flow",
            "through tool coolant",
            "深孔钻",
            "枪钻",
            "冷却液压力",
            "冷却液流量",
            "内冷",
        ),
        inputs=(
            Param(
                "flute_area",
                "Free section through which coolant and chips leave the hole.",
                unit="mm**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chip_speed",
                "Speed of the coolant that carries the chips out, from trials or the maker of the drill.",
                unit="m/s",
                symbol="v_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "duct_diameter",
                "Diameter of a coolant duct in the drill.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "duct_count",
                "Number of ducts.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one duct",
                hard_min=1.0,
                whole=True,
            ),
            Param("duct_length", "Length of the duct.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "density",
                "Density of the coolant.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=870.0,
                default_reason="typical deep hole oil",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "viscosity",
                "Kinematic viscosity of the coolant at its working temperature.",
                unit="mm**2/s",
                symbol="ν",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loss_factor",
                "Loss at entry, exit and turns, in velocity heads of the duct.",
                symbol="ζ",
                required=False,
                default=1.5,
                default_reason="0.5 at the entry and 1 at the exit",
                hard_min=0.0,
            ),
            Param(
                "cutting_power",
                "Power of the cut that heats the coolant.",
                unit="kW",
                symbol="P_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_capacity",
                "Specific heat capacity of the coolant.",
                unit="J/(kg*K)",
                symbol="c",
                required=False,
                default=1900.0,
                default_reason="mineral oil",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "removal_rate",
                "Metal removal rate.",
                unit="cm**3/min",
                symbol="Q_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chip_bulk_factor",
                "Volume of loose chips over the volume of solid metal.",
                symbol="K_c",
                required=False,
                default=10.0,
                default_reason="short chips; long chips take more",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("flow", "Coolant flow.", "L/min", "Q"),
            Output("duct_speed", "Speed in the duct.", "m/s", "v"),
            Output("reynolds", "Reynolds number in the duct.", "1", "Re", intermediate=True),
            Output("friction_factor", "Friction factor of the duct.", "1", "λ", intermediate=True),
            Output("pressure", "Pressure drop of the duct.", "bar", "p"),
            Output("pump_power", "Hydraulic power.", "kW", "P_h"),
            Output("temperature_rise", "Mean warming of the coolant by the cut.", "delta_degC", "ΔT"),
            Output("chip_share", "Bulk volume of the chips over the coolant volume.", "1", "x"),
        ),
        formulas=(
            "Q = A_f·v_f",
            "v = 4·Q/(n·π·d²), Re = v·d/ν",
            "λ = max(64/Re, 0.3164/Re^0.25)",
            "p = (λ·L/d + ζ)·ρ·v²/2",
            "ΔT = P_c/(ρ·c·Q)",
        ),
        assumptions=(
            "The ducts are smooth and round, and all of the coolant leaves through the flute.",
            "All of the heat of the cut goes into the coolant, which is on the safe side.",
        ),
        limitations=(
            "The pressure drop of the flute, the holder and the hoses comes on top.",
            "No table of chip speeds is included: the need depends on the drill, the material and the shape of the chips.",
        ),
        sources=(COOLANT,),
        related=(
            "mechanical/Y-2205",
            "mechanical/Y-2206",
            "mechanical/Y-2207",
            "mechanical/Y-4302",
        ),
        formula=_formula,
    )
)
