"""mechanical/Z-4203 — stepped splice of a fabric belt: length, strength and safety."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SPLICE, scope_error

CALC_ID = "mechanical/Z-4203"


def _formula(v, ctx):
    plies, width, step = v["plies"], v["belt_width"], v["step_length"]
    share = v["strength_share"]
    if plies < 2.0:
        raise scope_error(
            CALC_ID, "a stepped splice needs at least two plies.", "Single ply belts get finger or overlap splices."
        )
    if share is None:
        share = (plies - 1.0) / plies
    overlap = (plies - 1.0) * step
    strength = share * v["belt_strength"] * width / 1000.0
    out = {
        "splice_length": overlap + width * math.tan(math.radians(v["bias_angle"])),
        "belt_allowance": overlap,
        "share_left": share,
        "splice_strength": strength,
        "running_safety": strength / v["running_tension"],
        "shear_stress": 1000.0 * v["running_tension"] / (plies * width * step),
        "shear_at_break": v["belt_strength"] / (plies * step),
    }
    if v["starting_tension"] is not None:
        out["starting_safety"] = strength / v["starting_tension"]
        if v["starting_tension"] < v["running_tension"]:
            ctx.warn("start_below_running", "The starting tension is below the running tension: check both.")
    if out["running_safety"] < 1.0:
        ctx.warn("splice_fails", "The tension is above the strength of the splice.")
    elif v["needed_safety"] is not None and out["running_safety"] < v["needed_safety"] * (1.0 - 1e-12):
        ctx.warn("safety_too_low", "The safety is below the wanted value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stepped splice of a fabric belt: length, strength and safety",
        version="1.0.0",
        summary="Length and lost belt of a stepped, biased splice, the strength left by the cut plies, the shear stress in the rubber of the steps, and the safety when running and starting.",
        keywords=(
            "belt splice",
            "vulcanized splice",
            "step length",
            "splice efficiency",
            "splice strength",
            "bias angle",
            "硫化接头",
            "接头强度",
            "阶梯接头",
            "接头长度",
            "斜角",
        ),
        inputs=(
            Param("belt_width", "Width of the belt.", unit="mm", symbol="B", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "belt_strength",
                "Rated tensile strength of the belt.",
                unit="N/mm",
                symbol="S_T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("plies", "Number of plies.", symbol="n", hard_min=1.0, whole=True, hard_max=20.0),
            Param("step_length", "Length of one step.", unit="mm", symbol="l_s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bias_angle",
                "Angle of the splice against a cut straight across.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="straight cut",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "strength_share",
                "Strength of the splice over that of the belt; left out, one ply is counted as lost.",
                symbol="k_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "running_tension",
                "Greatest belt tension when running.",
                unit="kN",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "starting_tension",
                "Greatest belt tension when starting.",
                unit="kN",
                symbol="T_A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "needed_safety",
                "Least safety when running.",
                symbol="S_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("splice_length", "Length of the splice along the belt.", "mm", "L_s"),
            Output("belt_allowance", "Belt length used up by the overlap.", "mm", "L_v"),
            Output("share_left", "Strength of the splice over that of the belt.", "1", "k_u"),
            Output("splice_strength", "Strength of the splice.", "kN", "F_s"),
            Output("running_safety", "Safety when running.", "1", "S"),
            Output("starting_safety", "Safety when starting.", "1", "S_A"),
            Output("shear_stress", "Shear stress in the rubber of a step when running.", "MPa", "τ"),
            Output("shear_at_break", "Shear stress there when the plies reach their strength.", "MPa", "τ_B"),
        ),
        formulas=(
            "L_v = (n − 1)·l_s, L_s = L_v + B·tan β",
            "k_u = (n − 1)/n, F_s = k_u·S_T·B",
            "S = F_s/T, τ = T/(n·B·l_s)",
        ),
        assumptions=(
            "All plies carry the same force, and each step passes the force of one ply.",
            "The strength of the belt is spread evenly over its plies.",
        ),
        limitations=(
            "Fatigue at the pulleys, heat and poor work lower the strength: a tested value can be given as strength_share.",
            "Finger splices, mechanical fasteners and steel cord splices have other rules.",
            "The step length must come from the belt maker or the splicing code; no value is suggested here.",
        ),
        sources=(SPLICE,),
        related=(
            "mechanical/Z-3001",
            "mechanical/Z-4210",
            "mechanical/Z-2108",
        ),
        formula=_formula,
    )
)
