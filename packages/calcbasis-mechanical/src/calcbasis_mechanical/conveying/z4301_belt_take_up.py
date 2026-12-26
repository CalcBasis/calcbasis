"""mechanical/Z-4301 — take-up weight and travel of a belt conveyor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import PULLEY_LOAD, G, belt_code

CALC_ID = "mechanical/Z-4301"


def _formula(v, ctx):
    pull = 2.0 * v["belt_tension"]
    own = v["carriage_mass"] * G / 1000.0 if v["carriage"] == "hanging" else 0.0
    rope = (pull - own + v["friction_force"]) / v["rope_ratio"]
    if rope < 0.0:
        ctx.warn("heavy_carriage", "The pulley and its carriage alone pull harder than wanted; no weight is needed.")
        rope = 0.0
    out = {"counterweight": 1000.0 * rope / G, "pull": pull, "rope_force": rope}
    if (v["belt_length"] is None) != (v["stretch"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: the travel needs belt_length and stretch.", hint="Give both.")
    if v["belt_length"] is not None:
        out["elongation"] = v["stretch"] * v["belt_length"]
        out["reserve"] = 0.3 + 0.005 * v["belt_length"]
        out["travel"] = (out["elongation"] + out["reserve"] + v["splice_length"]) / 2.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Take-up weight and travel of a belt conveyor",
        version="1.0.0",
        summary="Counterweight of a gravity take-up for a belt tension, with rope reeving, friction and the weight of the pulley carriage, and the travel for stretch, reserve and a splice.",
        keywords=(
            "take-up weight",
            "gravity take-up",
            "counterweight",
            "take-up travel",
            "belt elongation",
            "重锤拉紧",
            "拉紧装置",
            "拉紧行程",
            "配重质量",
            "输送带伸长",
        ),
        inputs=(
            Param(
                "belt_tension",
                "Belt tension wanted at the take-up pulley, one run, whole width.",
                unit="kN",
                symbol="T_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "carriage_mass",
                "Mass of the take-up pulley with its carriage or frame.",
                unit="kg",
                symbol="m_w",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "carriage",
                "Hanging: the weight of the pulley and its frame pulls the belt. Rolling: it runs on a level track and does not.",
                kind="choice",
                choices=("hanging", "rolling"),
                required=False,
                default="hanging",
                default_reason="usual vertical take-up",
            ),
            Param(
                "friction_force",
                "Friction of carriage, ropes and sheaves that the weight must overcome, at the pulley.",
                unit="kN",
                symbol="F_f",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "rope_ratio",
                "Pull at the take-up pulley over the weight force: 1 when it hangs directly, 2 for a weight on a rope with a loose sheave at the carriage.",
                symbol="i_r",
                required=False,
                default=1.0,
                default_reason="weight hangs directly",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_length",
                "Whole length of the belt, for the travel.",
                unit="m",
                symbol="L_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stretch",
                "Elastic and lasting stretch of the belt between the empty belt at rest and the loaded start, over its length.",
                symbol="ε_B",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "splice_length",
                "Belt kept for one new splice.",
                unit="m",
                symbol="L_s",
                required=False,
                default=0.0,
                default_reason="none kept",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("counterweight", "Mass of the counterweight.", "kg", "m_cw"),
            Output("pull", "Pull of both belt runs.", "kN", "F_u"),
            Output("rope_force", "Force of the weight on its rope.", "kN", "S_r"),
            Output("travel", "Travel of the take-up pulley.", "m", "s_u"),
            Output("elongation", "Change of the belt length from stretch.", "m", "ΔL"),
            Output("reserve", "Allowance for contingency.", "m", "L_r"),
        ),
        formulas=(
            "F_u = 2·T_u",
            "S_r = (F_u − m_w·g + F_f)/i_r, m_cw = S_r/g",
            "ΔL = ε_B·L_B, L_r = 0.3 m + 0.005·L_B",
            "s_u = (ΔL + L_r + L_s)/2",
        ),
        assumptions=(
            "The belt turns back at the take-up pulley, so that both runs pull it with the same tension.",
            "The travel is half of the belt length taken up. The code does not say whether its allowance is meant as belt length or as travel; it is taken as belt length here.",
        ),
        limitations=(
            "The stretch must come from the maker of the belt; no value is suggested here.",
            "If the allowance of the code is read as travel of the pulley, add another half of the reserve.",
            "IS 4776 (Part 1) sets least values for the travel, which are not checked.",
        ),
        sources=(
            belt_code(
                "Clauses 8.12.4 and 8.12.5, equations 61 to 64",
                "Read for the balance of the weight and the allowance of 0.3 m and 0.5 % of the belt length.",
            ),
            PULLEY_LOAD,
        ),
        related=(
            "mechanical/Z-3001",
            "mechanical/Z-2106",
            "mechanical/Z-3102",
        ),
        formula=_formula,
    )
)
