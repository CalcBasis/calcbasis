"""mechanical/H-9007 — heat leak through supports and necks of cold vessels."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error
from ._cryogenic import INTEGRAL, MATERIAL, NIST_SOLIDS, conductivity_integral, kelvin, need_material

CALC_ID = "mechanical/H-9007"


def _formula(v, ctx):
    name, cold, warm, length = v["material"], v["cold_temperature"], v["warm_temperature"], v["length"] / 1000.0
    need_material(CALC_ID, ctx, name, cold, warm)
    if v["section"] == "area":
        if v["section_area"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: section_area is missing.", hint="Give the area or a tube.")
        area = v["section_area"]
    else:
        if v["outer_diameter"] is None or v["wall"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a tube needs outer_diameter and wall.", hint="Give both.")
        if 2.0 * v["wall"] > v["outer_diameter"]:
            raise scope_error(CALC_ID, "the wall is thicker than half the diameter.", "Check the tube.")
        area = math.pi * (v["outer_diameter"] - v["wall"]) * v["wall"]
    area *= v["count"]
    guide = area / 1e6 / length
    total = conductivity_integral(name, cold, warm)
    low, high = cold, warm
    for _ in range(50):
        middle = (low + high) / 2.0
        low, high = (middle, high) if conductivity_integral(name, cold, middle) < total / 2.0 else (low, middle)
    lift = warm / cold - 1.0
    out = {
        "heat_cold": guide * total,
        "heat_plain": guide * total,
        "middle_temperature": (low + high) / 2.0,
        "mean_conductivity": total / (warm - cold),
        "total_area": area,
        "work_plain": guide * total * lift,
    }
    station = v["intercept_temperature"]
    if station is None:
        if v["intercept_place"] is not None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: an intercept needs its temperature.", hint="Give intercept_temperature."
            )
        return out
    if not cold < station < warm:
        raise scope_error(CALC_ID, "the intercept is not between the two ends.", "Check intercept_temperature.")
    first, second = conductivity_integral(name, cold, station), conductivity_integral(name, station, warm)
    small = warm / station - 1.0
    best = 1.0 / (1.0 + math.sqrt(small * second / ((lift - small) * first)))
    place = v["intercept_place"] or best
    to_cold = guide * first / place
    taken = guide * second / (1.0 - place) - to_cold
    if taken < 0.0:
        raise scope_error(
            CALC_ID, "at this place the intercept would have to give heat, not take it.", "Move it to the warm end."
        )
    out["heat_cold"] = to_cold
    out["heat_intercept"] = taken
    out["best_place"] = best
    out["work_intercept"] = to_cold * lift + taken * small
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat leak through struts, necks and pipes of a cold vessel, with a heat intercept",
        version="1.0.0",
        summary=(
            "Heat that struts, straps, necks and pipes carry into a cold vessel, with the conductivity integrated "
            "from cold to warm, and what an intercept at a middle temperature takes off, with its best place."
        ),
        keywords=(
            "cryostat support heat leak",
            "dewar neck heat leak",
            "strut conduction cryogenic",
            "thermal intercept",
            "heat station cryogenic",
            "conduction heat leak liquid nitrogen vessel",
            "低温容器支撑漏热",
            "颈管漏热",
            "杜瓦颈管导热",
            "热截流",
            "中间冷却点",
            "低温支撑导热",
        ),
        inputs=(
            MATERIAL,
            Param(
                "section",
                "Solid section, or tube with outer diameter and wall.",
                kind="choice",
                choices=("area", "tube"),
            ),
            positive("section_area", "Section of one member.", "mm**2", "A_1", required=False),
            positive("outer_diameter", "Outer diameter of the tube.", "mm", "D", required=False),
            positive("wall", "Wall of the tube.", "mm", "s", required=False),
            positive("length", "Length between the cold and the warm end.", "mm", "L"),
            Param(
                "count",
                "Number of equal members.",
                unit="1",
                symbol="n",
                hard_min=1,
                whole=True,
                default=1,
                default_reason="one member",
            ),
            kelvin("cold_temperature", "Temperature of the cold end.", "T_c"),
            kelvin("warm_temperature", "Temperature of the warm end.", "T_h"),
            kelvin(
                "intercept_temperature", "Temperature at which an intercept holds the member.", "T_i", required=False
            ),
            Param(
                "intercept_place",
                "Distance of the intercept from the cold end over the length; the best place if left out.",
                unit="1",
                symbol="x",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99,
                required=False,
            ),
        ),
        outputs=(
            Output("heat_cold", "Heat that reaches the cold end.", "W", "Q_c"),
            Output("heat_plain", "The same without an intercept.", "W", "Q_0"),
            Output("middle_temperature", "Temperature halfway along the member, without an intercept.", "K", "T_m"),
            Output("mean_conductivity", "Mean conductivity from cold to warm.", "W/(m*K)", "k_m"),
            Output("total_area", "Section of all members.", "mm**2", "A"),
            Output("heat_intercept", "Heat taken off at the intercept.", "W", "Q_i"),
            Output(
                "best_place", "Place of the intercept that needs the least ideal work of refrigeration.", "1", "x_b"
            ),
            Output(
                "work_plain",
                "Least work of refrigeration without an intercept, heat given off at the warm end.",
                "W",
                "W_0",
            ),
            Output("work_intercept", "The same with the intercept.", "W", "W_i"),
        ),
        formulas=(
            "A = n·A_1, A_1 = π·(D − s)·s (tube)",
            "Q_0 = A/L·∫k·dT from T_c to T_h",
            "Q_c = A/(x·L)·I_1, I_1 = ∫k·dT from T_c to T_i",
            "Q_i = A/((1 − x)·L)·I_2 − Q_c, I_2 = ∫k·dT from T_i to T_h",
            "W = Q_c·(T_h/T_c − 1) + Q_i·(T_h/T_i − 1)",
            "x_b = 1/{1 + [(T_h/T_i − 1)·I_2/((T_h/T_c − T_h/T_i)·I_1)]^(1/2)}",
        ),
        assumptions=(
            "Constant section, no heat through the sides: member in vacuum and well shielded.",
            "Each member has the full temperatures at its ends.",
        ),
        limitations=(
            (
                "A tube filled with gas or open to the liquid carries more: gas column, radiation down the neck and "
                "oscillations of the gas."
            ),
            "Cold vapour that rises along the neck takes part of the heat with it, see mechanical/H-9009.",
            (
                "Real refrigerators need many times the ideal work; the ratio of the two cases is still a fair guide "
                "for the place of the intercept."
            ),
        ),
        sources=(
            INTEGRAL,
            NIST_SOLIDS,
        ),
        related=(
            "mechanical/H-9006",
            "mechanical/H-9009",
            "mechanical/H-9008",
            "mechanical/H-1006",
            "mechanical/H-5205",
        ),
        formula=_formula,
    )
)
