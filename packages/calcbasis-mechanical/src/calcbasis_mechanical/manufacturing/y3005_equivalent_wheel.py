"""mechanical/Y-3005 — equivalent wheel diameter and contact length."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHAPE, SHAW_MALKIN, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-3005"


def _formula(v, ctx):
    ds, dw, process, depth = v["wheel_diameter"], v["work_diameter"], v["process"], v["depth_of_cut"]
    if process == "flat":
        reject_unused(CALC_ID, v, ("work_diameter",), "a flat surface")
        ratio, curve = 1.0, 0.0
    else:
        need(CALC_ID, v, ("work_diameter",), f"{process} grinding")
        curve = 1.0 / dw if process == "external" else -1.0 / dw
        if process == "internal" and ds >= dw:
            raise scope_error(CALC_ID, "the wheel does not fit into the bore.", "Take a smaller wheel.")
        ratio = dw / (dw + ds) if process == "external" else dw / (dw - ds)
        if process == "internal" and ds > 0.9 * dw:
            ctx.warn("close_fit", "The wheel nearly fills the bore: coolant and chips have little room.")
    out = {"equivalent_diameter": ds * ratio, "diameter_ratio": ratio}
    if depth is not None:
        if depth > min(ds, dw or ds) / 10.0:
            raise scope_error(CALC_ID, "the depth is more than a tenth of a diameter.", "Check the depth of cut.")
        out["contact_length"] = math.sqrt(depth * ds * ratio)
        # half angle at the wheel centre from the cosine rule, written so that small depths keep their digits
        sine = depth * (1.0 - depth * curve) / (ds * (1.0 + ds * curve - 2.0 * depth * curve))
        if sine >= 1.0:
            raise scope_error(CALC_ID, "the depth is too large for this bore.", "Check the depth of cut.")
        out["exact_contact_length"] = ds * math.asin(math.sqrt(sine))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent wheel diameter and contact length",
        version="1.0.0",
        summary="Diameter of the wheel that has the same contact on a flat surface as the real wheel on a shaft or in a bore, with the contact length for a depth of cut.",
        keywords=(
            "equivalent wheel diameter",
            "conformity",
            "contact length",
            "internal grinding",
            "当量砂轮直径",
            "等效直径",
            "接触长度",
            "内圆磨",
        ),
        inputs=(
            Param("process", "Surface that is ground.", kind="choice", choices=("flat", "external", "internal")),
            Param(
                "wheel_diameter",
                "Diameter of the wheel.",
                unit="mm",
                symbol="d_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_diameter",
                "Diameter of the shaft or bore.",
                unit="mm",
                symbol="d_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth_of_cut",
                "Depth of cut of the wheel, for the contact length.",
                unit="mm",
                symbol="a_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("equivalent_diameter", "Equivalent wheel diameter.", "mm", "d_e"),
            Output("diameter_ratio", "Equivalent over real diameter.", "1", "r_d"),
            Output("contact_length", "Contact length.", "mm", "l_c"),
            Output("exact_contact_length", "Contact length from the crossing of both circles.", "mm", "l_x"),
        ),
        formulas=(
            "1/d_e = 1/d_s + 1/d_w (external), 1/d_s − 1/d_w (internal), 1/d_s (flat)",
            "l_c = √(a_e·d_e)",
            "l_x = d_s·β/2, from the triangle of the two centres",
        ),
        assumptions=("Wheel and work are rigid circles.",),
        limitations=(
            "Under load the wheel flattens and the contact can become twice as long.",
            "For the face of a cup wheel the contact is the whole width of the rim, which this does not cover.",
        ),
        sources=(
            SHAW_MALKIN,
            SHAPE,
        ),
        related=(
            "mechanical/Y-3003",
            "mechanical/Y-3007",
            "mechanical/Y-3001",
        ),
        formula=_formula,
    )
)
