"""mechanical/J-2506 — least thickness of a brick basement wall (IS 1905)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, is1905, scope_error

CALC_ID = "mechanical/J-2506"


_TABLE = ((300.0, 1.75, 1.40), (400.0, 2.50, 2.00))  # Table 3: thickness, height with above and below 50 kN/m


def _formula(v, ctx):
    checks = (
        (v["thickness"] < 300.0, "the table starts at walls of 300 mm.", "Use a wall of 300 or 400 mm."),
        (v["ceiling_height"] > 2.6 * (1.0 + 1e-9), "the basement is higher than 2.6 m.", ""),
        (v["surcharge"] > 5.0 * (1.0 + 1e-9), "the load beside the wall is above 5 kPa.", ""),
        (v["unit_strength"] < 5.0, "the bricks are weaker than 5 MPa.", "Use stronger bricks."),
    )
    for broken, text, hint in checks:
        if broken:
            raise scope_error(CALC_ID, text, hint or "Calculate the wall for the pressure of the earth.")
    column = 1 if v["permanent_load"] > 50.0 else 2
    largest = max(row[column] for row in _TABLE if row[0] <= v["thickness"])
    height = v["ground_height"]
    if height > largest * (1.0 + 1e-9):
        ctx.warn("too_high", "The ground is higher than the table allows. Use a thicker wall or calculate it.")
    out = {"utilization": height / largest, "largest_height": largest}
    enough = [row[0] for row in _TABLE if height <= row[column] * (1.0 + 1e-9)]
    if enough:
        out["least_thickness"] = enough[0]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least thickness of a brick basement wall (IS 1905)",
        version="1.0.0",
        summary="Height of the ground outside that a brick basement wall of 300 or 400 mm may hold back without a calculation, for the load that presses on the wall.",
        keywords=(
            "basement wall",
            "plinth wall",
            "earth pressure",
            "height of ground",
            "retaining",
            "地下室墙",
            "勒脚墙",
            "土压力",
            "填土高度",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "ground_height",
                "Height of the ground outside above the floor of the basement.",
                unit="m",
                symbol="h_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "permanent_load", "Permanent load of the building on the wall.", unit="kN/m", symbol="w_d", hard_min=0.0
            ),
            Param(
                "thickness",
                "Nominal thickness of the wall.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ceiling_height",
                "Clear height of the basement.",
                unit="m",
                symbol="h_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "surcharge",
                "Load of traffic on the ground beside the wall.",
                unit="kPa",
                symbol="q",
                required=False,
                default=5.0,
                default_reason="largest load of the rule",
                hard_min=0.0,
            ),
            Param(
                "unit_strength",
                "Crushing strength of the bricks.",
                unit="MPa",
                symbol="f_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mortar",
                "Grade of the mortar. The rule asks for M1 or better.",
                kind="choice",
                choices=("H1", "H2", "M1"),
                required=False,
                default="M1",
                default_reason="the least grade of the rule",
            ),
        ),
        outputs=(
            Output("utilization", "Height of the ground over the largest height. The rule holds up to 1.", "1", "u"),
            Output("largest_height", "Largest height of the ground for this wall.", "m", "h_max"),
            Output(
                "least_thickness",
                "Least nominal thickness for this height of ground; left out when 400 mm is not enough.",
                "mm",
                "t_min",
            ),
        ),
        formulas=(
            "400 mm: h_max = 2.50 m for w_d > 50 kN/m, else 2.00 m",
            "300 mm: h_max = 1.75 m for w_d > 50 kN/m, else 1.40 m",
        ),
        assumptions=(
            "A load of just 50 kN/m counts as the smaller load, on the safe side.",
            "The wall is nominal 300 mm (one and a half bricks) or 400 mm (two bricks); thicker walls use the row of 400 mm.",
        ),
        limitations=(
            IS_SCOPE,
            "The wall needs cross walls as in 4.2.2.1, mechanical/J-1407.",
            "Not for ground that rises away from the house, for loads from buildings beside it, or for water pressure.",
            "The rule covers stability. The vertical load needs its own check.",
        ),
        sources=(is1905("4.2.2.6, Table 3", "Least thickness of basement walls and the conditions a to e."),),
        related=(
            "mechanical/J-1407",
            "mechanical/J-2501",
            "mechanical/J-2405",
        ),
        formula=_formula,
    )
)
