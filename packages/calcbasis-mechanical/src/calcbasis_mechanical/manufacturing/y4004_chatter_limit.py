"""mechanical/Y-4004 — regenerative chatter: greatest stable width of cut."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CHATTER, bisect, scope_error

CALC_ID = "mechanical/Y-4004"


def _width(r: float, zeta: float) -> float:
    """Chip width at the limit in units of k/(μ·K_s), for a frequency ratio above 1."""
    x = r * r - 1.0
    return (x * x + (2.0 * zeta * r) ** 2) / (2.0 * x)


def _waves(r: float, zeta: float, natural_waves: float) -> float:
    """Waves in one turn less the phase shift; it rises with the frequency."""
    phase = math.atan2(-2.0 * zeta * r, 1.0 - r * r)
    return natural_waves * r - (3.0 * math.pi + 2.0 * phase) / (2.0 * math.pi)


def _formula(v, ctx):
    zeta, natural, rpm = v["damping_ratio"], v["natural_frequency"], v["spindle_speed"]
    scale = v["stiffness"] * 1000.0 / (v["direction_factor"] * v["specific_force"])
    out = {
        "safe_width": 2.0 * zeta * (1.0 + zeta) * scale,
        "safe_frequency": natural * math.sqrt(1.0 + 2.0 * zeta),
    }
    limit = out["safe_width"]
    if rpm is not None:
        waves = 60.0 * natural / rpm
        if waves > 1.0e6 or waves < 1.0e-3:
            raise scope_error(CALC_ID, "speed and frequency do not fit together.", "Check their units.")
        middle = _waves(math.sqrt(1.0 + 2.0 * zeta), zeta, waves)
        best = None
        for lobe in (math.floor(middle), math.floor(middle) + 1):
            low, high = 1.0, 2.0
            if lobe < 0 or _waves(1.0, zeta, waves) >= lobe:
                continue
            while _waves(high, zeta, waves) < lobe:
                high *= 2.0
            r = bisect(lambda x, j=lobe: _waves(x, zeta, waves) - j, low, high)
            if r > 1.0 and (best is None or _width(r, zeta) < best[0]):
                best = (_width(r, zeta), r, lobe)
        limit = best[0] * scale
        out |= {"limit_width": limit, "chatter_frequency": best[1] * natural, "lobe": best[2]}
        if waves > 10.0:
            ctx.warn(
                "many_waves", "More than 10 waves in a turn: the lobes are so close that only the safe width counts."
            )
    if v["chip_width"] is not None:
        out["width_use"] = v["chip_width"] / limit
        if out["width_use"] > 1.0:
            ctx.warn("chatter", "The chip is wider than the limit: expect chatter.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Regenerative chatter: greatest stable width of cut",
        version="1.0.0",
        summary="Largest chip width without chatter for a structure with one natural frequency, both at any speed and at one spindle speed, with the chatter frequency and the lobe.",
        keywords=(
            "chatter",
            "stability lobe",
            "regenerative chatter",
            "limiting width of cut",
            "颤振",
            "稳定性叶瓣图",
            "极限切宽",
            "切削振动",
        ),
        inputs=(
            Param(
                "natural_frequency",
                "Natural frequency of the most flexible part, in the direction across the cut surface.",
                unit="Hz",
                symbol="f_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffness",
                "Static stiffness of that mode.",
                unit="N/um",
                symbol="k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "damping_ratio",
                "Damping ratio, about 0.02 to 0.05 for machine structures.",
                symbol="ζ",
                hard_max=0.7,
                hard_min=1e-06,
            ),
            Param(
                "specific_force",
                "Specific cutting force.",
                unit="MPa",
                symbol="K_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "direction_factor",
                "Share of the cutting force that acts along the vibration, times the share of the vibration that changes the chip.",
                symbol="μ",
                required=False,
                default=1.0,
                default_reason="force and vibration square to the cut surface",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spindle_speed",
                "Spindle speed of the work or of a tool with one edge.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chip_width",
                "Chip width planned.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("safe_width", "Largest chip width that is stable at every speed.", "mm", "b_0"),
            Output("safe_frequency", "Chatter frequency at that limit.", "Hz", "f_0"),
            Output("limit_width", "Largest stable chip width at the given speed.", "mm", "b_n"),
            Output("chatter_frequency", "Chatter frequency at the given speed.", "Hz", "f_c"),
            Output("lobe", "Number of whole waves left on the surface in one turn.", "1", "j"),
            Output("width_use", "Planned width over the limit.", "1", "u_b"),
        ),
        formulas=(
            "b_0 = 2·k·ζ·(1 + ζ)/(μ·K_s), f_0 = f_n·√(1 + 2·ζ)",
            "G = 1/(k·(1 − r² + 2·i·ζ·r)), r = f_c/f_n",
            "b_n = −1/(2·μ·K_s·Re G)",
            "60·f_c/n = j + ε/(2·π), ε = 3·π + 2·arg G",
        ),
        assumptions=(
            "One mode of vibration governs and its damping is viscous.",
            "Each turn cuts the surface left by the turn before, as in turning, boring and plunge cuts.",
            "The cutting force is in proportion to the chip area and has no delay of its own.",
        ),
        limitations=(
            "Rubbing on the flank damps vibration at low cutting speed, so the real limit is higher there.",
            "Milling with several teeth needs the average direction of the forces and the number of teeth in the cut.",
            "Stiffness and damping should come from a hammer test at the tool tip.",
        ),
        sources=(CHATTER,),
        related=(
            "mechanical/Y-4001",
            "mechanical/Y-2007",
            "mechanical/Y-1201",
        ),
        formula=_formula,
    )
)
