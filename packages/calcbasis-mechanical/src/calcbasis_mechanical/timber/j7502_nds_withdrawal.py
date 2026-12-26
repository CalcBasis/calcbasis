"""mechanical/J-7502 — withdrawal of screws and nails from wood (NDS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_FACTOR, NDS_JOINT_SCOPE, missing, nds2024, scope_error

CALC_ID = "mechanical/J-7502"


_LB_PER_IN = 4.4482216152605 / 25.4
# coefficient, power of the specific gravity, power of the diameter, smallest and largest diameter of the tables
_LAWS = {
    "lag_screw": (1800.0, 1.5, 0.75, 0.25, 1.25),
    "wood_screw": (2850.0, 2.0, 1.0, 0.138, 0.372),
    "nail": (1380.0, 2.5, 1.0, 0.099, 0.375),
    "stainless_nail": (465.0, 1.5, 1.0, 0.099, 0.375),
    "ring_shank_nail": (1800.0, 2.0, 1.0, 0.099, 0.207),
    "ring_shank_uncoated": (2250.0, 2.0, 1.0, 0.099, 0.207),
}


def _formula(v, ctx):
    kind, inches = v["fastener"], v["diameter"] / 25.4
    lead, gravity_power, size_power, least, most = _LAWS[kind]
    if not least * (1.0 - 1e-6) <= inches <= most * (1.0 + 1e-6):
        raise scope_error(
            CALC_ID, f"{kind} of {inches:.3g} in is outside the tables.", f"They hold {least} to {most} in."
        )
    unit_value = lead * v["gravity"] ** gravity_power * inches**size_power * _LB_PER_IN
    grain = 1.0
    if v["end_grain"] == "yes":
        if kind != "lag_screw":
            raise scope_error(
                CALC_ID, "screws and nails must not pull out of end grain.", "Use side grain or lag screws."
            )
        grain = 0.75
    toe = 1.0
    if v["toe_nail"] == "yes":
        if "nail" not in kind and "shank" not in kind:
            raise scope_error(CALC_ID, "only nails can be toe-nailed.", "Leave toe_nail at no.")
        toe = 0.67
    held = unit_value * v["penetration"] * v["factor"] * grain * toe / 1000.0
    least_value, head = held, 0.0
    if v["head_diameter"] is not None:
        if v["side_thickness"] is None:
            raise missing(CALC_ID, "pull-through needs side_thickness.", "Give the thickness under the head.")
        round_head, wood = v["head_diameter"] / 25.4, v["side_gravity"] or v["gravity"]
        thickness = min(v["side_thickness"] / 25.4, 2.5 * round_head)
        head = 690.0 * math.pi * round_head * wood**2 * thickness * v["factor"] * 4.4482216152605e-3
        least_value = min(held, head)
    allowed = v["count"] * least_value
    if v["force"] > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The pull is larger than the design value.")
    return {
        "utilization": v["force"] / allowed,
        "design_load": allowed,
        "withdrawal_per_length": unit_value,
        "withdrawal": held,
        "pull_through": head,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Withdrawal of screws and nails from wood (NDS)",
        version="1.0.0",
        summary="Withdrawal design value of a lag screw, wood screw or nail from wood per length and in total, with head pull-through, end grain and toe-nail factors.",
        keywords=(
            "withdrawal",
            "pull-out",
            "pull-through",
            "lag screw",
            "wood screw",
            "nail",
            "ring shank nail",
            "toe-nail",
            "head pull-through",
            "抗拔",
            "拔出",
            "钉帽穿透",
            "方头螺钉",
            "木螺钉",
            "钉",
            "斜钉",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param(
                "fastener",
                "nail: smooth steel nail or spike. stainless_nail: smooth stainless nail. ring_shank_nail: roof sheathing or post-frame ring shank nail; ring_shank_uncoated: the same of uncoated carbon steel.",
                kind="choice",
                choices=("lag_screw", "wood_screw", "nail", "stainless_nail", "ring_shank_nail", "ring_shank_uncoated"),
            ),
            Param(
                "gravity",
                "Specific gravity of the wood that holds the point.",
                symbol="G",
                hard_min=0.31,
                hard_max=0.73,
            ),
            Param(
                "diameter",
                "Diameter of the shank.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=31.7500001,
            ),
            Param(
                "penetration",
                "Length that holds: threads of a screw without the tip of a lag screw, all of a smooth nail, or the rings of a ring shank nail.",
                unit="mm",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "count",
                "Number of fasteners that share the load.",
                symbol="n",
                required=False,
                default=1,
                default_reason="one fastener",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "end_grain",
                "yes: the fastener stands in end grain or in the narrow edge of cross-laminated timber. Lag screws only.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="side grain",
            ),
            Param(
                "toe_nail",
                "yes: nail driven at an angle of about 30°.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="straight",
            ),
            Param(
                "head_diameter",
                "Diameter of a round head, to check that it does not pull through the side member.",
                unit="mm",
                symbol="D_H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_thickness",
                "Net thickness of the side member under the head. Needed with head_diameter.",
                unit="mm",
                symbol="t_ns",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_gravity",
                "Specific gravity of the side member. Without it the same as gravity.",
                symbol="G_s",
                required=False,
                hard_min=0.31,
                hard_max=0.73,
            ),
            NDS_FACTOR,
            Param(
                "force",
                "Pull on the fasteners.",
                unit="kN",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="capacity only",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1. 0 without a force.", "1", "U"),
            Output("design_load", "Load the fasteners can carry in withdrawal and pull-through.", "kN", "P_r"),
            Output("withdrawal_per_length", "Reference withdrawal value per length, before any factor.", "N/mm", "W_1"),
            Output("withdrawal", "Adjusted withdrawal value of one fastener.", "kN", "W'"),
            Output("pull_through", "Adjusted pull-through value of one head. 0 without head_diameter.", "kN", "W_H"),
        ),
        formulas=(
            "lag screw: W = 1800·G^1.5·D^0.75 (lb/in, in)",
            "wood screw: W = 2850·G²·D",
            "smooth nail: W = 1380·G^2.5·D, stainless 465·G^1.5·D",
            "ring shank nail: W = 1800·G²·D, times 1.25 if uncoated carbon steel",
            "W' = W·p·k_a·C_eg·C_tn, C_eg = 0.75, C_tn = 0.67",
            "W_H = 690·π·D_H·G²·t_ns ≤ 1725·π·D_H²·G² (lb, in)",
        ),
        assumptions=(
            "The axis of the fastener is at right angles to the grain, or in end grain where the standard allows it.",
        ),
        limitations=(
            NDS_JOINT_SCOPE,
            "The steel itself is not checked: compare with the tensile strength at the root of the thread.",
            "The wet service factor does not apply to toe-nails, but it cuts smooth nails to 0.25 where the wood dries after nailing or gets wet later.",
            "Pull-through is for round heads. The diameters run over those of the tables; larger or smaller ones are refused.",
        ),
        sources=(
            nds2024(
                "12.2, 12.5.2, 12.5.3, Table 11.3.1",
                "Withdrawal and pull-through design values, end grain and toe-nail factors.",
            ),
        ),
        related=(
            "mechanical/J-7501",
            "mechanical/J-7503",
            "mechanical/J-7504",
        ),
        formula=_formula,
    )
)
