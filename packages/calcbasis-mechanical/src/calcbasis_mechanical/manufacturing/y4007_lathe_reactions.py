"""mechanical/Y-4007 — forces on the centres and the bed of a lathe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, LATHE_STATICS, NPTEL_LATHE, need, scope_error

CALC_ID = "mechanical/Y-4007"


SADDLE = ("saddle_length", "saddle_width", "centre_height")


def _formula(v, ctx):
    main, axial, passive = v["cutting_force"], v["feed_force"], v["passive_force"]
    diameter, length = v["work_diameter"], v["work_length"]
    if v["tool_position"] > length:
        raise scope_error(CALC_ID, "the tool stands beyond the headstock centre.", "Keep x between 0 and L.")
    share = v["tool_position"] / length
    weight = v["work_mass"] * GRAVITY / 2.0
    turn = axial * diameter / (2.0 * length)
    up, side = main * (1.0 - share) - weight, passive * (1.0 - share) - turn
    out = {
        "headstock_vertical": main * share - weight,
        "headstock_horizontal": passive * share + turn,
        "headstock_axial": axial + v["preload"],
        "tailstock_vertical": up,
        "tailstock_horizontal": side,
        "tailstock_axial": v["preload"],
        "tailstock_radial": math.hypot(up, side),
    }
    if any(v[k] is not None for k in SADDLE):
        need(CALC_ID, v, SADDLE, "the saddle")
        width, height = v["saddle_width"], v["centre_height"]
        rear = main * (width - diameter) / (2.0 * width) - passive * height / width
        out |= {
            "front_guide": main * (width + diameter) / (2.0 * width) + passive * height / width,
            "rear_guide": rear,
            "saddle_pitch": axial * height / v["saddle_length"],
            "saddle_yaw": axial * diameter / (2.0 * v["saddle_length"]),
        }
        if rear < 0.0:
            ctx.warn(
                "rear_guide_lifts", "The cutting forces alone lift the rear guide: weight or keep plates must hold it."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Forces on the centres and the bed of a lathe",
        version="1.0.0",
        summary="Forces on headstock and tailstock centre of a lathe from the three cutting forces, the weight of the work and the place of the tool, and the forces of the saddle on the front and rear guide.",
        keywords=(
            "lathe",
            "tailstock",
            "headstock",
            "centre",
            "saddle",
            "bed",
            "reactions",
            "车床",
            "尾座",
            "顶尖",
            "床身",
            "受力分析",
            "导轨",
        ),
        inputs=(
            Param(
                "cutting_force",
                "Main cutting force, upwards on the work.",
                unit="N",
                symbol="F_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("feed_force", "Force along the axis, towards the headstock.", unit="N", symbol="F_a", hard_min=0.0),
            Param(
                "passive_force", "Force that pushes the work away from the tool.", unit="N", symbol="F_p", hard_min=0.0
            ),
            Param(
                "work_diameter", "Diameter at the tool.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "work_length",
                "Length between the centres.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tool_position", "Distance from the tailstock centre to the tool.", unit="mm", symbol="x", hard_min=0.0
            ),
            Param(
                "work_mass",
                "Mass of the work.",
                unit="kg",
                symbol="m",
                required=False,
                default=0.0,
                default_reason="light work",
                hard_min=0.0,
            ),
            Param(
                "preload",
                "Axial force with which the tailstock is tightened.",
                unit="N",
                symbol="K",
                required=False,
                default=0.0,
                default_reason="not given",
                hard_min=0.0,
            ),
            Param(
                "saddle_length",
                "Length of the saddle along the bed.",
                unit="mm",
                symbol="L_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "saddle_width",
                "Distance between front and rear guide.",
                unit="mm",
                symbol="B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "centre_height",
                "Height of the centres above the guides.",
                unit="mm",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("headstock_vertical", "Vertical force on the headstock centre, positive upwards.", "N", "V_h"),
            Output("headstock_horizontal", "Horizontal force on the headstock centre, away from the tool.", "N", "H_h"),
            Output("headstock_axial", "Axial force on the headstock.", "N", "A_h"),
            Output("tailstock_vertical", "Vertical force on the tailstock centre, positive upwards.", "N", "V_t"),
            Output("tailstock_horizontal", "Horizontal force on the tailstock centre, away from the tool.", "N", "H_t"),
            Output("tailstock_axial", "Axial force left on the tailstock centre.", "N", "A_t"),
            Output("tailstock_radial", "Resultant radial force on the tailstock centre.", "N", "R_t"),
            Output("front_guide", "Vertical force of the saddle on the guide on the side of the tool.", "N", "N_f"),
            Output("rear_guide", "Vertical force of the saddle on the other guide.", "N", "N_r"),
            Output(
                "saddle_pitch", "Pair of vertical forces at the ends of the saddle from the feed force.", "N", "N_p"
            ),
            Output("saddle_yaw", "Pair of horizontal forces at the ends of the saddle.", "N", "N_y"),
        ),
        formulas=(
            "V_h = F_c·x/L − m·g/2, V_t = F_c·(L − x)/L − m·g/2",
            "H_h = F_p·x/L + F_a·D/(2·L), H_t = F_p·(L − x)/L − F_a·D/(2·L)",
            "A_h = F_a + K, A_t = K",
            "N_f, N_r = F_c·(B ± D)/(2·B) ± F_p·H/B",
            "N_p = F_a·H/L_s, N_y = F_a·D/(2·L_s)",
        ),
        assumptions=(
            "The work is a stiff beam on two centres and the driver adds no side force.",
            "The tool rests at centre height on the side of the front guide.",
        ),
        limitations=(
            "Forces of the cut only; the weight of the saddle is not included.",
            "In the lesson the tailstock keeps the preload less the feed force; here the tailstock is taken as soft against the headstock, so it keeps its preload.",
        ),
        sources=(
            NPTEL_LATHE,
            LATHE_STATICS,
        ),
        related=(
            "mechanical/Y-2001",
            "mechanical/Y-2004",
            "mechanical/Y-2008",
        ),
        formula=_formula,
    )
)
