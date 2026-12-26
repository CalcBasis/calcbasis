"""mechanical/Y-5103 — force for bottoming and coining a bend."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BEND_PRESSURE, scope_error

CALC_ID = "mechanical/Y-5103"


def _formula(v, ctx):
    area = v["pressed_width"] * v["bend_length"]
    force = v["unit_pressure"] * area / 1000.0
    total = force + v["blankholder_force"]
    out = {"bottoming_force": force, "total_force": total, "area": area / 100.0}
    if v["press_force"] is not None:
        free = v["press_force"] - v["blankholder_force"]
        if free <= 0.0:
            raise scope_error(CALC_ID, "pads and springs take the whole force of the press.", "Take a larger press.")
        out["press_use"] = 100.0 * total / v["press_force"]
        out["available_pressure"] = 1000.0 * free / area
        out["longest_bend"] = 1000.0 * free / (v["unit_pressure"] * v["pressed_width"])
        if total > v["press_force"] * (1.0 + 1e-9):
            ctx.warn("press_too_small", "The press does not reach the unit pressure over this length.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Force for bottoming and coining a bend",
        version="1.0.0",
        summary="Force to press a bend flat between punch and die from the area seen along the stroke and the unit pressure, the pressure that a press can give, and the longest bend it can coin.",
        keywords=(
            "bottoming",
            "coining",
            "bending force",
            "unit pressure",
            "校正弯曲",
            "校正力",
            "单位压力",
            "镦压弯曲",
        ),
        inputs=(
            Param(
                "pressed_width",
                "Width of the pressed area across the bend, as seen along the stroke.",
                unit="mm",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("bend_length", "Length of the bend.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "unit_pressure",
                "Unit pressure for the material and thickness, from the table of your handbook or from a trial.",
                unit="MPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "blankholder_force",
                "Force of pads and springs that act at the same time.",
                unit="kN",
                symbol="F_s",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "press_force",
                "Force of the press.",
                unit="kN",
                symbol="F_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bottoming_force", "Force on the bend.", "kN", "F_c"),
            Output("total_force", "Force with pads and springs.", "kN", "F_t"),
            Output("area", "Pressed area along the stroke.", "cm**2", "A"),
            Output("press_use", "Share of the force of the press.", "percent", "u_F"),
            Output("available_pressure", "Unit pressure that the press can give.", "MPa", "p_x"),
            Output("longest_bend", "Longest bend at the wanted pressure.", "mm", "b_x"),
        ),
        formulas=(
            "F_c = p·w·b/1000",
            "F_t = F_c + F_s",
            "p_x = 1000·(F_p − F_s)/(w·b)",
        ),
        assumptions=("The pressure is the same over the whole area.",),
        limitations=(
            "The force shoots up in the last hundredths of a millimetre: a thicker sheet or a wrong shut height can overload the press many times over.",
            "Do not add the force of free bending; it is far smaller and comes earlier in the stroke.",
        ),
        sources=(BEND_PRESSURE,),
        related=(
            "mechanical/Y-5101",
            "mechanical/Y-5108",
            "mechanical/Y-6010",
        ),
        formula=_formula,
    )
)
