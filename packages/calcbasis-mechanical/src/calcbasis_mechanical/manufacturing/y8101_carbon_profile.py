"""mechanical/Y-8101 — carbon profile of a carburised case."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GEAR_CARBURIZING, inverse_erfc, scope_error

CALC_ID = "mechanical/Y-8101"


def _formula(v, ctx):
    surface, core = v["surface_carbon"], v["core_carbon"]
    if surface <= core:
        raise scope_error(CALC_ID, "the surface has no more carbon than the core.", "Check the two contents.")
    kelvin = v["temperature"] + 273.15
    coefficient = v["diffusion_constant"] * math.exp(-1000.0 * v["activation_energy"] / (8.314462618 * kelvin))
    length = math.sqrt(coefficient * 3600.0 * v["time"])
    out = {"diffusion_coefficient": coefficient, "diffusion_length": length}
    if v["depth"] is not None:
        out["carbon_at_depth"] = core + (surface - core) * (math.erfc(v["depth"] / (2.0 * length)) if length else 0.0)
    if v["wanted_carbon"] is not None:
        wanted = v["wanted_carbon"]
        if not core < wanted <= surface:
            raise scope_error(CALC_ID, "the carbon wanted is not between core and surface.", "Check wanted_carbon.")
        out["depth_of_carbon"] = 2.0 * length * inverse_erfc((wanted - core) / (surface - core))
    if surface > 1.3:
        ctx.warn("carbide_network", "So much carbon is above the solubility at usual temperatures; carbides form.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Carbon profile of a carburised case",
        version="1.0.0",
        summary="Carbon at a depth and the depth of a given carbon content after carburising at constant temperature and surface carbon, for a part much thicker than the case.",
        keywords=(
            "carburizing",
            "carbon profile",
            "error function",
            "case depth",
            "diffusion coefficient",
            "渗碳",
            "碳浓度分布",
            "渗碳层深",
            "误差函数",
        ),
        inputs=(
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
            Param("temperature", "Carburising temperature.", unit="degC", symbol="T", hard_max=1100.0, hard_min=800.0),
            Param("time", "Time at this temperature.", unit="hour", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth at which the carbon is wanted.", unit="mm", symbol="x", required=False, hard_min=0.0),
            Param(
                "wanted_carbon",
                "Carbon whose depth is wanted.",
                unit="percent",
                symbol="C_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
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
            Output("diffusion_coefficient", "Diffusion coefficient.", "mm**2/s", "D"),
            Output("diffusion_length", "Length √(D·t).", "mm", "l_D"),
            Output("carbon_at_depth", "Carbon at the depth given.", "percent", "C_x"),
            Output("depth_of_carbon", "Depth of the carbon wanted.", "mm", "x_w"),
        ),
        formulas=(
            "D = D_0·exp(−Q/(R·T))",
            "C_x = C_s − (C_s − C_0)·erf(x/(2·√(D·t)))",
        ),
        assumptions=(
            "The surface has the carbon of the atmosphere from the start.",
            "The diffusion coefficient does not depend on the carbon; alloy elements are not counted.",
            "The part is thicker than about five diffusion lengths.",
        ),
        limitations=(
            "At short times the transfer from the gas to the surface limits the uptake and the case is thinner.",
            "Edges take up more carbon, narrow roots less.",
        ),
        sources=(GEAR_CARBURIZING,),
        related=(
            "mechanical/Y-8102",
            "mechanical/Y-8103",
            "mechanical/M-4207",
            "mechanical/M-1404",
        ),
        formula=_formula,
    )
)
