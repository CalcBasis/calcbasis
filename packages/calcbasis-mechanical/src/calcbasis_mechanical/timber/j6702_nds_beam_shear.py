"""mechanical/J-6702 — shear and notches in a wood beam (NDS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_SCOPE, missing, nds2024, scope_error

CALC_ID = "mechanical/J-6702"


def _notch_limit(kind: str, sawn: bool, depth: float) -> float:
    """Deepest notch that 4.4.3 and 5.4.5 permit."""
    if kind == "inner_compression_notch":
        return depth / 6.0 if sawn else 0.0
    if sawn:
        return depth / 4.0
    return min(depth / 10.0, 76.2) if kind == "tension_notch" else 0.4 * depth


def _area(v, depth: float) -> float:
    """Area up to this depth: a strip of the rectangle, or a segment of the circle."""
    if v["shape"] == "rectangle":
        return v["width"] * depth
    radius = v["depth"] / 2.0
    reach = radius - depth
    return radius**2 * math.acos(reach / radius) - reach * math.sqrt(max(radius**2 - reach**2, 0.0))


def _formula(v, ctx):
    kind, depth, sawn = v["weakening"], v["depth"], v["material"] == "sawn"
    circle = v["shape"] == "circle"
    if not circle and v["width"] is None:
        raise missing(CALC_ID, "a rectangle needs width.", "Give the width of the beam.")
    if circle and kind not in ("none", "tension_notch"):
        raise scope_error(CALC_ID, "for round beams the code gives only a notch in the tension face.", "Test it.")
    strength = v["shear_strength"] * (1.0 if sawn or kind == "none" else 0.72)
    whole = v["shear_strength"] * _area(v, depth) * (3.0 / 4.0 if circle else 2.0 / 3.0)
    left, force = depth, 1000.0 * v["shear_force"]
    if kind == "none":
        capacity = whole
        force = max(force - v["uniform_load"] * depth, 0.0)
    elif kind == "connection":
        left = v["effective_depth"]
        if left is None or v["end_distance"] is None:
            raise missing(CALC_ID, "a connection needs effective_depth and end_distance.", "Give both.")
        if left > depth:
            raise scope_error(CALC_ID, "effective_depth is above the depth.", "Measure it from the unloaded edge.")
        near = (left / depth) ** 2 if v["end_distance"] < 5.0 * depth else 1.0
        capacity = 2.0 / 3.0 * strength * _area(v, left) * near
    else:
        notch = v["notch_depth"]
        if notch is None:
            raise missing(CALC_ID, "a notch needs notch_depth.", "Give its depth.")
        if notch >= depth:
            raise scope_error(CALC_ID, "the notch cuts the beam through.", "Give a notch below the depth.")
        if notch > _notch_limit(kind, sawn, depth) * (1.0 + 1e-9):
            ctx.warn("deep_notch", "The code does not permit a notch this deep here.")
        left = depth - notch
        if kind == "tension_notch":
            capacity = 2.0 / 3.0 * strength * _area(v, left) * (left / depth) ** 2
        elif kind == "inner_compression_notch":
            capacity = 2.0 / 3.0 * strength * _area(v, left)
        else:
            if v["notch_length"] is None:
                raise missing(CALC_ID, "a compression notch needs notch_length.", "Give its length.")
            counted = depth - notch / left * min(v["notch_length"], left)
            capacity = 2.0 / 3.0 * strength * _area(v, counted)
    if force > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The shear force is above the design shear.")
    return {
        "utilization": force / capacity,
        "design_shear": capacity / 1000.0,
        "counted_shear": force / 1000.0,
        "shear_stress": force / _area(v, left) * (4.0 / 3.0 if circle and kind == "none" else 1.5),
        "remaining_depth": left,
        "notch_ratio": capacity / whole,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear and notches in a wood beam (NDS)",
        version="1.0.0",
        summary="Design shear of a rectangular or round wood beam, whole, notched at its lower or upper face, or hung from bolts, against the shear force.",
        keywords=(
            "shear",
            "notch",
            "end notch",
            "tension face",
            "compression face",
            "bolted hanger",
            "effective depth",
            "受剪",
            "切口",
            "端部切口",
            "有效高度",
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
                "shape",
                "rectangle or circle.",
                kind="choice",
                choices=("rectangle", "circle"),
                required=False,
                default="rectangle",
                default_reason="a sawn beam",
            ),
            Param(
                "width",
                "Width of the beam. Not for a circle.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("depth", "Depth or diameter.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shear_strength",
                "Adjusted shear design value, for glulam without C_vr.",
                unit="MPa",
                symbol="F_v'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("shear_force", "Shear force at the face of the support.", unit="kN", symbol="V", hard_min=0.0),
            Param(
                "uniform_load",
                "Even load on the upper face. The part within one depth of the support is left out for a whole beam.",
                unit="kN/m",
                symbol="w",
                required=False,
                default=0.0,
                default_reason="the shear force counts in full",
                hard_min=0.0,
            ),
            Param(
                "weakening",
                "none. tension_notch: lower face at a support. compression_notch: upper face at a support. inner_compression_notch: upper face away from the end. connection: hung from bolts, lag screws or rings.",
                kind="choice",
                choices=("none", "tension_notch", "compression_notch", "inner_compression_notch", "connection"),
                required=False,
                default="none",
                default_reason="a whole beam",
            ),
            Param(
                "notch_depth",
                "Depth of the notch.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "notch_length",
                "Length of a compression notch from the inner edge of the support.",
                unit="mm",
                symbol="e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_depth",
                "Connection: depth less the distance from the unloaded edge to the nearest fastener.",
                unit="mm",
                symbol="d_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_distance",
                "Connection: distance to the end of the beam.",
                unit="mm",
                symbol="l_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "material",
                "sawn or glulam.",
                kind="choice",
                choices=("sawn", "glulam"),
                required=False,
                default="sawn",
                default_reason="sawn lumber",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("design_shear", "Adjusted design shear.", "kN", "V_r"),
            Output("counted_shear", "Shear force that counts.", "kN", "V_d"),
            Output("shear_stress", "Shear stress in the depth that is left, without the notch effect.", "MPa", "f_v"),
            Output("remaining_depth", "Depth that is left.", "mm", "d_n"),
            Output("notch_ratio", "Design shear over that of the whole beam.", "1", "r"),
        ),
        formulas=(
            "whole: V_r = 2/3·F_v'·b·d, circle: 3/4·F_v'·A",
            "tension notch: V_r = 2/3·F_v'·b·d_n·(d_n/d)²",
            "tension notch in a circle: V_r = 2/3·F_v'·A_n·(d_n/d)²",
            "compression notch: V_r = 2/3·F_v'·b·(d - e·(d - d_n)/d_n), e ≤ d_n",
            "connection: V_r = 2/3·F_v'·b·d_e·(d_e/d)², without the square from 5·d off the end",
            "glulam at a notch, taper or connection: F_v' times C_vr = 0.72",
        ),
        assumptions=(
            "The beam rests with its full width on the support, and the even load acts on the opposite face.",
        ),
        limitations=(
            NDS_SCOPE,
            "A single load within one depth of the support may count with x/d of its value; take that off the shear force yourself.",
            "Notches in the lower face away from the ends are not permitted in timber 3 1/2 in thick or more.",
        ),
        sources=(
            nds2024(
                "3.4, 4.4.3, 5.3.10, 5.4.5", "Shear, notches, connections and their limits, with the errata of 2026."
            ),
        ),
        related=(
            "mechanical/J-6701",
            "mechanical/J-6705",
            "mechanical/J-5203",
        ),
        formula=_formula,
    )
)
