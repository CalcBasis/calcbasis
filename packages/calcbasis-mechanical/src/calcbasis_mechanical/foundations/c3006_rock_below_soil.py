"""mechanical/C-3006 — Settlement of soil over sloping or shallow rock (GB 50007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, not_negative, positive

CALC_ID = "mechanical/C-3006"

RATIOS = (0.5, 1.0, 1.5, 2.0, 2.5)
RISES = (1.26, 1.17, 1.12, 1.09, 1.00)
SLOPES = {
    "light_masonry_or_frame": (15.0, 25.0, 40.0),
    "bent_edge_columns_with_wall": (15.0, 30.0, 50.0),
    "bent_middle_columns": (30.0, 50.0, 70.0),
}


def _rise(ratio):
    """Factor of Table 6.2.2-2, straight lines between the columns."""
    if ratio <= RATIOS[0]:
        return RISES[0]
    for x1, x2, y1, y2 in zip(RATIOS, RATIOS[1:], RISES, RISES[1:], strict=False):
        if ratio <= x2:
            return y1 + (y2 - y1) * (ratio - x1) / (x2 - x1)
    return 1.0


def _formula(v, ctx):
    height, width, slope, capacity = v["soil_thickness"], v["width"], v["rock_slope"], v["bearing_capacity"]
    ratio = height / width
    factor = _rise(ratio)
    if ratio < RATIOS[0] * (1.0 - 1e-9):
        ctx.warn(
            "thin_soil",
            "The soil is thinner than half the base width, below the table. The first value of the table is used.",
        )
    allowed = 0.0
    if v["structure"] in SLOPES and capacity >= 150.0:
        row = 2 if capacity >= 300.0 else 1 if capacity >= 200.0 else 0
        allowed = SLOPES[v["structure"]][row]
    covered = slope > 10.0 and height > 1.5
    waived = covered and slope <= allowed * (1.0 + 1e-9)
    if covered and not waived:
        ctx.warn(
            "settlement_check_needed",
            "The rock face is too steep, or the building or soil is not covered by Table 6.2.2-1. Check the settlement and the tilt with the larger value.",
        )
    if slope > 10.0:
        ctx.warn(
            "weak_seam", "Look for a weak seam on the rock face. If there is one, the ground may slide as a whole."
        )
    return {
        "settlement": factor * v["soil_settlement"],
        "used_factor": factor,
        "thickness_ratio": ratio,
        "allowed_slope": allowed,
        "check_waived": 1.0 if waived else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of soil over sloping or shallow rock (GB 50007)",
        version="1.0.0",
        summary="Larger settlement of a soil layer because of rock close below it, and the test whether a sloping rock face needs a settlement check, by GB 50007-2011, 6.2.2.",
        keywords=(
            "rigid layer",
            "bedrock below footing",
            "sloping rock",
            "settlement increase factor",
            "soil over rock",
            "刚性下卧层",
            "土岩组合地基",
            "变形增大系数",
            "基岩面坡度",
            "岩面倾斜",
            "GB 50007",
        ),
        inputs=(
            not_negative(
                "soil_settlement",
                "Settlement of the soil down to the rock, worked out as for ordinary ground (C-3001).",
                "mm",
                "s_z",
            ),
            positive("soil_thickness", "Thickness of the soil between the base and the rock.", "m", "h"),
            positive("width", "Width of the base.", "m", "b"),
            not_negative("rock_slope", "Slope of the rock face, height over length.", "percent", "i"),
            positive("bearing_capacity", "Characteristic bearing capacity of the soil.", "kPa", "f_ak"),
            Param(
                "structure",
                "Building: masonry of up to 4 storeys or a frame of up to 3; a single-storey bent with cranes of up to 150 kN, for edge columns with a wall or middle columns without; or any other.",
                kind="choice",
                choices=("light_masonry_or_frame", "bent_edge_columns_with_wall", "bent_middle_columns", "other"),
            ),
        ),
        outputs=(
            Output("settlement", "Settlement with the rock taken into account.", "mm", "s_gz"),
            Output("used_factor", "Factor for the rock.", "1", "β_gz"),
            Output("thickness_ratio", "Soil thickness over base width.", "1", "r_h"),
            Output(
                "allowed_slope",
                "Slope up to which no settlement check is needed; 0 when the table does not cover the case.",
                "percent",
                "i_a",
            ),
            Output("check_waived", "1 when the table waives the settlement check, 0 when not.", "1", "K_w"),
        ),
        formulas=(
            "r_h = h/b",
            "s_gz = β_gz·s_z",
            "β_gz = 1.26, 1.17, 1.12, 1.09, 1.00 at r_h = 0.5, 1.0, 1.5, 2.0, 2.5",
            "K_w = 1 when i ≤ i_a, for i > 10 % and h > 1.5 m",
        ),
        assumptions=(
            "Between the columns of the table the factor is linear.",
            "A slope is a height over a length, so 100 % stands for 45°.",
        ),
        limitations=(
            SCOPE,
            "The clause is for rock that slopes one way by more than 10 % below more than 1.5 m of soil. For other cases check_waived is 0 and only the factor is of use (5.3.8 also sends flat rock to this factor).",
            "The difference in soil thickness from one side of the building to the other also gives a tilt; work out the settlement at both sides.",
        ),
        sources=(
            gb50007("6.2.2, Tables 6.2.2-1 and 6.2.2-2; 5.3.8", "Allowed slopes and the factor for the settlement."),
        ),
        related=(
            "mechanical/C-3001",
            "mechanical/C-3301",
            "mechanical/C-2105",
        ),
        formula=_formula,
    )
)
