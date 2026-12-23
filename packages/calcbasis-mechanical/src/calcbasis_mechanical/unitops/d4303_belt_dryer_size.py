"""mechanical/D-4303 — belt speed and length of a belt dryer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, one_of, positive, share

CALC_ID = "mechanical/D-4303"


def _formula(v, ctx):
    x1, x2 = v["initial_moisture"], v["final_moisture"]
    if x2 >= x1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final moisture must be lower than the initial one.",
            hint="Both are on wet basis: water over the wet mass.",
        )
    yield_ = (1.0 - x1) / (1.0 - x2)
    feed = (
        v["feed_rate"]
        if one_of(CALC_ID, v, ("feed_rate", "product_rate")) == "feed_rate"
        else v["product_rate"] / yield_
    )
    per_area = v["bulk_density"] * v["layer_depth"] / 1000.0  # kg/m²
    area = feed * v["drying_time"] / per_area
    width = v["belt_width"] / 1000.0
    length = area / width
    water = feed * (1.0 - yield_)
    out = {
        "belt_area": area,
        "belt_length": length,
        "belt_speed": length / v["drying_time"] / 60.0,
        "holdup": feed * v["drying_time"],
        "feed": feed,
        "product": feed * yield_,
        "evaporation": water,
        "evaporation_per_area": water / area,
        "load_per_area": per_area,
    }
    if v["pass_length"] is not None:
        out["passes"] = math.ceil(length / v["pass_length"] - 1e-9)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Belt dryer: belt area, length and speed",
        version="1.0.0",
        summary=(
            "Area, length and speed of the belt of a conveyor dryer from the throughput, the depth of the layer "
            "and the drying time, with the material on the belt and the water that evaporates per area."
        ),
        keywords=(
            "belt dryer",
            "conveyor dryer",
            "band dryer",
            "belt speed",
            "belt length",
            "residence time belt",
            "带式干燥器",
            "带速",
            "带长",
            "网带烘干机",
            "料层厚度",
            "停留时间",
        ),
        inputs=(
            positive("feed_rate", "Wet feed. Give this or the product.", "kg/h", "F", required=False),
            positive("product_rate", "Dry product.", "kg/h", "P", required=False),
            Param(
                "initial_moisture",
                "Moisture of the feed, on wet basis. Between 0 and 0.9999, or in percent with the unit %.",
                unit="1",
                symbol="x_1",
                hard_min=0.0,
                hard_max=0.9999,
            ),
            share("final_moisture", "Moisture of the product, on wet basis.", "x_2"),
            positive("bulk_density", "Bulk density of the wet feed on the belt.", "kg/m**3", "ρ_b"),
            positive("layer_depth", "Depth of the layer at the feed end.", "mm", "z"),
            positive("belt_width", "Width of the belt that carries material.", "mm", "b"),
            positive("drying_time", "Time on the belt, from a test at the same depth and air.", "hour", "t_d"),
            positive(
                "pass_length",
                "Length of one pass, for dryers with several belts above each other.",
                "m",
                "l_p",
                required=False,
            ),
        ),
        outputs=(
            Output("belt_length", "Length of belt that carries material.", "m", "l_b"),
            Output("belt_speed", "Speed of the belt.", "m/min", "u_b"),
            Output("belt_area", "Loaded area of the belt.", "m**2", "A"),
            Output("holdup", "Material on the belt, counted as wet feed.", "kg", "m_b"),
            Output("feed", "Wet feed.", "kg/h", "F_1"),
            Output("product", "Dry product.", "kg/h", "P_1"),
            Output("evaporation", "Water removed.", "kg/h", "m_v"),
            Output("evaporation_per_area", "Water removed per area and hour.", "kg/(m**2*hour)", "R_A"),
            Output("load_per_area", "Wet feed per area.", "kg/m**2", "q_b"),
            Output("passes", "Belts above each other.", "1", "n_p"),
        ),
        formulas=(
            "y = (1 − x_1)/(1 − x_2), F_1 = P_1/y",
            "q_b = ρ_b·z/1000",
            "A = F_1·t_d/q_b, l_b = A/(b/1000)",
            "u_b = l_b/(60·t_d)",
            "m_v = F_1·(1 − y), R_A = m_v/A, m_b = F_1·t_d",
            "n_p = l_b/l_p, rounded up",
        ),
        assumptions=(("The belt runs at one speed and carries an even layer over its whole width."),),
        limitations=(
            (
                "A material that shrinks can be laid deeper on a slower second belt, which makes the dryer "
                "shorter than calculated."
            ),
            ("The drying time must come from a test; a deeper layer needs more time than its share."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-4301",
            "mechanical/D-4004",
            "mechanical/D-4101",
        ),
        formula=_formula,
    )
)
