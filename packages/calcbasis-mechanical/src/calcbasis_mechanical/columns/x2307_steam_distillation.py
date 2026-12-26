"""mechanical/X-2307 — steam distillation of a liquid that does not mix with water."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..unitops._common import boiling_temperature, vapor_pressure
from ._antoine import ANTOINE, BASIS, antoine, constants
from ._common import bisect, own, positive, scope_error, temperature

CALC_ID = "mechanical/X-2307"


DALTON = own(
    "Sum of the vapour pressures of two liquids that do not mix",
    "Derived from Dalton's law with the vapour pressure of water from mechanical/D-1002.",
)
WATER_MASS = 18.015


def _formula(v, ctx):
    fluid, pressure = antoine(CALC_ID, v), v["pressure"]
    share = v["product_fraction"] * v["saturation"]
    own_point = fluid.temperature(pressure)
    if v["still_temperature"] is None:
        water = boiling_temperature(CALC_ID, pressure)
        if share * fluid.pressure(0.0) + vapor_pressure(0.0) >= pressure:
            raise scope_error(CALC_ID, "both liquids together boil below 0 °C.", "Raise the pressure.")
        t = bisect(lambda t: vapor_pressure(t) + share * fluid.pressure(t) - pressure, 0.0, water, 100)
        partial = share * fluid.pressure(t)
    else:
        t = v["still_temperature"]
        partial = share * fluid.pressure(t)
        if partial >= pressure:
            raise scope_error(CALC_ID, "the product boils without steam.", "Take a lower temperature.")
        if t <= 200.0 and vapor_pressure(max(t, 0.0)) < (pressure - partial) * (1.0 - 1e-9):
            raise scope_error(
                CALC_ID,
                "steam condenses at this temperature, and the still then warms up by itself.",
                "Leave out still_temperature, or take a higher one.",
            )
    ratio = (pressure - partial) * WATER_MASS / (partial * v["molar_mass"])
    out = {
        "temperature": t,
        "product_pressure": partial,
        "vapor_fraction": partial / pressure,
        "steam_ratio": ratio,
        "own_boiling_point": own_point,
    }
    if v["charge"] is not None:
        out["steam_mass"] = ratio * v["charge"]
    if own_point < t:
        ctx.warn("light_product", "The product boils lower than the still: plain distillation is enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steam distillation: temperature and steam for a liquid that does not mix with water",
        version="1.0.0",
        summary=(
            "Temperature at which a liquid that does not mix with water distils together with steam, the ratio of "
            "steam to product in the vapour, and the steam for a charge."
        ),
        keywords=(
            "steam distillation temperature",
            "steam consumption steam distillation",
            "immiscible liquids boiling point",
            "essential oil distillation steam",
            "steam stripping of high boiler",
            "superheated steam distillation",
            "水蒸气蒸馏",
            "水汽蒸馏温度",
            "水蒸气蒸馏蒸汽用量",
            "不互溶液体沸点",
            "精油蒸馏",
            "过热蒸汽蒸馏",
        ),
        inputs=(
            *constants(),
            *BASIS,
            positive("molar_mass", "Molar mass of the product that distils.", "g/mol", "M"),
            positive(
                "pressure",
                "Absolute pressure in the still.",
                "kPa",
                "P",
                default=101.325,
                default_reason="normal atmosphere",
            ),
            Param(
                "product_fraction",
                "Mole fraction of the product in its liquid; below 1 if it holds matter that does not boil.",
                symbol="x",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=1.0,
                default_reason="pure product",
            ),
            Param(
                "saturation",
                "Share of its vapour pressure that the product reaches in the steam.",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=1.0,
                default_reason="steam leaves saturated with product",
            ),
            temperature(
                "still_temperature",
                "Temperature of the still if it is held above that with liquid water, with superheated steam or a jacket.",
                "t",
                required=False,
            ),
            positive("charge", "Mass of product to be distilled.", "kg", "m", required=False),
        ),
        outputs=(
            Output("temperature", "Temperature of the still.", "degC", "t_s"),
            Output("product_pressure", "Partial pressure of the product in the vapour.", "kPa", "p_o"),
            Output("vapor_fraction", "Mole fraction of the product in the vapour.", "1", "y"),
            Output("steam_ratio", "Steam in the vapour per mass of product.", "1", "r_s"),
            Output("steam_mass", "Steam that leaves with the charge.", "kg", "m_s"),
            Output(
                "own_boiling_point", "Boiling point of the pure product at this pressure without steam.", "degC", "t_o"
            ),
        ),
        formulas=(
            "log p = A − B/(T + C), p_o = E·x·p(t_s)",
            "with liquid water: p_w(t_s) + p_o = P",
            "without liquid water: t_s = t",
            "y = p_o/P",
            "r_s = (P − p_o)·18.015/(p_o·M), m_s = r_s·m",
        ),
        assumptions=(
            "Product and water do not dissolve in each other; each keeps its own vapour pressure.",
            "The vapour is an ideal gas.",
            "The product in its liquid follows Raoult; the fraction stays as given over the distillation.",
        ),
        limitations=(
            (
                "Steam that condenses to heat the charge and to evaporate the product is not included: add it from a "
                "heat balance."
            ),
            "The fraction of product falls during a batch when residue is left; work in steps then.",
            "Measure the saturation E or take it from operation: short contact gives less than 1.",
        ),
        sources=(
            DALTON,
            ANTOINE,
        ),
        related=(
            "mechanical/X-1001",
            "mechanical/X-1004",
            "mechanical/X-1401",
            "mechanical/X-2211",
        ),
        formula=_formula,
    )
)
