"""mechanical/J-6305 — notched end or bolted end of a glulam beam (GB/T 50708)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GLU_SCOPE, gb50708, missing, scope_error, wrong

CALC_ID = "mechanical/J-6305"


def _formula(v, ctx):
    case, width, left = v["case"], v["width"], v["remaining_depth"]
    round_ = v["section"] == "circle"
    if round_ and case != "tension_notch":
        raise wrong(CALC_ID, "the standard has a circle only for a notch on the stretched side.", "Use a rectangle.")
    depth = width if round_ else v["depth"]
    if depth is None:
        raise missing(CALC_ID, "a rectangle needs depth.", "Give the depth of the beam.")
    if left >= depth:
        raise scope_error(CALC_ID, "remaining_depth is not below the depth.", "Without a notch use J-6102.")
    if round_:
        radius = depth / 2.0
        turn = math.acos((radius - left) / radius)
        area = radius**2 * (turn - math.sin(turn) * math.cos(turn))
    else:
        area = width * left
    allowed = {"tension_notch": min(depth / 10.0, 75.0), "compression_notch": 0.4 * depth, "connection": None}[case]
    rise = 1.0
    if case == "compression_notch":
        reach = v["notch_reach"]
        if reach is None:
            raise missing(
                CALC_ID, "a notch on the pressed side needs notch_reach.", "Give 0 if it ends at the support."
            )
        if reach <= left:
            rise = left / (depth - reach * (depth - left) / left)
    elif case == "tension_notch" or v["support_distance"] < 5.0 * depth:
        rise = (depth / left) ** 2
    if allowed is not None and depth - left > allowed * (1.0 + 1e-9):
        ctx.warn("notch_too_deep", "The notch is deeper than the standard allows at a support.")
    stress = 1500.0 * v["force"] / area * rise
    use = stress / v["shear_strength"]
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The end of the beam can split.")
    out = {
        "utilization": use,
        "shear_stress": stress,
        "capacity": v["force"] / use,
        "rise": rise,
        "net_area": area,
    }
    if allowed is not None:
        out |= {"notch_depth": depth - left, "allowed_notch": allowed}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Notched end or bolted end of a glulam beam (GB/T 50708)",
        version="1.0.0",
        summary="Shear at the end of a glulam beam with a notch on the stretched or the pressed side, or where bolts or shear plates carry it.",
        keywords=(
            "notch",
            "notched beam",
            "end connection",
            "shear",
            "切口",
            "受拉侧切口",
            "受压侧切口",
            "连接处受剪",
            "圆形截面",
            "GB/T 50708",
            "glulam",
            "glued laminated timber",
            "胶合木",
            "木结构",
        ),
        inputs=(
            Param(
                "case",
                "tension_notch: notch on the stretched side. compression_notch: notch on the pressed side at a support. connection: fasteners carry the beam.",
                kind="choice",
                choices=("tension_notch", "compression_notch", "connection"),
            ),
            Param(
                "section",
                "rectangle, or circle for a round beam with a notch on the stretched side.",
                kind="choice",
                choices=("rectangle", "circle"),
                required=False,
                default="rectangle",
                default_reason="ordinary beam",
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "depth",
                "Depth of the beam, for a circle the diameter.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "remaining_depth",
                "Depth that is left at the notch. For a connection the depth less the distance from the unloaded edge to the bolt or to the near edge of the shear plate.",
                unit="mm",
                symbol="h_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "notch_reach",
                "Distance from the inner edge of the support to the end of a notch on the pressed side.",
                unit="mm",
                symbol="y_n",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "support_distance",
                "Distance from the inner edge of the support to the connection.",
                unit="mm",
                symbol="a",
                required=False,
                default=0.0,
                default_reason="connection at the end of the beam",
                hard_min=0.0,
            ),
            Param("force", "Design shear force.", unit="kN", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shear_strength",
                "Design shear strength.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("shear_stress", "Shear stress that counts.", "MPa", "τ"),
            Output("capacity", "Largest design shear force.", "kN", "V_R"),
            Output("rise", "Growth of the stress over that of the depth that is left.", "1", "k_h"),
            Output("net_area", "Area that is left.", "mm**2", "A_n"),
            Output("notch_depth", "Depth of the notch.", "mm", "h_c"),
            Output("allowed_notch", "Deepest notch that the standard allows here.", "mm", "h_lim"),
        ),
        formulas=(
            "tension side, connection within 5·h: τ = 3·V/(2·A_n)·(h/h_n)² ≤ f_v",
            "connection farther away: τ = 3·V/(2·b·h_n)",
            "compression side, y_n ≤ h_n: τ = 3·V/(2·b·(h - y_n·(h - h_n)/h_n))",
            "compression side, y_n > h_n: τ = 3·V/(2·b·h_n)",
            "h_lim = min(h/10, 75 mm) (tension side), 2·h/5 (compression side)",
        ),
        assumptions=("The shear force is that of all loads on the span for a notch on the pressed side.",),
        limitations=(
            GLU_SCOPE,
            "Notches are allowed only near the supports: on the stretched side up to l/3 long. Round the inner corner or cut it at a slant.",
            "A notch on the pressed side with a slanted cut takes its depth at the inner edge of the support.",
            "The fasteners themselves are checked with mechanical/J-7011.",
        ),
        sources=(gb50708("5.1.1, 5.1.7 to 5.1.9", "Equations 5.1.7-1 to 5.1.9-2."),),
        related=(
            "mechanical/J-6103",
            "mechanical/J-6102",
            "mechanical/J-7011",
            "mechanical/J-6410",
        ),
        formula=_formula,
    )
)
