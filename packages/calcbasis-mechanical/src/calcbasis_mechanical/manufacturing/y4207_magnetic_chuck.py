"""mechanical/Y-4207 — holding force of a magnetic chuck."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MAGNET, need

CALC_ID = "mechanical/Y-4207"


MU_0 = 4.0e-7 * math.pi


def _formula(v, ctx):
    flux, out = v["flux_density"], {}
    if v["pole_width"] is not None or v["work_thickness"] is not None:
        need(CALC_ID, v, ("pole_width", "work_thickness"), "the check of thin work")
        out["full_thickness"] = flux * v["pole_width"] / (2.0 * v["saturation"])
        flux = min(flux, 2.0 * v["saturation"] * v["work_thickness"] / v["pole_width"])
        if flux < v["flux_density"] * (1.0 - 1e-9):
            ctx.warn(
                "thin_work", "The work is too thin to carry the flux of the poles: take a chuck with narrower poles."
            )
    pressure = flux**2 / (2.0 * MU_0) / 1.0e6
    pull = pressure * 100.0 * v["contact_area"] * v["pole_share"]
    out |= {"pull": pull, "pressure": pressure, "used_flux": flux, "side_hold": v["friction_coefficient"] * pull}
    if v["side_force"] is not None:
        out["safety"] = out["side_hold"] / v["side_force"]
        if out["safety"] < v["wanted_safety"] * (1.0 - 1e-9):
            ctx.warn("work_may_slide", "The friction does not hold the side force with the safety wanted: add stops.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Holding force of a magnetic chuck",
        version="1.0.0",
        summary="Pull of a magnetic chuck from the flux density and the area of the poles, the limit for thin work that is saturated, and the side force it can hold by friction.",
        keywords=(
            "magnetic chuck",
            "holding force",
            "flux density",
            "surface grinding",
            "磁力吸盘",
            "电磁吸盘",
            "吸力",
            "保持力",
            "平面磨",
        ),
        inputs=(
            Param(
                "flux_density",
                "Flux density at the poles with the work in place.",
                unit="T",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "contact_area",
                "Area of the work on the chuck.",
                unit="cm**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pole_share",
                "Share of this area that lies on poles.",
                symbol="s",
                required=False,
                default=1.0,
                default_reason="the whole area",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "pole_width",
                "Width of one pole, for the check of thin work.",
                unit="mm",
                symbol="w_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_thickness",
                "Thickness of the work.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "saturation",
                "Flux density at which the work is saturated.",
                unit="T",
                symbol="B_s",
                required=False,
                default=1.6,
                default_reason="low carbon steel, rounded down",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction_coefficient",
                "Friction between work and chuck.",
                symbol="μ",
                required=False,
                default=0.1,
                default_reason="ground, wet steel, low value",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_force",
                "Side force of the cut.",
                unit="N",
                symbol="F_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_safety",
                "Safety against sliding that is wanted.",
                symbol="S_x",
                required=False,
                default=2.0,
                default_reason="usual for clamping",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pull", "Pull of the chuck.", "N", "F_m"),
            Output("pressure", "Pull over the pole area.", "MPa", "p_m"),
            Output("used_flux", "Flux density after the limit of thin work.", "T", "B_u"),
            Output("side_hold", "Side force at which the work slides.", "N", "F_h"),
            Output("safety", "This over the side force of the cut.", "1", "S"),
            Output("full_thickness", "Thickness from which the work takes the whole flux.", "mm", "t_f"),
        ),
        formulas=(
            "p_m = B_u²/(2·μ_0)",
            "B_u = min(B, 2·B_s·t/w_p)",
            "F_m = p_m·A·s, F_h = μ·F_m",
            "t_f = B·w_p/(2·B_s)",
        ),
        assumptions=(
            "The flux is even over the poles and leaves half to each side into the work.",
            "Leakage beside the poles is left out.",
        ),
        limitations=(
            "An air gap from rust, scale, warp or roughness lowers the flux density strongly: measure it with the work or use the value of the maker for that gap.",
            "Stainless austenitic steel, brass and aluminium are not held at all.",
        ),
        sources=(MAGNET,),
        related=(
            "mechanical/Y-4205",
            "mechanical/Y-4201",
            "mechanical/Y-3001",
        ),
        formula=_formula,
    )
)
