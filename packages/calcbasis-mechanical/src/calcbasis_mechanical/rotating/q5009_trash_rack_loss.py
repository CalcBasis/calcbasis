"""mechanical/Q-5009 — head loss of a trash rack at an intake."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TRASHRACK, G, scope_error

CALC_ID = "mechanical/Q-5009"


SHAPES = {"rectangular": 2.89, "hydrodynamic": 1.70}


def _formula(v, ctx):
    bare = 1.0 - (1.0 - v["spacer_share"]) * v["bar_spacing"] / (v["bar_thickness"] + v["bar_spacing"])
    total = bare + (1.0 - bare) * v["clogging"]
    if not 0.02 <= bare <= 0.8:
        raise scope_error(CALC_ID, "the rack blocks less than 2 % or more than 80 % of the section.", "Check the bars.")
    approach = v["flow"] / 3600.0 / (v["channel_width"] * v["water_depth"])
    slope = (1.0 - math.cos(math.radians(v["rack_angle"]))) ** 0.39
    scale = SHAPES[v["bar_shape"]] * slope

    def coefficient(share: float) -> float:
        return scale * (share / (1.0 - share)) ** 1.6

    unit = 1000.0 * approach**2 / (2.0 * G)
    loss = coefficient(total) * unit
    if loss > 500.0 * v["water_depth"]:
        raise scope_error(
            CALC_ID, "the loss is more than half of the water depth.", "Check flow, section and clogging."
        )
    if not 0.2 <= total <= 0.6:
        ctx.warn("outside_tests", "The formula was fitted for racks that block 20 % to 60 % of the section.")
    out = {
        "head_loss": loss,
        "clean_loss": coefficient(bare) * unit,
        "loss_coefficient": coefficient(total),
        "blocked_share": bare,
        "total_blocked": total,
        "approach_velocity": approach,
        "gap_velocity": approach / (1.0 - total),
    }
    allowed = v["allowed_loss"]
    if allowed is not None:
        x = (allowed / (unit * scale)) ** (1.0 / 1.6)
        out["allowed_clogging"] = max(0.0, (x / (1.0 + x) - bare) / (1.0 - bare))
        if loss > allowed * (1.0 + 1e-9):
            ctx.warn("too_much_loss", "The head loss is above the allowed one: clean the rack or make it larger.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Head loss of a trash rack at an intake",
        version="1.0.0",
        summary="Head loss of a bar rack before a pump intake from the bars, their spacing, the slope and the share that debris blocks, with the approach velocity and the velocity between the bars.",
        keywords=(
            "trash rack",
            "bar screen",
            "head loss",
            "intake screen",
            "clogging",
            "coarse screen",
            "拦污栅",
            "格栅",
            "水头损失",
            "进水口",
            "堵塞率",
        ),
        inputs=(
            Param("flow", "Flow through the rack.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "channel_width",
                "Width of the channel at the rack.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_depth",
                "Depth of the water before the rack.",
                unit="m",
                symbol="H_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_thickness",
                "Thickness of a bar across the flow.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_spacing",
                "Clear space between two bars.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacer_share",
                "Share of the height that cross bars and spacers cover.",
                symbol="O_s",
                required=False,
                default=0.0,
                default_reason="no cross bars",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "clogging",
                "Share of the open area that debris blocks.",
                symbol="C",
                required=False,
                default=0.0,
                default_reason="clean rack",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "rack_angle",
                "Angle of the rack to the floor. An upright rack has 90°.",
                unit="deg",
                symbol="β",
                hard_min=45.0,
                hard_max=90.0,
            ),
            Param(
                "bar_shape",
                "Shape of the bars.",
                kind="choice",
                choices=("rectangular", "hydrodynamic"),
                required=False,
                default="rectangular",
                default_reason="flat bars",
            ),
            Param(
                "allowed_loss",
                "Largest head loss.",
                unit="mm",
                symbol="Δh_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("head_loss", "Head loss.", "mm", "Δh"),
            Output("clean_loss", "Head loss of the clean rack.", "mm", "Δh_0"),
            Output("loss_coefficient", "Loss coefficient with the approach velocity.", "1", "ξ"),
            Output("blocked_share", "Share of the section that bars and spacers block.", "1", "O"),
            Output("total_blocked", "Blocked share with the debris.", "1", "O_C"),
            Output("approach_velocity", "Mean velocity before the rack.", "m/s", "V_1"),
            Output("gap_velocity", "Mean velocity in the open area.", "m/s", "V_g"),
            Output("allowed_clogging", "Clogging at which the allowed loss is reached.", "1", "C_max"),
        ),
        formulas=(
            "O = 1 − (1 − O_s)·e/(b + e), O_C = O + (1 − O)·C",
            "ξ = a·[O_C/(1 − O_C)]^1.6·(1 − cos β)^0.39, a = 2.89 or 1.70",
            "V_1 = Q/(B·H_1), Δh = ξ·V_1²/(2·g)",
            "V_g = V_1/(1 − O_C)",
        ),
        assumptions=(
            "The water meets the rack evenly and square to the channel.",
            "Debris spreads evenly over the rack.",
            "The depth before the rack is the one entered.",
        ),
        limitations=(
            "A rack at an angle to the channel in plan, or flatter than 45°, needs another formula.",
            "Mats of leaves and weed lie at the top or bottom and can block far more than expected.",
            "The loads on the bars and their vibration are not checked.",
        ),
        sources=(TRASHRACK,),
        related=(
            "mechanical/P-333",
            "mechanical/Q-5001",
            "mechanical/Q-2003",
        ),
        formula=_formula,
    )
)
