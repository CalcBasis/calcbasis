"""mechanical/Y-7102 — longest fill time of a thin wall."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import WALL_HEAT, scope_error

CALC_ID = "mechanical/Y-7102"


def _formula(v, ctx):
    hot, stop, mould = v["metal_temperature"], v["stop_temperature"], v["mould_temperature"]
    if not mould < stop <= hot:
        raise scope_error(CALC_ID, "the temperatures do not fall from metal to mould.", "Need T_m ≥ T_f > T_d.")
    face = v["density"] * v["wall"] / 1000.0 / (2.0 * v["heat_transfer"])
    first = face * v["specific_heat"] * math.log((hot - mould) / (stop - mould))
    limit = first + face * v["solid_share"] * 1000.0 * v["latent_heat"] / (stop - mould)
    if limit <= 0.0:
        raise scope_error(CALC_ID, "the metal freezes at once.", "It needs superheat or a share that may freeze.")
    out = {"superheat_time": first, "fill_limit": limit}
    if v["flow_length"] is not None:
        out["least_speed"] = v["flow_length"] / 1000.0 / limit
        if v["flow_speed"] is not None and v["flow_speed"] < out["least_speed"] * (1.0 - 1e-9):
            ctx.warn(
                "does_not_fill", "The metal stops before the end: fill faster, or raise mould or metal temperature."
            )
    if v["flow_speed"] is not None:
        out["reach"] = 1000.0 * v["flow_speed"] * limit
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Longest fill time of a thin wall",
        version="1.0.0",
        summary="Time until the metal in a thin wall has lost its superheat and a given share of its heat of fusion to both faces of the mould, the distance it runs in that time, and the least speed for a given flow length.",
        keywords=(
            "fill time",
            "thin wall casting",
            "die casting",
            "misrun",
            "cold shut",
            "充型时间",
            "薄壁铸件",
            "浇不足",
            "冷隔",
            "流动长度",
        ),
        inputs=(
            Param("wall", "Thickness of the wall.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "heat_transfer",
                "Heat transfer coefficient between metal and mould.",
                unit="W/(m**2*K)",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "metal_temperature",
                "Temperature of the metal at the gate.",
                unit="degC",
                symbol="T_m",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "stop_temperature",
                "Temperature at which the metal starts to freeze.",
                unit="degC",
                symbol="T_f",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "mould_temperature",
                "Temperature of the mould face.",
                unit="degC",
                symbol="T_d",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "density", "Density of the metal.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "specific_heat",
                "Specific heat of the metal.",
                unit="J/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("latent_heat", "Heat of fusion.", unit="kJ/kg", symbol="L_h", hard_min=0.0),
            Param(
                "solid_share",
                "Share that may freeze before the flow stops.",
                symbol="f_s",
                required=False,
                default=0.0,
                default_reason="none, on the safe side",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "flow_length",
                "Length that the metal must run.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_speed",
                "Speed of the metal in the wall.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("superheat_time", "Time to lose the superheat.", "s", "t_1"),
            Output("fill_limit", "Longest fill time.", "s", "t_x"),
            Output("least_speed", "Least speed for the flow length.", "m/s", "v_x"),
            Output("reach", "Distance at the speed given.", "mm", "l_x"),
        ),
        formulas=(
            "t_1 = ρ·s·c/(2·α)·ln((T_m − T_d)/(T_f − T_d))",
            "t_x = t_1 + ρ·s·f_s·L_h/(2·α·(T_f − T_d))",
            "v_x = l/t_x, l_x = v·t_x",
        ),
        assumptions=(
            "The temperature is even through the thin wall, and both faces take heat.",
            "Mould temperature and heat transfer stay the same during filling.",
        ),
        limitations=(
            "The heat transfer coefficient decides the result, and it varies by a factor of ten between a coated sand mould and a die under pressure: fit it to a part that just fills.",
            "Thick walls cool from the outside and stay liquid longer than shown.",
        ),
        sources=(WALL_HEAT,),
        related=(
            "mechanical/Y-7101",
            "mechanical/Y-7011",
            "mechanical/Y-7105",
        ),
        formula=_formula,
    )
)
