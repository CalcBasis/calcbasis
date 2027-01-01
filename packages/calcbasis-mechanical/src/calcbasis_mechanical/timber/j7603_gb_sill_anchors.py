"""mechanical/J-7603 — anchor bolts between a timber wall and concrete or masonry (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, wrong

CALC_ID = "mechanical/J-7603"


_FACTOR = 1.2  # 7.1.13 and 9.1.4, for the joint of two materials
_LARGEST_SPACING = 2.0


def _formula(v, ctx):
    count, middle = v["bolts"], v["plate_length"] - 2.0 * v["end_distance"] / 1000.0
    if count < 2.0:
        raise wrong(CALC_ID, "a sill plate needs a bolt at each end.", "Give at least 2 bolts.")
    if middle <= 0.0:
        raise wrong(CALC_ID, "the end distances use up the plate.", "Check plate_length and end_distance.")
    if v["uplift"] > 0.0 and v["tension_capacity"] is None:
        raise wrong(CALC_ID, "uplift needs tension_capacity.", "Give the tension capacity of one bolt.")
    demand = _FACTOR * v["shear"] / v["shear_capacity"]
    if v["uplift"] > 0.0:
        demand += _FACTOR * v["uplift"] / v["tension_capacity"]
    spacing = middle / (count - 1.0)
    if v["diameter"] < 12.0:
        ctx.warn("thin_bolt", "The bolts must be at least 12 mm thick (9.5.4).")
    if v["embedment"] < 300.0:
        ctx.warn("short_bolt", "The bolts must reach at least 300 mm into the concrete or masonry (9.5.4).")
    if not 100.0 <= v["end_distance"] <= 300.0:
        ctx.warn("end_distance", "The outer bolts must stand 100 to 300 mm from the ends of the plate (9.5.4).")
    if spacing > _LARGEST_SPACING * (1.0 + 1e-9):
        ctx.warn("wide_spacing", "The bolts stand more than 2 m apart (9.5.4).")
    if demand / count > 1.0 + 1e-9:
        ctx.warn("overloaded", "The bolts are not strong enough. Use more or thicker ones.")
    return {
        "utilization": demand / count,
        "shear_per_bolt": _FACTOR * v["shear"] / count,
        "tension_per_bolt": _FACTOR * v["uplift"] / count,
        "spacing": spacing,
        "least_bolts": float(max(2, math.ceil(demand - 1e-9), 1 + math.ceil(middle / _LARGEST_SPACING - 1e-9))),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Anchor bolts between a timber wall and concrete or masonry (GB 50005)",
        version="1.0.0",
        summary="Number and spacing of the anchor bolts that hold the sill plate of a timber wall on concrete, masonry or steel, with forces raised by 1.2 and the detailing limits of the code.",
        keywords=(
            "sill plate",
            "anchor bolts",
            "timber to concrete",
            "foundation bolts",
            "地梁板",
            "锚栓",
            "木墙锚固",
            "混合结构连接",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "plate_length",
                "Length of the sill plate under this wall.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear",
                "Design horizontal force along the wall, without the factor 1.2.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
            ),
            Param(
                "uplift",
                "Design uplift spread over the bolts, without the factor 1.2. The uplift of the wall ends needs its own ties, see mechanical/J-8005.",
                unit="kN",
                symbol="T",
                required=False,
                default=0.0,
                default_reason="no uplift",
                hard_min=0.0,
            ),
            Param("bolts", "Number of bolts.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "diameter",
                "Diameter of the bolts.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "embedment",
                "Depth of the bolts in the concrete or masonry.",
                unit="mm",
                symbol="l_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_distance",
                "Distance of the outer bolts from the ends of the plate.",
                unit="mm",
                symbol="a_1",
                required=False,
                default=200.0,
                default_reason="middle of the allowed range",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_capacity",
                "Design shear capacity of one bolt in the timber, from mechanical/J-7004.",
                unit="kN",
                symbol="Z_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tension_capacity",
                "Design tension capacity of one bolt: the least of washer on timber, steel and anchorage. Needed with uplift.",
                unit="kN",
                symbol="Z_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("shear_per_bolt", "Shear on one bolt with the factor 1.2.", "kN", "V_b"),
            Output("tension_per_bolt", "Tension on one bolt with the factor 1.2.", "kN", "T_b"),
            Output("spacing", "Spacing of the bolts.", "m", "s"),
            Output("least_bolts", "Least number of bolts for strength and for the spacing of 2 m.", "1", "n_min"),
        ),
        formulas=(
            "V_b = 1.2·V/n, T_b = 1.2·T/n",
            "u = V_b/Z_v + T_b/Z_t ≤ 1",
            "s = (L - 2·a_1)/(n - 1) ≤ 2 m",
            "d ≥ 12 mm, l_e ≥ 300 mm, 100 mm ≤ a_1 ≤ 300 mm",
        ),
        assumptions=(
            "All bolts take the same share of the shear and of the uplift.",
            "Shear and tension add up in a straight line. The code gives no rule; this one is on the safe side.",
        ),
        limitations=(
            GB_SCOPE,
            "The factor 1.2 is for joints of timber with concrete, masonry or steel structures.",
            "Check the anchorage in the concrete or masonry on its own.",
            "Timber floors that support concrete or masonry walls sideways need ties of at least 3.0 kN/m (9.5.3); nails driven at a slant do not count.",
        ),
        sources=(
            gb50005(
                "7.1.13, 9.1.4 and 9.5.4",
                "Factor 1.2, least diameter 12 mm, largest spacing 2.0 m, least embedment 300 mm, end distance 100 to 300 mm.",
            ),
        ),
        related=(
            "mechanical/J-7004",
            "mechanical/J-7013",
            "mechanical/J-8004",
            "mechanical/J-8005",
        ),
        formula=_formula,
    )
)
