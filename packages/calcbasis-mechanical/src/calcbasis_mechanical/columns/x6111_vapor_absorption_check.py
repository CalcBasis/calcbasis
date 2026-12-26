"""mechanical/X-6111 — can an organic vapour be absorbed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-6111"


CHECK = own(
    "Balance and ideal stages of a dilute absorber",
    "Least liquid from the liquid in equilibrium with the raw gas; stages by the equation known by the name of Kremser.",
)


def _formula(v, ctx):
    gas, y1, slope, x0 = v["gas_flow"], v["vapor_fraction"], v["equilibrium_slope"], v["inlet_fraction"]
    y2 = y1 * (1.0 - v["removal"])
    if slope * x0 >= y2:
        raise scope_error(
            CALC_ID, "the fresh liquid holds too much of the vapour for this removal.", "Regenerate it further."
        )
    moved = gas * (y1 - y2)
    least = moved / (y1 / slope - x0)
    liquid = v["liquid_margin"] * least
    rich = x0 + moved / liquid
    if rich > 0.1:
        ctx.warn("rich_liquid", "More than 10 mol% in the rich liquid: the straight equilibrium line is doubtful.")
    factor = liquid / (slope * gas)
    ratio = (y1 - slope * x0) / (y2 - slope * x0)
    if abs(factor - 1.0) < 1e-6:
        stages = ratio - 1.0
    else:
        stages = math.log(ratio * (1.0 - 1.0 / factor) + 1.0 / factor) / math.log(factor)
    volume = liquid * v["liquid_molar_mass"] / v["liquid_density"]
    out = {
        "least_liquid": least,
        "liquid_flow": liquid,
        "liquid_volume": volume,
        "liquid_ratio": 1000.0 * volume / (22.414 * gas),
        "absorption_factor": factor,
        "ideal_stages": stages,
        "rich_fraction": rich,
        "vapor_removed": moved,
    }
    if v["available_liquid"] is not None:
        out["liquid_use"] = volume / v["available_liquid"]
        if out["liquid_use"] > 1.0:
            ctx.warn("not_enough", "The liquid that is available is not enough for this removal.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Organic vapour in exhaust air: can water or oil absorb it?",
        version="1.0.0",
        summary=(
            "Quick check whether absorption suits an exhaust gas: least liquid flow for the removal, the flow "
            "with a margin, the ideal stages, the content of the rich liquid, and whether the liquid that is "
            "available is enough."
        ),
        keywords=(
            "VOC absorption feasibility",
            "solvent vapour scrubber",
            "can water absorb the vapour",
            "organic exhaust gas absorption",
            "minimum liquid flow VOC",
            "oil absorption of VOC",
            "有机废气吸收",
            "VOC 吸收 可行性",
            "水吸收 有机废气",
            "油吸收",
            "最小液气比 废气",
        ),
        inputs=(
            positive("gas_flow", "Flow of the exhaust gas.", "kmol/h", "G"),
            Param(
                "vapor_fraction",
                "Mole fraction of the vapour in the gas.",
                symbol="y_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.05,
            ),
            inner_fraction("removal", "Share to be removed.", "η"),
            positive(
                "equilibrium_slope",
                "Mole fraction in the gas over mole fraction in the liquid in equilibrium, at the temperature and pressure of the scrubber.",
                "1",
                "m",
            ),
            fraction(
                "inlet_fraction",
                "Mole fraction of the vapour in the fresh liquid.",
                "x_0",
                default=0.0,
                default_reason="clean liquid",
            ),
            positive("liquid_molar_mass", "Molar mass of the liquid.", "g/mol", "M_L"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
            Param(
                "liquid_margin",
                "Liquid flow over the least one.",
                symbol="r_L",
                default=1.5,
                default_reason="usual choice between 1.2 and 2",
                hard_min=1.01,
                hard_max=20.0,
            ),
            positive("available_liquid", "Liquid flow that can be had and treated.", "m**3/h", "Q_a", required=False),
        ),
        outputs=(
            Output("least_liquid", "Least liquid flow, with endless stages.", "kmol/h", "L_m"),
            Output("liquid_flow", "Liquid flow with the margin.", "kmol/h", "L"),
            Output("liquid_volume", "The same as volume.", "m**3/h", "Q_L"),
            Output("liquid_ratio", "Liquid over gas, the gas at 0 °C and 101.325 kPa.", "L/m**3", "l"),
            Output("absorption_factor", "Absorption factor at this flow.", "1", "A"),
            Output("ideal_stages", "Ideal stages needed.", "1", "N"),
            Output("rich_fraction", "Mole fraction of the vapour in the liquid that leaves.", "1", "x_1"),
            Output("vapor_removed", "Vapour removed.", "kmol/h", "n_V"),
            Output("liquid_use", "Liquid needed over liquid available.", "1", "r_a"),
        ),
        formulas=(
            "y_2 = y_1·(1 − η), n_V = G·(y_1 − y_2)",
            "L_m = n_V/(y_1/m − x_0)",
            "L = r_L·L_m, Q_L = L·M_L/ρ_L, l = Q_L/(22.414·G)",
            "A = L/(m·G)",
            "N = ln[(y_1 − m·x_0)/(y_2 − m·x_0)·(1 − 1/A) + 1/A]/ln A",
            "x_1 = x_0 + n_V/L",
            "r_a = Q_L/Q_a",
        ),
        assumptions=(
            "Dilute gas and liquid: the flows stay constant and the equilibrium line is straight.",
            "The gas and the liquid leave at the same temperature.",
        ),
        limitations=(
            (
                "A slope far above 1 needs a great deal of liquid: then adsorption, condensation or burning is the "
                "usual way."
            ),
            "The rich liquid must be regenerated or treated; that often decides, not the tower.",
            "Vapour of the liquid itself, such as light oil, leaves with the gas.",
        ),
        sources=(CHECK,),
        related=(
            "mechanical/S-4107",
            "mechanical/S-4108",
            "mechanical/X-1502",
            "mechanical/X-5007",
            "mechanical/X-5010",
        ),
        formula=_formula,
    )
)
