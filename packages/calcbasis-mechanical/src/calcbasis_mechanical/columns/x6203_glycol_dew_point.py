"""mechanical/X-6203 — dew point over triethylene glycol."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import bisect, one_of, own, scope_error
from ._water import GLYCOL_MASS, WATER_MASS, vapor_pressure, water_fraction

CALC_ID = "mechanical/X-6203"


DEW = own(
    "Equal activity of water in glycol and at the dew point",
    "The partial pressure over the solution equals the vapour pressure at the dew point.",
)
TEG = Source(
    title="Correlations for the equilibrium water dew point of natural gas over triethylene glycol",
    publisher="International Journal of Engineering Research and Applications 4 (2014) 4",
    year=2014,
    license_status="method_cited",
    url="https://www.ijera.com/papers/Vol4_issue4/Version%201/Q044114119.pdf",
    note="Equilibrium dew points of its example, used for the activity coefficients, and the usual approach.",
)


def _formula(v, ctx):
    t, gamma = v["temperature"], v["activity_coefficient"]
    if one_of(CALC_ID, v, "glycol_fraction", "wanted_dew_point") == "glycol_fraction":
        lean = v["glycol_fraction"]
        x = water_fraction(lean)
    else:
        goal = v["wanted_dew_point"] - v["approach"]
        if goal < -40.0:
            raise scope_error(CALC_ID, "dew points below −40 °C are not covered.", "Use a molecular sieve.")
        x = vapor_pressure(goal) / (gamma * vapor_pressure(t))
        if x >= 1.0:
            raise scope_error(CALC_ID, "the gas has this dew point without glycol.", "Check the dew point.")
        water, glycol = x * WATER_MASS, (1.0 - x) * GLYCOL_MASS
        lean = glycol / (glycol + water)
        if lean < 0.9:
            ctx.warn("weak_glycol", "Below 90 % glycol the activity coefficient of strong solutions does not hold.")
    pressure = gamma * x * vapor_pressure(t)
    if pressure < vapor_pressure(-40.0) * (1.0 - 1e-9):
        raise scope_error(CALC_ID, "dew points below −40 °C are not covered.", "Use a molecular sieve.")
    dew = bisect(lambda z: vapor_pressure(z) - pressure, -41.0, 200.0, 80)
    if lean > 0.989:
        ctx.warn("deep_regeneration", "Above about 98.9 % the still needs stripping gas, vacuum or a solvent.")
    return {
        "glycol_fraction_used": lean,
        "water_fraction": x,
        "equilibrium_dew_point": dew,
        "real_dew_point": dew + v["approach"],
        "depression": t - dew - v["approach"],
        "water_pressure": pressure,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Triethylene glycol: strength and equilibrium water dew point",
        version="1.0.0",
        summary=(
            "Water dew point that a gas can reach over lean triethylene glycol at the temperature of the "
            "contactor, or the strength of glycol that a dew point needs, from the activity of the water in the "
            "glycol."
        ),
        keywords=(
            "TEG concentration dew point",
            "triethylene glycol equilibrium",
            "lean glycol purity",
            "dew point depression",
            "gas dehydration glycol strength",
            "三甘醇浓度",
            "三甘醇露点",
            "贫甘醇浓度",
            "露点降",
            "甘醇脱水",
        ),
        inputs=(
            Param(
                "temperature",
                "Temperature at the top of the contactor.",
                unit="degC",
                symbol="t_C",
                hard_min=0.0,
                hard_max=80.0,
            ),
            Param(
                "activity_coefficient",
                "Activity coefficient of water in the glycol. The published equilibrium at 38 °C gives 0.54 at 99 % and 0.59 at 98 % glycol.",
                symbol="γ",
                hard_min=0.05,
                hard_max=3.0,
            ),
            Param(
                "glycol_fraction",
                "Mass fraction of glycol in the lean solution, instead of a wanted dew point.",
                symbol="w",
                hard_min=0.9,
                hard_max=0.99999,
                required=False,
            ),
            Param(
                "wanted_dew_point",
                "Dew point that the dried gas must have, instead of a strength.",
                unit="degC",
                symbol="t_w",
                hard_min=-60.0,
                hard_max=80.0,
                required=False,
            ),
            Param(
                "approach",
                "Real dew point above the one in equilibrium.",
                unit="delta_degC",
                symbol="Δt",
                default=6.0,
                default_reason="6 to 11 K in well-run units (source)",
                hard_min=0.0,
                hard_max=50.0,
            ),
        ),
        outputs=(
            Output("glycol_fraction_used", "Mass fraction of glycol in the lean solution.", "1", "w_u"),
            Output("water_fraction", "Mole fraction of water in the solution.", "1", "x_W"),
            Output("equilibrium_dew_point", "Dew point in equilibrium with the solution.", "degC", "t_e"),
            Output("real_dew_point", "Dew point of the dried gas.", "degC", "t_r"),
            Output("depression", "Temperature of the contactor less the real dew point.", "delta_degC", "Δt_d"),
            Output("water_pressure", "Partial pressure of water over the solution.", "kPa", "p_W"),
        ),
        formulas=(
            "x_W = [(1 − w)/18.015]/[(1 − w)/18.015 + w/150.17]",
            "p_W = γ·x_W·p_s(t_C)",
            "p_s(t_e) = p_W",
            "t_r = t_e + Δt, Δt_d = t_C − t_r",
            "from a dew point: x_W = p_s(t_w − Δt)/[γ·p_s(t_C)]",
            "p_s as in mechanical/X-6201",
        ),
        assumptions=(
            "The pressure of the gas cancels: it acts on the water over glycol and over water alike.",
            "Below 0 °C the dew point is that over supercooled water, as in the usual charts for glycol.",
        ),
        limitations=(
            (
                "The activity coefficient decides the result: 10 % of it move the dew point by about 1.3 K. Take it "
                "from measured data for your strength."
            ),
            "Dew points below −40 °C are not covered.",
            "Ice or hydrate form at a higher temperature than this dew point.",
        ),
        sources=(
            DEW,
            TEG,
        ),
        related=(
            "mechanical/X-6201",
            "mechanical/X-6204",
            "mechanical/X-6205",
            "mechanical/X-6207",
        ),
        formula=_formula,
    )
)
