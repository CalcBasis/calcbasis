"""mechanical/C-9207 — Footing on frozen ground: pressure, and vents of the crawl space (JGJ 118)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import base_pressure, jgj118, not_negative, positive, statics, zero

CALC_ID = "mechanical/C-9207"
SCOPE = "Follows JGJ 118-2011, 6.2.1, 6.2.2 and Appendix E."
SHAPE = {"rectangle": 1.0, "t_shape": 1.12, "u_shape": 1.23, "l_shape": 1.28}
# Table E.0.2-4: number of years less one, Student factor
STUDENT = {
    1: 12.706,
    2: 4.303,
    3: 3.182,
    4: 2.776,
    5: 2.571,
    6: 2.447,
    7: 2.365,
    8: 2.306,
    9: 2.262,
    10: 2.228,
    11: 2.201,
    12: 2.179,
    13: 2.160,
    14: 2.145,
    15: 2.131,
    16: 2.120,
    17: 2.110,
    18: 2.101,
    19: 2.093,
    20: 2.086,
    21: 2.080,
    22: 2.074,
    23: 2.069,
    24: 2.064,
    25: 2.060,
    30: 2.042,
    40: 2.021,
    60: 2.000,
    120: 1.980,
}


def _formula(v, ctx):
    result = {}
    load = v["load"]
    if load is not None:
        b, side, limit = v["base_width"], v["base_length"], v["allowed_pressure"]
        if None in (b, side, limit):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the pressure needs base_width, base_length and allowed_pressure.",
                hint="base_length is the side in the direction of the moment.",
            )
        help_ = v["adfreeze_strength"] * v["frozen_height"] * side * (b + 0.5 * side)
        moment = max(v["moment"] - help_, 0.0)
        base = base_pressure(load + v["footing_weight"], moment, side, b, CALC_ID)
        use = 100.0 * max(base["mean"] / limit, base["max"] / (1.2 * limit))
        result = {
            "mean_pressure": base["mean"],
            "largest_pressure": base["max"],
            "smallest_pressure": base["min"],
            "side_moment": help_,
            "moment_on_base": moment,
            "utilization": use,
        }
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", f"The pressure is {use:.4g} % of the allowed one.")
        if base["contact"] < side * (1.0 - 1e-9):
            ctx.warn(
                "base_lifts", "The base lifts on one side. The code gives its formulas only for a base in full contact."
            )
    area = v["building_area"]
    if area is not None:
        base_rate, wind, years = v["vent_ratio"], v["wind_speed"], v["years"]
        if None in (base_rate, wind, years, v["wind_variation"], v["plan"]):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the vents need plan, vent_ratio, wind_speed, years and wind_variation.",
                hint="vent_ratio is in Table E.0.2-1 of the code.",
            )
        n = int(years)
        if n != years or n < 2:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: years must be a whole number of 2 or more.",
                hint="It is the number of Decembers with wind measurements.",
            )
        student = STUDENT[max(k for k in STUDENT if k <= n - 1)]
        slow = 1.0 - student * v["wind_variation"] / math.sqrt(n)
        if slow <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the wind record is too short or too uneven.",
                hint="Use more years, or a fan.",
            )
        spacing = v["building_spacing_ratio"]
        near = (
            1.0
            if spacing >= 5.0
            else 1.5
            if spacing <= 3.0
            else 1.2 + 0.2 * (4.0 - spacing) * (1.0 if spacing >= 4.0 else 1.5)
        )
        block = 2.0 if v["vent_cover"] == "louvre" else 0.0
        rate = SHAPE[v["plan"]] * near * base_rate * 2.0 * math.sqrt(1.0 + block) / (wind * slow)
        result |= {"vent_area": rate * area, "vent_rate": rate, "wind_factor": slow, "spacing_factor": near}
    if not result:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: nothing to calculate.",
            hint="Give load for the pressure below a footing, building_area for the vents, or both.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Footing on frozen ground: pressure, and vents of the crawl space (JGJ 118)",
        version="1.0.0",
        summary="Pressure below a footing in ground that is kept frozen, with the help of the soil frozen to its sides, and the area of the vents of a ventilated crawl space, to JGJ 118-2011, 6.2 and Appendix E.",
        keywords=(
            "冻土上的房子 通风孔",
            "房子开多少通风孔",
            "vents of a house on frozen ground",
            "permafrost",
            "frozen ground",
            "adfreeze",
            "bearing pressure",
            "ventilated foundation",
            "crawl space",
            "vent area",
            "eccentric load",
            "多年冻土",
            "保持冻结状态",
            "冻结强度",
            "基底压力",
            "架空通风基础",
            "通风孔面积",
            "通风模数",
            "冻土地基承载力",
            "JGJ 118",
        ),
        inputs=(
            positive("load", "Load of the building on the footing, characteristic value.", "kN", "F_k", False),
            zero(
                "footing_weight",
                "Weight of the footing and of the soil on it.",
                "kN",
                "G_k",
                "weight is part of the load",
            ),
            zero("moment", "Moment at the underside of the footing.", "kN*m", "M_k", "load at the centre"),
            positive("base_width", "Side of the base at right angles to the direction of the moment.", "m", "b", False),
            positive("base_length", "Side of the base in the direction of the moment.", "m", "L", False),
            positive(
                "allowed_pressure",
                "Bearing capacity of the frozen soil, not corrected for width and depth.",
                "kPa",
                "f_a",
                False,
            ),
            zero(
                "adfreeze_strength",
                "Characteristic strength of the bond between frozen soil and the sides of the footing.",
                "kPa",
                "f_ca",
                "no help from the sides",
            ),
            zero(
                "frozen_height",
                "Height of the sides of the footing that are frozen to the permafrost.",
                "m",
                "h_b",
                "no help from the sides",
            ),
            positive("building_area", "Outer plan area of the ventilated foundation.", "m**2", "A", False),
            Param(
                "plan",
                "Plan of the building.",
                kind="choice",
                choices=("rectangle", "t_shape", "u_shape", "l_shape"),
                required=False,
            ),
            positive(
                "vent_ratio",
                "Ventilation ratio of the heated building, Table E.0.2-1 of the code, 0.003 to 0.046.",
                "1",
                "μ_1",
                False,
            ),
            positive(
                "building_spacing_ratio",
                "Distance to the next building over the height of the building.",
                "1",
                "r_s",
                default=3.0,
                default_reason="close neighbours, on the safe side",
            ),
            Param(
                "vent_cover",
                "Cover of the vents.",
                kind="choice",
                choices=("louvre", "wire_mesh"),
                default="louvre",
                default_reason="needs the larger area",
            ),
            positive("wind_speed", "Mean wind speed in December.", "m/s", "v", False),
            positive("years", "Number of years of the wind record.", "1", "n", False),
            not_negative("wind_variation", "Coefficient of variation of the December wind speeds.", "1", "δ", False),
        ),
        outputs=(
            Output("mean_pressure", "Mean pressure below the footing.", "kPa", "p_k"),
            Output("largest_pressure", "Largest pressure.", "kPa", "p_max"),
            Output("smallest_pressure", "Smallest pressure.", "kPa", "p_min"),
            Output("side_moment", "Moment that the frozen sides can take.", "kN*m", "M_c"),
            Output("moment_on_base", "Moment left for the base.", "kN*m", "M_b"),
            Output("utilization", "Pressure over bearing capacity, the worse of the two checks.", "percent", "η"),
            Output("vent_area", "Area of all vents, inlets and outlets together.", "m**2", "A_v"),
            Output("vent_rate", "Vent area over plan area.", "1", "μ"),
            Output("wind_factor", "Factor for the scatter of the wind speed.", "1", "η_w"),
            Output("spacing_factor", "Factor for the wind shade of other buildings.", "1", "η_n"),
        ),
        formulas=(
            "M_c = f_ca·h_b·L·(b + 0.5·L), M_b = max(M_k − M_c, 0)",
            "p_max, p_min = (F_k + G_k)/(b·L) ± 6·M_b/(b·L²)",
            "p_k ≤ f_a, p_max ≤ 1.2·f_a",
            "η_w = 1 − t_α·δ/√n",
            "μ = η_f·η_n·μ_1·2·√(1 + η_b)/(v·η_w), louvres: η_b = 2, wire mesh: η_b = 0",
            "A_v = A·μ",
        ),
        assumptions=(
            "The bond acts on all four sides: up on one half and down on the other.",
            "η_f is 1.00 for a rectangle, 1.12 for a T, 1.23 for a U and 1.28 for an L. η_n is 1.0 from a spacing of 5 heights, 1.2 at 4 and 1.5 up to 3, with straight lines between.",
            "t_α is the Student factor for 95 %. For a number of years between two rows the smaller row is used, on the safe side.",
        ),
        limitations=(
            SCOPE,
            "The ground must stay frozen for the whole life of the building. The code asks for a heat calculation.",
            "Plastic frozen soil also needs a check of the settlement.",
            "Count the bond only if the sides stay in permafrost all year. If the base lifts, the pressure follows from a base without tension.",
            "The open height below the floor must be at least 0.8 m, 1.2 m if pipes run there.",
        ),
        sources=(
            jgj118("6.2.1, 6.2.2, E.0.1 and E.0.2", "Pressure below a footing in frozen ground, vents."),
            statics,
        ),
        related=(
            "mechanical/C-9206",
            "mechanical/C-5001",
            "mechanical/C-2001",
        ),
        formula=_formula,
    )
)
