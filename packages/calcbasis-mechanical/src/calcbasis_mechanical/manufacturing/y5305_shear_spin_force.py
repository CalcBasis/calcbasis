"""mechanical/Y-5305 — shear spinning: roller force and power."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SINE_LAW, SPIN_WORK, cot, need

CALC_ID = "mechanical/Y-5305"


def _formula(v, ctx):
    angle = math.radians(v["half_angle"])
    force = (
        (1.0 + v["friction_share"]) * v["flow_stress"] * v["thickness"] * v["feed"] * math.cos(angle) / math.sqrt(3.0)
    )
    out = {
        "wall_thickness": v["thickness"] * math.sin(angle),
        "strain": cot(angle) / math.sqrt(3.0),
        "tangential_force": force,
    }
    if v["diameter"] is not None:
        out["torque"] = force * v["diameter"] / 2000.0
        if v["spindle_speed"] is not None:
            out["power"] = out["torque"] * v["spindle_speed"] * 2.0 * math.pi / 60000.0
    elif v["spindle_speed"] is not None:
        need(CALC_ID, v, ("diameter",), "the power")
    if v["half_angle"] < 15.0:
        ctx.warn("steep_cone", "Cones with a half angle below about 15° are usually spun in more than one pass.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear spinning: roller force and power",
        version="1.0.0",
        summary="Force of the roller along the circumference, torque and power when a cone is shear spun, from the work of the shear.",
        keywords=(
            "shear spinning",
            "flow turning",
            "spinning force",
            "roller force",
            "cone spinning",
            "剪切旋压",
            "旋压力",
            "锥形件旋压",
            "旋轮",
        ),
        inputs=(
            Param(
                "thickness", "Thickness of the blank.", unit="mm", symbol="t_0", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "half_angle",
                "Half of the cone angle, from the axis to the wall.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
            ),
            Param(
                "feed",
                "Feed along the wall per turn.",
                unit="mm/rev",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_stress",
                "Mean flow stress of the sheet over the strain.",
                unit="MPa",
                symbol="σ_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction_share",
                "Extra work for friction and bending.",
                symbol="k_f",
                required=False,
                default=0.0,
                default_reason="none; add it from a trial",
                hard_min=0.0,
            ),
            Param(
                "diameter",
                "Diameter at the roller, for the torque.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spindle_speed",
                "Spindle speed.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("wall_thickness", "Thickness of the wall.", "mm", "t"),
            Output("strain", "Effective strain.", "1", "ε"),
            Output("tangential_force", "Force along the circumference.", "N", "F_t"),
            Output("torque", "Torque of the spindle.", "N*m", "T"),
            Output("power", "Power at the roller.", "kW", "P"),
        ),
        formulas=(
            "t = t_0·sin α, ε = cot α/√3",
            "F_t = (1 + k_f)·σ_f·ε·t·f = (1 + k_f)·σ_f·t_0·f·cos α/√3",
            "P = F_t·π·d·n",
        ),
        assumptions=(
            "The sheet is sheared along the axis, so each ring keeps its diameter.",
            "The work of the shear equals the work of the tangential force.",
        ),
        limitations=(
            "The roller pushes far harder square to the wall and along it than around it: this force sizes the drive, not the frame.",
            "The flow stress must be the mean over the strain; see mechanical/Y-5404.",
        ),
        sources=(
            SPIN_WORK,
            SINE_LAW,
        ),
        related=(
            "mechanical/Y-5304",
            "mechanical/Y-5404",
            "mechanical/Y-5303",
        ),
        formula=_formula,
    )
)
