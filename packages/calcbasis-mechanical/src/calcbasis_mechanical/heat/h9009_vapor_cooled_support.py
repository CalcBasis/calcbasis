"""mechanical/H-9009 — neck or support cooled by the boil-off gas."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, own, positive
from ._cryogenic import MATERIAL, NIST_SOLIDS, conductivity, conductivity_integral, integral, kelvin, need_material

CALC_ID = "mechanical/H-9009"


COOLED = own(
    "Conduction along a member that a flow of vapour cools",
    "Derived from the balance of energy of a short piece of the member and of the vapour beside it.",
)


def _formula(v, ctx):
    name, cold, warm = v["material"], v["cold_temperature"], v["warm_temperature"]
    need_material(CALC_ID, ctx, name, cold, warm)
    if (v["latent_heat"] is None) == (v["vapor_flow"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: give latent_heat or vapor_flow.", hint="Give exactly one of the two."
        )
    guide = v["section_area"] / 1e6 / (v["length"] / 1000.0)
    plain = guide * conductivity_integral(name, cold, warm)
    capacity, other = v["contact"] * v["vapor_specific_heat"], v["other_heat"]
    latent = None if v["latent_heat"] is None else v["latent_heat"] * 1000.0

    def flow(heat):
        return v["vapor_flow"] / 3600.0 if latent is None else (heat + other) / latent

    def carried(heat):
        """Heat to the cold end over that assumed: below 1 when the assumed heat is too large."""
        slope = capacity * flow(heat)
        return guide * integral(lambda t: conductivity(name, t) / (heat + slope * (t - cold)), cold, warm)

    low, high = plain * 1e-12, plain
    for _ in range(80):
        heat = math.sqrt(low * high)
        low, high = (heat, high) if carried(heat) > 1.0 else (low, heat)
    if heat < plain * 1e-9:
        heat = 0.0
        ctx.warn("no_heat", "The vapour takes up all the heat on the way: none reaches the liquid.")
    vapor = flow(heat)
    out = {
        "heat_cold": heat,
        "heat_plain": plain,
        "ratio": heat / plain,
        "vapor_used": vapor * 3600.0,
        "heat_warm": heat + capacity * vapor * (warm - cold),
        "vapor_outlet": cold + v["contact"] * (warm - cold),
    }
    if latent is not None:
        out["plain_boil_off"] = (plain + other) / latent * 3600.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Neck or support cooled by the cold vapour of the boil-off",
        version="1.0.0",
        summary=(
            "Heat that reaches the liquid through a neck tube, strut or current lead when the cold vapour rises "
            "along it and takes heat out on the way, with the boil-off that this leaves and the gain over an "
            "uncooled one."
        ),
        keywords=(
            "vapor cooled neck dewar",
            "vapor cooled support heat leak",
            "boil-off gas cooling neck",
            "gas cooled strut helium",
            "self-sustained boil-off",
            "气冷颈管",
            "蒸气冷却支撑漏热",
            "回气冷却颈管",
            "气冷屏",
            "液氦容器颈管漏热",
        ),
        inputs=(
            MATERIAL,
            positive("section_area", "Section of the member, for a tube π·(D − s)·s.", "mm**2", "A"),
            positive("length", "Length along which the vapour flows.", "mm", "L"),
            kelvin("cold_temperature", "Temperature of the liquid.", "T_c"),
            kelvin("warm_temperature", "Temperature of the warm end.", "T_h"),
            positive("vapor_specific_heat", "Mean specific heat of the vapour from cold to warm.", "J/(kg*K)", "c_p"),
            positive(
                "latent_heat",
                "Heat of evaporation, if the boil-off is that caused by the heat itself.",
                "kJ/kg",
                "r",
                required=False,
            ),
            Param(
                "other_heat",
                "Heat that reaches the liquid on other ways and also makes vapour.",
                unit="W",
                symbol="Q_o",
                hard_min=0.0,
                default=0.0,
                default_reason="none",
            ),
            positive(
                "vapor_flow",
                "Vapour flow along the member, in place of the latent heat.",
                "kg/h",
                "m_g",
                required=False,
            ),
            fraction(
                "contact",
                "Share of the heat capacity of the vapour that is used; 1 when vapour and wall have one temperature.",
                "e",
                default=1.0,
                default_reason="slow flow in a narrow neck",
            ),
        ),
        outputs=(
            Output("heat_cold", "Heat that the member brings to the liquid.", "W", "Q_c"),
            Output("heat_plain", "The same without cooling by vapour.", "W", "Q_0"),
            Output("ratio", "Cooled over uncooled.", "1", "x"),
            Output("vapor_used", "Vapour flow along the member.", "kg/h", "m_v"),
            Output("heat_warm", "Heat that enters at the warm end.", "W", "Q_h"),
            Output("vapor_outlet", "Temperature at which the vapour leaves.", "K", "T_o"),
            Output("plain_boil_off", "Boil-off without cooling by vapour.", "kg/h", "m_0"),
        ),
        formulas=(
            "k·A·dT/dz = Q_c + e·m·c_p·(T − T_c)",
            "L/A = ∫k·dT/[Q_c + e·m·c_p·(T − T_c)] from T_c to T_h, solved for Q_c",
            "m = (Q_c + Q_o)/r, or as given",
            "Q_0 = A/L·∫k·dT, Q_h = Q_c + e·m·c_p·(T_h − T_c), T_o = T_c + e·(T_h − T_c)",
            "Constant k, m = Q_c/r: Q_c = k·A·r/(L·c_p)·ln[1 + c_p·(T_h − T_c)/r]",
        ),
        assumptions=(
            (
                "The vapour flows along the full length from the liquid to the warm end; no other heat enters from "
                "the side."
            ),
            "The specific heat of the vapour is constant.",
        ),
        limitations=(
            "Vapour in a wide neck rises in the middle and exchanges little: contact well below 1.",
            (
                "The gain is large with helium, whose vapour can take 70 times its heat of evaporation, and small "
                "with nitrogen."
            ),
            (
                "A vapour flow given from outside must be there all the time: with the vent closed the member leaks "
                "its uncooled heat."
            ),
        ),
        sources=(
            COOLED,
            NIST_SOLIDS,
        ),
        related=(
            "mechanical/H-9006",
            "mechanical/H-9007",
            "mechanical/H-9008",
        ),
        formula=_formula,
    )
)
