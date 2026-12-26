"""mechanical/Y-4010 — size error from the warming of a machine."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import WARM_UP

CALC_ID = "mechanical/Y-4010"


def _formula(v, ctx):
    growth = [1000.0 * m["length"] * m["expansion"] * m["temperature_rise"] for m in v["members"]]
    signed = v["size_factor"] * sum(g * m["sense"] for g, m in zip(growth, v["members"], strict=True))
    sizes = [abs(g) for g in growth]
    worst = sizes.index(max(sizes))
    out = {
        "error": signed,
        "largest_growth": growth[worst],
        "largest_member": worst + 1,
        "opposing": sum(sizes),
    }
    if v["allowed_error"] is not None:
        if abs(signed) > v["allowed_error"]:
            ctx.warn("error_too_large", "The error is larger than allowed: warm the machine up or correct the offset.")
        if signed != 0.0:
            out["warming_share"] = 100.0 * v["allowed_error"] / abs(signed)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Size error from the warming of a machine",
        version="1.0.0",
        summary="Error between tool and work from the thermal growth of the parts of a machine, with the member that adds most and the share of the warming that keeps an allowed error.",
        keywords=(
            "thermal growth",
            "machine tool",
            "thermal error",
            "spindle growth",
            "ball screw",
            "热变形",
            "热误差",
            "主轴伸长",
            "丝杠热伸长",
        ),
        inputs=(
            Param(
                "members",
                "Members in the chain from the tool to the work.",
                kind="table",
                fields=(
                    Param("length", "Length.", unit="mm", symbol="L_i", hard_min=0.0, hard_min_exclusive=True),
                    Param("expansion", "Coefficient of thermal expansion.", unit="1/K", symbol="α_i", hard_min=0.0),
                    Param("temperature_rise", "Warming.", unit="delta_degC", symbol="ΔT_i"),
                    Param(
                        "sense",
                        "1 if its growth makes the size larger, −1 if smaller.",
                        symbol="s_i",
                        required=False,
                        default=1.0,
                        default_reason="makes the size larger",
                        hard_max=1.0,
                        hard_min=-1.0,
                    ),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "size_factor",
                "Change of the size per change of the distance: 2 for a diameter.",
                symbol="q",
                required=False,
                default=1.0,
                default_reason="a length",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_error",
                "Error allowed.",
                unit="um",
                symbol="δ_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("error", "Error of the size.", "um", "δ"),
            Output("largest_growth", "Largest growth of a single member.", "um", "δ_m"),
            Output("largest_member", "Number of this member.", "1", "i_m"),
            Output("opposing", "Sum of all growths without their sense.", "um", "δ_s"),
            Output("warming_share", "Share of the warming at which the error is as allowed.", "percent", "u"),
        ),
        formulas=(
            "δ = q·Σ s_i·α_i·L_i·ΔT_i",
            "u = δ_a/|δ|",
        ),
        assumptions=("Every member warms evenly over its length and can grow freely.",),
        limitations=(
            "Bending of a column that is warmer on one side is not included.",
            "The work grows as well: add it as a member.",
        ),
        sources=(WARM_UP,),
        related=(
            "mechanical/Y-9403",
            "mechanical/Y-4001",
        ),
        formula=_formula,
    )
)
