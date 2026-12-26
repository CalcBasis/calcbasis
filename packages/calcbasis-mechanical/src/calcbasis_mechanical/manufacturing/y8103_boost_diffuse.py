"""mechanical/Y-8103 — boost and diffuse carburising."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GEAR_CARBURIZING, STEP_DIFFUSION, bisect, inverse_erfc, scope_error

CALC_ID = "mechanical/Y-8103"


def _formula(v, ctx):
    first, second, core, limit = v["boost_carbon"], v["diffuse_carbon"], v["core_carbon"], v["limit_carbon"]
    if not core < limit < min(first, second):
        raise scope_error(CALC_ID, "limit_carbon must lie between the core and both potentials.", "Check the contents.")
    if second > first:
        raise scope_error(CALC_ID, "the diffuse step has more carbon than the boost step.", "Exchange the two steps.")

    def work(celsius: float, hours: float) -> float:
        rate = math.exp(-1000.0 * v["activation_energy"] / (8.314462618 * (celsius + 273.15)))
        return v["diffusion_constant"] * rate * 3600.0 * hours

    boost = work(v["boost_temperature"], v["boost_time"])
    cooler = v["boost_temperature"] if v["diffuse_temperature"] is None else v["diffuse_temperature"]
    diffuse = work(cooler, v["diffuse_time"])
    long, short = 2.0 * math.sqrt(boost + diffuse), 2.0 * math.sqrt(diffuse)
    if not short > 0.0:
        raise scope_error(CALC_ID, "nothing diffuses with these data.", "Check the activation energy.")

    def carbon(x: float) -> float:
        return core + (first - core) * math.erfc(x / long) + (second - first) * math.erfc(x / short)

    # slope zero: (C1 - C2)/short·exp(-(x/short)²) = (C1 - C0)/long·exp(-(x/long)²)
    peak = 0.0
    lead = (first - second) * long / ((first - core) * short)
    if lead > 1.0:
        peak = math.sqrt(math.log(lead) / (1.0 / short**2 - 1.0 / long**2))
    return {
        "effective_depth": bisect(lambda x: limit - carbon(x), peak, 6.0 * long),
        "carbon_at_depth": carbon(v["depth"]),
        "highest_carbon": carbon(peak),
        "highest_depth": peak,
        "boost_depth": 2.0 * math.sqrt(boost) * inverse_erfc((limit - core) / (first - core)),
        "time_ratio": v["boost_time"] / v["diffuse_time"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Boost and diffuse carburising",
        version="1.0.0",
        summary="Carbon profile after a boost step with high and a diffuse step with lower carbon potential, each with its own temperature: carbon at a depth, the highest carbon and the effective case depth.",
        keywords=(
            "boost diffuse",
            "two stage carburizing",
            "carbon potential",
            "carbon profile",
            "强渗",
            "扩散段",
            "两段渗碳",
            "碳势",
        ),
        inputs=(
            Param(
                "boost_carbon",
                "Carbon at the surface in the boost step.",
                unit="percent",
                symbol="C_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "diffuse_carbon",
                "Carbon at the surface in the diffuse step.",
                unit="percent",
                symbol="C_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param("core_carbon", "Carbon of the steel.", unit="percent", symbol="C_0", hard_min=0.0, hard_max=2.0),
            Param(
                "limit_carbon",
                "Carbon that marks the effective depth.",
                unit="percent",
                symbol="C_l",
                required=False,
                default=0.35,
                default_reason="cited article, 50 HRC in SAE 4320",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "boost_time",
                "Time of the boost step.",
                unit="hour",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diffuse_time",
                "Time of the diffuse step.",
                unit="hour",
                symbol="t_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "boost_temperature",
                "Temperature of the boost step.",
                unit="degC",
                symbol="T_1",
                hard_max=1100.0,
                hard_min=800.0,
            ),
            Param(
                "diffuse_temperature",
                "Temperature of the diffuse step; the same if left out.",
                unit="degC",
                symbol="T_2",
                required=False,
                hard_max=1100.0,
                hard_min=780.0,
            ),
            Param(
                "depth",
                "Depth at which the carbon is wanted, such as the grinding stock.",
                unit="mm",
                symbol="x",
                required=False,
                default=0.0,
                default_reason="surface",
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
            Output("effective_depth", "Depth with the limit carbon.", "mm", "x_e"),
            Output("carbon_at_depth", "Carbon at the depth given.", "percent", "C_x"),
            Output("highest_carbon", "Highest carbon in the case.", "percent", "C_m"),
            Output("highest_depth", "Depth of the highest carbon.", "mm", "x_m"),
            Output("boost_depth", "Effective depth after the boost step.", "mm", "x_b"),
            Output("time_ratio", "Boost time over diffuse time.", "1", "r_t"),
        ),
        formulas=(
            "C = C_0 + (C_1 − C_0)·erfc(x/(2·√(w_1 + w_2))) + (C_2 − C_1)·erfc(x/(2·√w_2))",
            "w_i = D(T_i)·t_i, D = D_0·exp(−Q/(R·T))",
        ),
        assumptions=(
            "The surface takes the new carbon at once when the potential changes.",
            "The diffusion coefficient does not depend on the carbon.",
            "The part is much thicker than the case.",
        ),
        limitations=(
            "When the potential is lowered the gas needs time to follow; a real surface lags.",
            "The article advises a boost time of 3 to 5 times the diffuse time for a flat profile; this is experience, not a result.",
        ),
        sources=(
            STEP_DIFFUSION,
            GEAR_CARBURIZING,
        ),
        related=(
            "mechanical/Y-8101",
            "mechanical/Y-8102",
            "mechanical/Y-8106",
        ),
        formula=_formula,
    )
)
