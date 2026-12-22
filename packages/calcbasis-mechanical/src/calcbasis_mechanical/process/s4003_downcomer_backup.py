"""mechanical/S-4003 — downcomer backup and residence time."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import NPTEL_TRAY, positive
from .s4004_tray_pressure_drop import weir_crest

CALC_ID = "mechanical/S-4003"


def _formula(v, ctx):
    ql = v["liquid_flow"] / 3600.0
    apron = v["apron_clearance"] / 1000.0 * v["weir_length"]
    narrow = min(apron, v["downcomer_area"])
    loss = 166.0 * (ql / narrow) ** 2
    crest = weir_crest(ql, v["weir_length"])
    backup = v["weir_height"] + crest + v["tray_head"] + loss
    limit = 0.5 * (v["tray_spacing"] + v["weir_height"])
    residence = v["downcomer_area"] * backup / 1000.0 / ql
    if backup > limit:
        ctx.warn("downcomer_flooding", "The froth in the downcomer may reach the tray above: the column floods.")
    if residence < 3.0:
        ctx.warn("short_residence", "Below 3 s vapour bubbles are carried down with the liquid.")
    return {
        "backup": backup,
        "backup_limit": limit,
        "utilization": backup / limit,
        "residence_time": residence,
        "downcomer_loss": loss,
        "weir_crest": crest,
        "apron_area": apron,
        "liquid_velocity": ql / v["downcomer_area"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Downcomer backup and residence time",
        version="1.0.0",
        summary=(
            "Height of clear liquid that builds up in the downcomer of a tray column, against half of the tray "
            "spacing plus the weir. With the time the liquid stays there to let go of its bubbles."
        ),
        keywords=(
            "downcomer backup",
            "downcomer flooding",
            "downcomer residence time",
            "apron clearance",
            "downcomer area",
            "tray hydraulics",
            "降液管液泛",
            "降液管停留时间",
            "降液管面积",
            "底隙高度",
            "降液管液层高度",
        ),
        inputs=(
            positive("liquid_flow", "Liquid flow over the tray.", "m**3/h", "Q_l"),
            positive("downcomer_area", "Cross-section of the downcomer.", "m**2", "A_d"),
            positive("weir_length", "Length of the outlet weir and of the apron.", "m", "l_w"),
            positive("weir_height", "Height of the outlet weir.", "mm", "h_w"),
            positive("apron_clearance", "Gap between the apron and the tray below.", "mm", "h_a"),
            positive("tray_head", "Total head loss of the tray as clear liquid (mechanical/S-4004).", "mm", "h_t"),
            positive("tray_spacing", "Distance between the trays.", "mm", "H_t"),
        ),
        outputs=(
            Output("backup", "Clear liquid in the downcomer.", "mm", "h_b"),
            Output("backup_limit", "Height allowed: half of tray spacing plus weir height.", "mm", "h_lim"),
            Output("utilization", "Backup over the height allowed.", "1", "x_b"),
            Output("residence_time", "Time of the liquid in the downcomer.", "s", "t_r"),
            Output("downcomer_loss", "Head loss under the apron.", "mm", "h_dc"),
            Output("weir_crest", "Height of the liquid above the weir.", "mm", "h_wc"),
            Output("apron_area", "Free area under the apron.", "m**2", "A_ap"),
            Output("liquid_velocity", "Velocity of the clear liquid in the downcomer.", "m/s", "v_d"),
        ),
        formulas=(
            "A_ap = h_a·l_w, A_m = min(A_ap; A_d)",
            "h_dc = 166·(Q_l/A_m)², Q_l in m³/s, in mm",
            "h_wc = 750·(Q_l/l_w)^(2/3), in mm",
            "h_b = h_w + h_wc + h_t + h_dc",
            "h_lim = (H_t + h_w)/2, x_b = h_b/h_lim",
            "t_r = A_d·h_b/Q_l, v_d = Q_l/A_d",
        ),
        assumptions=(
            ("The froth in the downcomer is taken at half the density of clear liquid, hence the limit of one half."),
            ("Straight apron as long as the weir."),
        ),
        limitations=(
            ("Foaming liquids need more room and more time than 3 s."),
            ("The density of the liquid does not enter: all heads are heights of the same liquid."),
        ),
        sources=(NPTEL_TRAY,),
        related=(
            "mechanical/S-4004",
            "mechanical/S-4001",
            "mechanical/S-4005",
        ),
        formula=_formula,
    )
)
