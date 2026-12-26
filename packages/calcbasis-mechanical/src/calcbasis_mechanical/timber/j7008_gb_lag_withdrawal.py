"""mechanical/J-7008 — lag screws in withdrawal and combined load (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FACTORS, GB_SCOPE, GROUP_FACTOR, HOT, MOIST, RELATIVE_DENSITY, gb50005, missing

CALC_ID = "mechanical/J-7008"


def _formula(v, ctx):
    reference = 43.2 * v["relative_density"] ** 1.5 * v["diameter"] ** 0.75
    per_length = FACTORS[v["moist"]] * FACTORS[v["hot"]] * v["group_factor"] * reference
    if v["end_grain"] == "yes":
        per_length *= 0.75
    pull = capacity = per_length * v["thread_length"] / 1000.0
    if v["angle"] < 90.0:
        shear = v["shear_capacity"]
        if shear is None:
            raise missing(CALC_ID, "a force at an angle needs shear_capacity.", "Take it from mechanical/J-7004.")
        turn = math.radians(v["angle"])
        capacity = pull * shear / (pull * math.cos(turn) ** 2 + shear * math.sin(turn) ** 2)
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The screw is not strong enough.")
    return {
        "withdrawal_per_length": per_length,
        "withdrawal_capacity": pull,
        "capacity": capacity,
        "utilization": v["force"] / capacity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Lag screws in withdrawal and combined load (GB 50005)",
        version="1.0.0",
        summary="Withdrawal capacity of a hexagon head lag screw from the density of the timber, and its capacity under a force at an angle.",
        keywords=(
            "lag screw",
            "coach screw",
            "withdrawal",
            "pull-out",
            "combined load",
            "六角头木螺钉",
            "抗拔承载力",
            "外拔",
            "GB 50005",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            RELATIVE_DENSITY,
            Param(
                "diameter",
                "Diameter of the lag screw.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=25.0,
            ),
            Param(
                "thread_length",
                "Length of the thread inside the main member.",
                unit="mm",
                symbol="h_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_grain",
                "yes: the screw goes in along the grain.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a screw across the grain",
            ),
            GROUP_FACTOR,
            MOIST,
            HOT,
            Param(
                "angle",
                "Angle between the force and the surface of the timber: 90 pulls straight out, 0 is pure shear.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=90.0,
                required=False,
                default=90.0,
                default_reason="a pull along the screw",
            ),
            Param(
                "shear_capacity",
                "Design shear capacity of one plane from mechanical/J-7004. Needed for a force at an angle.",
                unit="kN",
                symbol="Z_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force",
                "Design force on the screw. Brings the utilization.",
                unit="kN",
                symbol="F",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("withdrawal_per_length", "Design withdrawal capacity per length of thread.", "N/mm", "W_d"),
            Output("withdrawal_capacity", "Design withdrawal capacity of the screw.", "kN", "N_t"),
            Output("capacity", "Design capacity in the direction of the force.", "kN", "Z_dα"),
            Output("utilization", "Utilization. The joint is safe up to 1.", "1", "U"),
        ),
        formulas=(
            "W_r = 43.2·G^1.5·d^0.75",
            "W_d = C_m·C_t·k_g·C_eg·W_r, C_eg = 0.75 along the grain",
            "Z_dα = W_d·h_d·Z_d/(W_d·h_d·cos²α + Z_d·sin²α)",
        ),
        assumptions=("The tip does not count in the length of the thread.",),
        limitations=(
            GB_SCOPE,
            "The tensile strength of the screw itself and the pull-through of its head need a check of their own.",
            "Spacing for pull: 4 diameters to the end and between screws, 1.5 to the edge (mechanical/J-7009).",
        ),
        sources=(gb50005("6.2.13, 6.2.14, 6.2.15, Table 6.2.14", "Equations 6.2.13 to 6.2.15."),),
        related=(
            "mechanical/J-7004",
            "mechanical/J-7005",
            "mechanical/J-7009",
        ),
        formula=_formula,
    )
)
