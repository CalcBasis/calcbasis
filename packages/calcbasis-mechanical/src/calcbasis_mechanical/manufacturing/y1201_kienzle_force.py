"""mechanical/Y-1201 — specific cutting force and cutting force (Kienzle)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ISCAR, KC1, MC, POWER, RAKE, WEAR, specific_force

CALC_ID = "mechanical/Y-1201"


def _formula(v, ctx):
    h = v["chip_thickness"]
    kc = specific_force(v["unit_cutting_force"], v["thickness_exponent"], h, v["rake_angle"], v["force_factor"])
    if not 0.03 <= h <= 2.5:
        ctx.warn(
            "outside_usual_thickness",
            "The power law was fitted to chips of ordinary thickness; below 0.03 mm the force on the edge rounding "
            "makes the real value higher.",
        )
    force = kc * h * v["chip_width"]
    out = {"specific_force": kc, "chip_area": h * v["chip_width"], "cutting_force": force}
    if v["cutting_speed"] is not None:
        out["power"] = force * v["cutting_speed"] / 60000.0
    if v["diameter"] is not None:
        out["torque"] = force * v["diameter"] / 2000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Specific cutting force and cutting force (Kienzle)",
        version="1.0.0",
        summary="Specific cutting force of a material at the real chip thickness, corrected for rake angle and wear, and the cutting force, torque and power of a single edge.",
        keywords=(
            "Kienzle",
            "specific cutting force",
            "kc1.1",
            "unit cutting force",
            "cutting force",
            "单位切削力",
            "切削力公式",
            "比切削力",
            "主切削力",
        ),
        inputs=(
            KC1,
            MC,
            Param(
                "chip_thickness",
                "Uncut chip thickness; in milling the mean thickness.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chip_width", "Length of edge in the cut.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            RAKE,
            WEAR,
            Param(
                "cutting_speed",
                "Cutting speed.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter",
                "Diameter at which the edge cuts, for the torque.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("specific_force", "Specific cutting force at this thickness.", "MPa", "k_c"),
            Output("chip_area", "Area of cut.", "mm**2", "A"),
            Output("cutting_force", "Force in the direction of the cutting speed.", "N", "F_c"),
            Output("power", "Cutting power.", "kW", "P_c"),
            Output("torque", "Torque about the axis of rotation.", "N*m", "M_c"),
        ),
        formulas=(
            "k_c = k_c1·h^(−m_c)·(1 − γ/100)·K",
            "F_c = k_c·b·h",
            "P_c = F_c·v_c/60000, M_c = F_c·D/2000",
        ),
        assumptions=(
            "The table value holds for a rake angle of 0°. Some makers state theirs for +6°; enter the difference as the rake angle then.",
            "Each degree of rake lowers the force by 1 %.",
        ),
        limitations=(
            "The values k_c1 and m_c of one material differ between makers by 10 % and more.",
            "Cutting speed has a small effect on the force that is not included.",
        ),
        sources=(
            ISCAR,
            POWER,
        ),
        related=(
            "mechanical/Y-1107",
            "mechanical/Y-1205",
            "mechanical/Y-2001",
            "mechanical/Y-2103",
        ),
        formula=_formula,
    )
)
