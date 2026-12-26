"""mechanical/X-3002 — tray column diameter with all corrections."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._billet import HANDBOOK
from ._common import positive, scope_error, value_error

CALC_ID = "mechanical/X-3002"


def _formula(v, ctx):
    gas, liquid = v["vapor_density"], v["liquid_density"]
    if liquid <= gas:
        raise value_error(CALC_ID, "the liquid must be heavier than the vapour.", "Exchange the densities.")
    flow = v["liquid_flow"] / v["vapor_flow"] * math.sqrt(gas / liquid)
    holes = v["hole_share"]
    if holes < 0.06:
        raise scope_error(CALC_ID, "there is no factor for a hole area below 0.06.", "Give the tray more holes.")
    part = 1.0 if holes >= 0.1 else 5.0 * holes + 0.5
    tension = (v["surface_tension"] / 20.0) ** 0.2
    capacity = tension * v["foaming_factor"] * part * v["capacity_factor"]
    flood = capacity * math.sqrt((liquid - gas) / gas)
    down = v["downcomer_share"]
    if down is None:
        down = min(max(0.1 + (flow - 0.1) / 9.0, 0.1), 0.2)
    load = 4.0 * v["vapor_flow"] / 3600.0 / (flood * math.pi * (1.0 - down) * gas)
    out = {
        "flow_parameter": flow,
        "tension_factor": tension,
        "hole_factor": part,
        "capacity": capacity,
        "flooding_velocity": flood,
        "downcomer_share_used": down,
        "diameter": 1000.0 * math.sqrt(load / v["flooding_share"]),
    }
    if v["column_diameter"] is not None:
        out["flooding_approach"] = load / (v["column_diameter"] / 1000.0) ** 2
        if out["flooding_approach"] >= 1.0:
            ctx.warn("flooded", "The column floods at this diameter.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tray column diameter with downcomer area, foaming and hole area (Fair)",
        version="1.0.0",
        summary=(
            "Diameter of a sieve tray column from the flooding velocity, with the capacity factor corrected for "
            "surface tension, foaming and small hole area, and the downcomer area that belongs to the flow "
            "parameter."
        ),
        keywords=(
            "tray column diameter foaming",
            "downcomer area ratio flow parameter",
            "hole area factor flooding",
            "foaming factor tray",
            "Fair flooding corrections",
            "system factor",
            "塔径 起泡",
            "降液管面积比",
            "开孔率 修正",
            "起泡因子",
            "液泛气速 修正",
        ),
        inputs=(
            positive("vapor_flow", "Vapour flow.", "kg/h", "m_V"),
            positive("liquid_flow", "Liquid flow.", "kg/h", "m_L"),
            positive("vapor_density", "Density of the vapour.", "kg/m**3", "ρ_V"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
            positive(
                "capacity_factor",
                "Capacity factor read from the chart of Fair for the tray spacing and the flow parameter.",
                "m/s",
                "C_F",
                hard_max=1.0,
            ),
            positive(
                "surface_tension",
                "Surface tension of the liquid.",
                "mN/m",
                "σ",
                default=20.0,
                default_reason="the value the chart is drawn for",
            ),
            Param(
                "foaming_factor",
                "Foaming factor: 1 for liquids that do not foam, less for those that do.",
                symbol="F_F",
                default=1.0,
                default_reason="no foam",
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "hole_share",
                "Hole area over active area.",
                symbol="r_h",
                default=0.1,
                default_reason="no correction from 0.1 on",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "flooding_share",
                "Vapour velocity over the flooding velocity.",
                symbol="f",
                default=0.8,
                default_reason="usual value of the source",
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "downcomer_share",
                "Downcomer area over column area; without it the value for the flow parameter is taken.",
                symbol="r_d",
                hard_min=0.0,
                hard_max=0.5,
                required=False,
            ),
            positive("column_diameter", "Inside diameter of a column to check.", "mm", "D_c", required=False),
        ),
        outputs=(
            Output("flow_parameter", "Flow parameter, to read the chart.", "1", "F_LV"),
            Output("tension_factor", "Factor for the surface tension.", "1", "F_ST"),
            Output("hole_factor", "Factor for the hole area.", "1", "F_HA"),
            Output("capacity", "Corrected capacity factor.", "m/s", "C"),
            Output("flooding_velocity", "Vapour velocity at flooding.", "m/s", "u_F"),
            Output("downcomer_share_used", "Downcomer area over column area.", "1", "r_u"),
            Output("diameter", "Least inside diameter.", "mm", "D"),
            Output("flooding_approach", "Velocity in the given column over the flooding velocity.", "1", "f_c"),
        ),
        formulas=(
            "F_LV = (m_L/m_V)·√(ρ_V/ρ_L)",
            "r_u = 0.1 up to F_LV = 0.1, 0.1 + (F_LV − 0.1)/9 up to 1, 0.2 above",
            "F_ST = (σ/20)^0.2, σ in mN/m",
            "F_HA = 1 from r_h = 0.1 on, 5·r_h + 0.5 from 0.06 to 0.1",
            "C = F_ST·F_F·F_HA·C_F",
            "u_F = C·√[(ρ_L − ρ_V)/ρ_V]",
            "D = √{4·m_V/[f·u_F·π·(1 − r_u)·ρ_V]}",
            "f_c = 4·m_V/[u_F·π·(1 − r_u)·ρ_V·D_c²]",
        ),
        assumptions=(
            "Trays with crossflow and one downcomer per tray.",
            "The velocity refers to the column area less one downcomer.",
        ),
        limitations=(
            "The capacity factor must be read from the chart for the tray spacing.",
            "Below 0.06 of hole area the source gives no factor, and no result is returned.",
            "Check the top and the bottom of the column; mechanical/X-3004 compares them.",
        ),
        sources=(HANDBOOK,),
        related=(
            "mechanical/S-4001",
            "mechanical/X-3004",
            "mechanical/X-3301",
            "mechanical/X-3302",
        ),
        formula=_formula,
    )
)
