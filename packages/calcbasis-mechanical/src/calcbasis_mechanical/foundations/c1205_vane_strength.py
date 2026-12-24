"""mechanical/C-1205 — Undrained strength from a vane test or an unconfined compression test."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import gec5, is4434, positive, statics, zero

CALC_ID = "mechanical/C-1205"
SCOPE = "Correlations and rules of soil mechanics that are not tied to one code. Regional codes may set other values."


def _formula(v, ctx):
    torque, pressed = v["torque"], v["unconfined_strength"]
    if (torque is None) == (pressed is None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give torque or unconfined_strength, one of the two.",
            hint="torque belongs to the vane test and unconfined_strength to the compression test.",
        )
    if torque is None:
        result = {"undrained_strength": pressed / 2.0, "correction": 1.0, "design_strength": pressed / 2.0}
        if v["remoulded_unconfined"] is not None:
            result["sensitivity"] = pressed / v["remoulded_unconfined"]
        return result
    d = v["vane_diameter"]
    if d is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a vane test needs vane_diameter.",
            hint="Common vanes are 50, 65 and 75 mm wide and twice as high.",
        )
    height = 2.0 * d if v["vane_height"] is None else v["vane_height"]
    d, height = d / 1000.0, height / 1000.0
    constant = math.pi * (d**2 * height / 2.0 + d**3 / 6.0)
    net = torque - v["rod_torque"]
    if net <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the rod friction uses up the whole torque.",
            hint="rod_torque is measured with the rods alone and must be below torque.",
        )
    strength = net / constant / 1000.0
    result = {"vane_constant": 1e6 * constant, "undrained_strength": strength}
    if v["remoulded_torque"] is not None:
        rest = v["remoulded_torque"] - v["rod_torque"]
        if rest <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the remoulded torque is not above the rod friction.",
                hint="Both are read at the same gauge.",
            )
        result["remoulded_strength"] = rest / constant / 1000.0
        result["sensitivity"] = net / rest
    if v["plasticity_index"] is None:
        ctx.warn(
            "not_corrected",
            "Without plasticity_index the vane strength is not corrected. In plastic clay it is too high for design.",
        )
    else:
        factor = min(2.5 * v["plasticity_index"] ** -0.3, 1.1)
        result["correction"], result["design_strength"] = factor, factor * strength
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Undrained strength from a vane test or an unconfined compression test",
        version="1.0.0",
        summary="Undrained strength of clay from the torque of a field vane or from the unconfined compressive strength, its sensitivity, and the design value after the correction for plasticity.",
        keywords=(
            "vane shear test",
            "field vane",
            "undrained shear strength",
            "Bjerrum correction",
            "sensitivity",
            "unconfined compression",
            "torque",
            "十字板剪切试验",
            "不排水抗剪强度",
            "灵敏度",
            "无侧限抗压强度",
            "Bjerrum修正",
            "塑性指数修正",
            "IS 4434",
        ),
        inputs=(
            positive("torque", "Largest torque at the vane.", "N*m", "T_max", False),
            zero(
                "rod_torque",
                "Torque from the friction of the rods.",
                "N*m",
                "T_rod",
                "the rods run in a sleeve or have a slip coupling",
            ),
            positive("remoulded_torque", "Largest torque after ten quick turns.", "N*m", "T_r", False),
            positive("vane_diameter", "Overall diameter of the vane.", "mm", "D", False),
            positive("vane_height", "Height of the vane. Without it, twice the diameter.", "mm", "H", False),
            positive("plasticity_index", "Plasticity index of the clay, for the correction.", "percent", "I_p", False),
            positive(
                "unconfined_strength", "Unconfined compressive strength of an undisturbed sample.", "kPa", "q_u", False
            ),
            positive(
                "remoulded_unconfined",
                "Unconfined compressive strength of the same clay after remoulding at the same water content.",
                "kPa",
                "q_r",
                False,
            ),
        ),
        outputs=(
            Output("undrained_strength", "Undrained strength from the test.", "kPa", "s_u"),
            Output("correction", "Correction factor.", "1", "μ"),
            Output("design_strength", "Undrained strength for design.", "kPa", "s_d"),
            Output("sensitivity", "Sensitivity: undisturbed over remoulded strength.", "1", "S_t"),
            Output("remoulded_strength", "Remoulded strength from the vane.", "kPa", "s_r"),
            Output("vane_constant", "Vane constant: torque per strength.", "cm**3", "K_v"),
        ),
        formulas=(
            "K_v = π·(D²·H/2 + D³/6)",
            "s_u = (T_max − T_rod)/K_v, s_r = (T_r − T_rod)/K_v",
            "S_t = s_u/s_r, or q_u/q_r",
            "μ = 2.5·I_p^(−0.3) ≤ 1.1, s_d = μ·s_u",
            "unconfined compression: s_u = q_u/2, μ = 1",
        ),
        assumptions=(
            "The clay is saturated and does not drain during the test.",
            "The vane has square ends, and the strength is the same on the top, the bottom and the side of the cylinder.",
            "The unconfined test follows from the Mohr circle with zero friction.",
        ),
        limitations=(
            SCOPE,
            "The correction allows for the speed of the test and for the direction of shear. The data behind it scatter widely.",
            "Shells, stones, roots and fissures spoil a vane test.",
            "An unconfined test on a disturbed or fissured sample gives a strength that is too low.",
        ),
        sources=(
            gec5("4.8, 5.6, Equations 14, 16 and 65", "Vane formula, sensitivity and correction for plasticity."),
            is4434("5.2", "Vane formula for any height."),
            statics,
        ),
        related=(
            "mechanical/C-1201",
            "mechanical/C-2201",
            "mechanical/C-1204",
        ),
        formula=_formula,
    )
)
