"""mechanical/Y-8102 — effective case depth and carburising time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GEAR_CARBURIZING, diffusion_time, inverse_erfc, need, one_of, scope_error

CALC_ID = "mechanical/Y-8102"


def _formula(v, ctx):
    surface, core, limit = v["surface_carbon"], v["core_carbon"], v["limit_carbon"]
    if not core < limit < surface:
        raise scope_error(CALC_ID, "limit_carbon must lie between core and surface.", "Without this there is no case.")
    energy = 1000.0 * v["activation_energy"]
    kelvin = v["temperature"] + 273.15
    coefficient = v["diffusion_constant"] * math.exp(-energy / (8.314462618 * kelvin))
    factor = 2.0 * math.sqrt(3600.0 * coefficient) * inverse_erfc((limit - core) / (surface - core))
    ratio, extra = 1.0, 0.0
    if v["hold_time"] > 0.0:
        need(CALC_ID, v, ("hold_temperature",), "a hold before the quench")
        if v["hold_temperature"] > v["temperature"]:
            raise scope_error(CALC_ID, "the hold is hotter than the carburising.", "Exchange the temperatures.")
        ratio = diffusion_time(energy, v["hold_temperature"], v["hold_temperature"], v["temperature"])
        extra = ratio * v["hold_time"]
    if one_of(CALC_ID, v, ("case_depth", "carburizing_time")) == "case_depth":
        depth = v["case_depth"]
        time = (depth / factor) ** 2 - extra
        if time < 0.0:
            raise scope_error(CALC_ID, "the hold alone already gives more depth.", "Shorten the hold.")
    else:
        time = v["carburizing_time"]
        depth = factor * math.sqrt(time + extra)
    return {
        "depth": depth,
        "time": time,
        "depth_factor": factor,
        "hold_ratio": ratio,
        "total_time": time + v["hold_time"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective case depth and carburising time",
        version="1.0.0",
        summary="Carburising time for an effective case depth, or the depth after a time, from the factor k in x = k·√t, with the diffusion during the hold before the quench.",
        keywords=(
            "effective case depth",
            "carburizing time",
            "case depth factor",
            "Harris",
            "gas carburizing",
            "有效硬化层深",
            "渗碳时间",
            "层深系数",
            "渗碳工艺",
        ),
        inputs=(
            Param(
                "case_depth",
                "Effective case depth wanted.",
                unit="mm",
                symbol="x_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "carburizing_time",
                "Time at the carburising temperature, to get the depth.",
                unit="hour",
                symbol="t_c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "surface_carbon",
                "Carbon at the surface (carbon potential).",
                unit="percent",
                symbol="C_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param("core_carbon", "Carbon of the steel.", unit="percent", symbol="C_0", hard_min=0.0, hard_max=2.0),
            Param(
                "limit_carbon",
                "Carbon at which the hardness reaches the limit, 50 HRC.",
                unit="percent",
                symbol="C_l",
                required=False,
                default=0.35,
                default_reason="cited article, SAE 4320; 0.33 for SAE 9310",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param("temperature", "Carburising temperature.", unit="degC", symbol="T", hard_max=1100.0, hard_min=800.0),
            Param(
                "hold_temperature",
                "Temperature before the quench.",
                unit="degC",
                symbol="T_h",
                required=False,
                hard_max=1100.0,
                hard_min=780.0,
            ),
            Param(
                "hold_time",
                "Time at this temperature.",
                unit="hour",
                symbol="t_h",
                required=False,
                default=0.0,
                default_reason="quenched directly",
                hard_min=0.0,
            ),
            Param(
                "diffusion_constant",
                "Factor D₀ of the diffusion coefficient of carbon in austenite.",
                unit="mm**2/s",
                symbol="D_0",
                required=False,
                default=16.2,
                default_reason="cited article, for 800 to 1000 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "activation_energy",
                "Activation energy of the diffusion.",
                unit="kJ/mol",
                symbol="Q",
                required=False,
                default=137.8,
                default_reason="cited article",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("depth", "Effective case depth.", "mm", "x"),
            Output("time", "Time at the carburising temperature.", "hour", "t"),
            Output("depth_factor", "Factor k.", "mm/hour**0.5", "k_c"),
            Output("hold_ratio", "Diffusion coefficient in the hold over that in carburising.", "1", "a"),
            Output("total_time", "Time at both temperatures.", "hour", "t_g"),
        ),
        formulas=(
            "x = k_c·√(t + a·t_h)",
            "k_c = 2·√D·z, erfc(z) = (C_l − C_0)/(C_s − C_0)",
            "a = exp(−Q/R·(1/T_h − 1/T))",
        ),
        assumptions=(
            "One carbon potential during the whole cycle, also in the hold.",
            "The hardness limit is reached at one carbon content after the quench.",
        ),
        limitations=(
            "The article reports less than 5 % error against furnace data for depths of about 0.6 to 7.6 mm.",
            "The hardness at the limit also needs enough hardenability and a fast quench.",
            "Grinding stock must be added to the depth.",
        ),
        sources=(GEAR_CARBURIZING,),
        related=(
            "mechanical/Y-8101",
            "mechanical/Y-8103",
            "mechanical/Y-8106",
            "mechanical/M-4207",
            "mechanical/M-1404",
        ),
        formula=_formula,
    )
)
