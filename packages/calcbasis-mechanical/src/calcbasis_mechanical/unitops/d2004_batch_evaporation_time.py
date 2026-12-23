"""mechanical/D-2004 — time of a batch evaporation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, IF97, latent_heat, positive, scope_error, share

CALC_ID = "mechanical/D-2004"


def log_mean(a: float, b: float) -> float:
    return a if abs(a - b) <= 1e-9 * a else (a - b) / math.log(a / b)


def _formula(v, ctx):
    x1, x2 = v["feed_solids"], v["product_solids"]
    if not 0.0 < x1 < x2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the product must hold a greater share of solids than the feed, and the feed some.",
            hint="Both are mass fractions of dissolved solids.",
        )
    ts, t1, t2, tf = (v[f"{n}_temperature"] for n in ("steam", "start_boiling", "end_boiling", "feed"))
    if not (tf <= t1 <= t2 < ts):
        raise scope_error(
            CALC_ID,
            "the temperatures must rise from the feed over the start and the end of boiling to the steam.",
            "Check the four temperatures.",
        )
    start, end = v["start_coefficient"], v["end_coefficient"] or v["start_coefficient"]
    product = v["feed_mass"] * x1 / x2
    vapor = v["feed_mass"] - product
    heat_capacity = v["specific_heat"] / 1000.0
    kept = v["charging"] == "level_kept"
    charge = product if kept else v["feed_mass"]
    warm_up = heat_capacity * (0.5 * (t1 + t2) - tf) if kept else 0.0
    per_vapor = latent_heat(0.5 * (t1 + t2)) + warm_up  # kJ/kg
    q1, q2 = start * (ts - t1) / 1000.0, end * (ts - t2) / 1000.0  # kW/m²
    mean = log_mean(q1, q2)
    area = v["area"]
    heating = charge * heat_capacity * 1000.0 / (start * area) * math.log((ts - tf) / (ts - t1)) / 3600.0
    boiling = vapor * per_vapor / (area * mean) / 3600.0
    return {
        "total_time": heating + boiling,
        "boiling_time": boiling,
        "heating_time": heating,
        "water_evaporated": vapor,
        "product_mass": product,
        "first_charge": charge,
        "mean_flux": mean,
        "start_evaporation": q1 * area / per_vapor * 3600.0,
        "end_evaporation": q2 * area / per_vapor * 3600.0,
        "total_heat": (charge * heat_capacity * (t1 - tf) + vapor * per_vapor) / 3600.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Batch evaporation time",
        version="1.0.0",
        summary=(
            "Time to concentrate a batch in an evaporator, from the heating to the boiling point to the end of "
            "boiling, when the batch boils down or when feed keeps the level, with a coefficient and a boiling "
            "point that change on the way."
        ),
        keywords=(
            "batch evaporator",
            "evaporation time",
            "boil down",
            "concentrating a batch",
            "semi-batch evaporation",
            "间歇蒸发",
            "蒸发时间",
            "浓缩时间",
            "浓缩锅",
            "恒液位蒸发",
        ),
        inputs=(
            positive("feed_mass", "Feed for one batch.", "kg", "F"),
            share("feed_solids", "Dissolved solids in the feed, by mass.", "x_F"),
            share("product_solids", "Dissolved solids in the product, by mass.", "x_P"),
            positive("area", "Heating surface.", "m**2", "A"),
            Param(
                "steam_temperature",
                "Temperature of the condensing steam.",
                unit="degC",
                symbol="t_S",
                hard_min=0.0,
                hard_max=250.0,
            ),
            Param(
                "feed_temperature", "Temperature of the feed.", unit="degC", symbol="t_F", hard_min=0.0, hard_max=200.0
            ),
            Param(
                "start_boiling_temperature",
                "Boiling temperature at the start.",
                unit="degC",
                symbol="t_1",
                hard_min=0.0,
                hard_max=200.0,
            ),
            Param(
                "end_boiling_temperature",
                "Boiling temperature of the product at the end.",
                unit="degC",
                symbol="t_2",
                hard_min=0.0,
                hard_max=200.0,
            ),
            positive("start_coefficient", "Heat transfer coefficient at the start.", "W/(m**2*K)", "U_1"),
            positive(
                "end_coefficient",
                "Heat transfer coefficient at the end. Leave it out if it stays the same.",
                "W/(m**2*K)",
                "U_2",
                required=False,
            ),
            positive("specific_heat", "Specific heat of the feed.", "J/(kg*K)", "c_F"),
            Param(
                "charging",
                "How the evaporator is filled: the whole feed at the start, or feed that keeps the level while water boils away.",
                kind="choice",
                choices=("all_at_start", "level_kept"),
                required=False,
                default="all_at_start",
                default_reason="one filling per batch",
            ),
        ),
        outputs=(
            Output("total_time", "Time from the filling to the end.", "hour", "t_t"),
            Output("boiling_time", "Time of boiling.", "hour", "t_b"),
            Output("heating_time", "Time to reach the boiling point.", "hour", "t_h"),
            Output("water_evaporated", "Water evaporated.", "kg", "W"),
            Output("product_mass", "Product.", "kg", "P"),
            Output("first_charge", "Mass in the evaporator at the start.", "kg", "m_0"),
            Output("mean_flux", "Mean heat flux during boiling.", "kW/m**2", "q_m"),
            Output("start_evaporation", "Evaporation at the start of boiling.", "kg/h", "R_1"),
            Output("end_evaporation", "Evaporation at the end.", "kg/h", "R_2"),
            Output("total_heat", "Heat for one batch.", "kW*hour", "Q"),
        ),
        formulas=(
            "P = F·x_F/x_P, W = F − P",
            "m_0 = F (all at the start), m_0 = P (level kept)",
            "t_h = m_0·c_F/(3600·U_1·A)·ln[(t_S − t_F)/(t_S − t_1)]",
            "q_1 = U_1·(t_S − t_1)/1000, q_2 = U_2·(t_S − t_2)/1000, q_m = (q_1 − q_2)/ln(q_1/q_2)",
            "e = r(t_a) + c_F·(t_a − t_F)/1000 (level kept) or r(t_a), t_a = (t_1 + t_2)/2",
            "t_b = W·e/(3600·A·q_m), t_t = t_h + t_b",
            "R_1 = 3600·q_1·A/e, R_2 = 3600·q_2·A/e",
            "Q = [m_0·c_F·(t_1 − t_F)/1000 + W·e]/3600",
        ),
        assumptions=(
            (
                "The heat flux falls in a straight line with the water that has evaporated. The heating surface "
                "stays covered."
            ),
            ("No heat is lost to the surroundings."),
            (
                "The sensible heat between the start and the end of boiling is neglected against the heat of "
                "evaporation."
            ),
        ),
        limitations=(
            ("If the heating surface falls dry while the batch boils down the time is longer."),
            ("The time for filling, emptying and cleaning is not included."),
        ),
        sources=(
            BALANCE,
            IF97,
        ),
        related=(
            "mechanical/D-2001",
            "mechanical/D-2005",
            "mechanical/D-1204",
        ),
        formula=_formula,
    )
)
