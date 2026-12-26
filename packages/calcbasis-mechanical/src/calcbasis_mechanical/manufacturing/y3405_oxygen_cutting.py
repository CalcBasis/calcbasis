"""mechanical/Y-3405 — flame cutting: oxygen and gas for a cut."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BURNING

CALC_ID = "mechanical/Y-3405"


IRON = 55.845  # g/mol
MOLE = 22.414  # litres of gas at 0 degC and 1.013 bar


def _formula(v, ctx):
    iron = v["density"] * v["thickness"] * v["kerf"] * v["cutting_speed"] * 1.0e-6  # g/min
    burnt = iron * v["burnt_share"] / IRON * (0.5 + v["magnetite_share"] / 6.0) * MOLE
    time = 1000.0 * v["cut_length"] / v["cutting_speed"]
    out = {
        "oxygen_needed": burnt,
        "oxygen_per_metre": 1000.0 * burnt / v["cutting_speed"],
        "time": time,
        "iron_removed": iron * time / 1000.0,
        "fuel_total": v["fuel_flow"] * time / 1000.0,
    }
    if v["oxygen_flow"] is not None:
        out["oxygen_used_share"] = 100.0 * burnt / v["oxygen_flow"]
        out["oxygen_total"] = (v["oxygen_flow"] + v["preheat_oxygen"]) * time / 1000.0
        if burnt > v["oxygen_flow"] * (1.0 + 1e-9):
            ctx.warn(
                "too_little_oxygen",
                "The nozzle gives less oxygen than the iron takes: cut slower or take a larger nozzle.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flame cutting: oxygen and gas for a cut",
        version="1.0.0",
        summary="Oxygen that a flame cut in steel needs for burning the iron in the kerf, the oxygen and fuel gas for a cut of given length, and the share of the oxygen that is used.",
        keywords=(
            "flame cutting",
            "oxy-fuel cutting",
            "cutting oxygen",
            "gas consumption",
            "火焰切割",
            "气割",
            "氧气用量",
            "燃气用量",
            "割缝",
        ),
        inputs=(
            Param("thickness", "Thickness of the plate.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("kerf", "Width of the kerf.", unit="mm", symbol="w", hard_min=0.0, hard_min_exclusive=True),
            Param("cutting_speed", "Cutting speed.", unit="mm/min", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param("cut_length", "Length of the cut.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "burnt_share",
                "Share of the iron in the kerf that burns; the rest is blown out as metal.",
                symbol="s",
                required=False,
                default=1.0,
                default_reason="all of it, the upper limit",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "magnetite_share",
                "Share of the burnt iron that ends as Fe₃O₄; the rest is FeO.",
                symbol="m",
                required=False,
                default=0.0,
                default_reason="FeO only, the lower limit of the oxygen",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "oxygen_flow",
                "Flow of cutting oxygen of the nozzle, at 0 °C and 1.013 bar.",
                unit="L/min",
                symbol="Q_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "preheat_oxygen",
                "Flow of heating oxygen.",
                unit="L/min",
                symbol="Q_h",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "fuel_flow",
                "Flow of fuel gas.",
                unit="L/min",
                symbol="Q_g",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "density",
                "Density of the steel.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("oxygen_needed", "Oxygen that the iron takes up, at 0 °C and 1.013 bar.", "L/min", "Q_n"),
            Output("oxygen_per_metre", "The same per metre of cut.", "L/m", "V_n"),
            Output("time", "Cutting time without piercing.", "min", "t_c"),
            Output("iron_removed", "Mass of iron out of the kerf.", "kg", "m_k"),
            Output("oxygen_used_share", "Share of the cutting oxygen that burns iron.", "percent", "u_o"),
            Output("oxygen_total", "Cutting and heating oxygen for the cut.", "m**3", "V_o"),
            Output("fuel_total", "Fuel gas for the cut.", "m**3", "V_g"),
        ),
        formulas=(
            "ṁ = ρ·t·w·v",
            "Q_n = ṁ·s·(1/2 + m/6)/M_Fe·V_m",
            "V_o = (Q_o + Q_h)·L/v",
        ),
        assumptions=("Iron burns to FeO or Fe₃O₄, and other elements of the steel are left out.",),
        limitations=(
            "This gives no cutting speed: take speed and nozzle from the table of the torch maker.",
            "Oxygen that passes the kerf unused is often more than half; the share comes from the flow of the nozzle.",
        ),
        sources=(BURNING,),
        related=(
            "mechanical/Y-3403",
            "mechanical/Y-3406",
            "mechanical/Y-3407",
        ),
        formula=_formula,
    )
)
