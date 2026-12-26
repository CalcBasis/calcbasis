"""mechanical/Y-2508 — lead and gear ratio for milling a helix."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HELIX, INDEXING, one_of

CALC_ID = "mechanical/Y-2508"


def _formula(v, ctx):
    around = math.pi * v["diameter"]
    if one_of(CALC_ID, v, ("helix_angle", "lead")) == "lead":
        lead = v["lead"]
    else:
        lead = around / math.tan(math.radians(v["helix_angle"]))
    machine = v["head_ratio"] * v["screw_pitch"]
    angle = math.degrees(math.atan(around / lead))
    if angle > 45.0:
        ctx.warn("steep_helix", "Above 45° most tables cannot swivel: use a universal head or a vertical attachment.")
    out = {
        "lead_result": lead,
        "table_angle": angle,
        "machine_lead": machine,
        "gear_ratio": machine / lead,
    }
    if v["other_diameter"] is not None:
        out["angle_there"] = math.degrees(math.atan(math.pi * v["other_diameter"] / lead))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lead and gear ratio for milling a helix",
        version="1.0.0",
        summary="Lead of a helical groove or gear, the angle to swivel the table and the ratio of the gears between table screw and dividing head, with the helix angle at another diameter.",
        keywords=(
            "helical milling",
            "lead",
            "dividing head",
            "table swivel",
            "spiral groove",
            "螺旋槽",
            "导程",
            "分度头",
            "挂轮比",
        ),
        inputs=(
            Param(
                "diameter",
                "Diameter at which the helix angle holds.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "helix_angle",
                "Helix angle to the axis.",
                unit="deg",
                symbol="β",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
            ),
            Param(
                "lead",
                "Lead, in place of the angle.",
                unit="mm",
                symbol="P_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "screw_pitch",
                "Pitch of the table screw.",
                unit="mm",
                symbol="P_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head_ratio",
                "Turns of the crank per turn of the dividing head.",
                symbol="i_0",
                required=False,
                default=40.0,
                default_reason="usual dividing head",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_diameter",
                "Another diameter, for the angle there.",
                unit="mm",
                symbol="d_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("lead_result", "Lead.", "mm", "P_r"),
            Output("table_angle", "Angle to swivel the table; the helix angle.", "deg", "β_r"),
            Output("machine_lead", "Lead of the machine with gears of 1 to 1.", "mm", "P_m"),
            Output("gear_ratio", "Driving over driven teeth, from the table screw to the head.", "1", "i"),
            Output("angle_there", "Helix angle at the other diameter.", "deg", "β_x"),
        ),
        formulas=(
            "P_r = π·d/tan β",
            "P_m = i_0·P_s",
            "i = P_m/P_r",
            "tan β_x = π·d_x/P_r",
        ),
        assumptions=("The head is driven by the table screw through the change gears.",),
        limitations=(
            "A disc cutter widens the groove; the profile of the cutter must allow for it.",
            "Find real gears for the ratio with mechanical/Y-2311.",
        ),
        sources=(
            HELIX,
            INDEXING,
        ),
        related=(
            "mechanical/Y-2507",
            "mechanical/Y-2311",
            "mechanical/Y-2501",
        ),
        formula=_formula,
    )
)
