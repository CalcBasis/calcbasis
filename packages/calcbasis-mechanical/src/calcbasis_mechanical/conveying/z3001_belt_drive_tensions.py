"""mechanical/Z-3001 — belt tensions at the drive: slip, sag and belt strength."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import G, belt_code

CALC_ID = "mechanical/Z-3001"


def _formula(v, ctx):
    force, peak = v["drive_force"], v["start_factor"] * v["drive_force"]
    ratio = math.exp(v["pulley_friction"] * math.radians(v["wrap_angle"]))
    needed = peak / (ratio - 1.0)
    slack = needed if v["slack_tension"] is None else v["slack_tension"]
    out = {
        "slack_needed": needed,
        "slack_used": slack,
        "tight_running": force + slack,
        "tight_starting": peak + slack,
        "tension_ratio": ratio,
        "slip_reserve": slack / needed,
    }
    if slack < needed:
        ctx.warn("slip", "The slack side tension is too low: the pulley slips in start or braking.")
    if v["belt_mass"] is not None:
        weight = G / 1000.0 / 8.0 / v["sag"]
        if v["carrying_spacing"] is not None and v["line_load"] is not None:
            out["sag_carrying"] = v["carrying_spacing"] * (v["belt_mass"] + v["line_load"]) * weight
        if v["return_spacing"] is not None:
            out["sag_return"] = v["return_spacing"] * v["belt_mass"] * weight
            if slack < out["sag_return"]:
                ctx.warn("return_sag", "At the drive the return belt sags more than allowed.")
    if v["safety_factor"] is not None:
        if v["belt_width"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: the strength needs belt_width.", hint="Width in mm.")
        out["belt_strength"] = 1000.0 * v["safety_factor"] * out["tight_running"] / v["belt_width"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Belt tensions at the drive: slip, sag and belt strength",
        version="1.0.0",
        summary="Lowest slack side tension so that the drive pulley does not slip in start and run and the belt does not sag, the highest tension, and the belt strength for it.",
        keywords=(
            "belt tension conveyor",
            "slack side tension",
            "pulley slip",
            "belt sag",
            "wrap angle",
            "lagging friction",
            "starting factor",
            "belt strength",
            "输送带张力",
            "松边张力",
            "滚筒打滑",
            "垂度",
            "围包角",
            "启动系数",
            "带强选择",
        ),
        inputs=(
            Param(
                "drive_force",
                "Force of the drive on the belt in steady running.",
                unit="kN",
                symbol="T_E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_factor",
                "Highest force in start or braking over the steady force: 1.8 to 2.2 direct on line, 1.5 to 1.6 with a fluid coupling, 1.2 with controlled start.",
                symbol="ξ",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "pulley_friction",
                "Friction between belt and pulley. Rubber lagging: 0.40 to 0.45 dry, 0.35 wet, 0.25 to 0.30 with mud. Bare steel: 0.35 to 0.40 dry, 0.10 wet.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "wrap_angle",
                "Angle of contact on the drive pulley, or the sum for a pair that shares the load ideally.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=720.0,
            ),
            Param(
                "belt_mass",
                "Mass of the belt per metre, for the sag.",
                unit="kg/m",
                symbol="m_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "line_load", "Material per metre, for the sag.", unit="kg/m", symbol="m_G", required=False, hard_min=0.0
            ),
            Param(
                "carrying_spacing",
                "Spacing of the carrying idlers.",
                unit="m",
                symbol="P_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "return_spacing",
                "Spacing of the return idlers.",
                unit="m",
                symbol="P_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sag",
                "Sag over the idler spacing allowed, 0.005 to 0.02.",
                symbol="S",
                required=False,
                default=0.01,
                default_reason="within the range of the code",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.1,
            ),
            Param(
                "slack_tension",
                "Slack side tension that the take-up really gives, for a check.",
                unit="kN",
                symbol="T_2g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_width",
                "Width of the belt, for the strength.",
                unit="mm",
                symbol="B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "safety_factor",
                "Belt strength over the highest steady tension; the code uses 10 for fabric belts with vulcanized joints and 7 for steel cord belts, with a take-up weight.",
                symbol="S_F",
                required=False,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("slack_needed", "Lowest slack side tension against slip in start and braking.", "kN", "T_2"),
            Output("slack_used", "Slack side tension that the results below use.", "kN", "T_2u"),
            Output("tight_running", "Tight side tension in steady running.", "kN", "T_1"),
            Output("tight_starting", "Tight side tension in start.", "kN", "T_1s"),
            Output("sag_carrying", "Lowest tension anywhere on the carrying run against sag.", "kN", "T_c"),
            Output("sag_return", "The same on the return run.", "kN", "T_r"),
            Output("tension_ratio", "Largest ratio of the tensions the pulley can hold.", "1", "e_μφ"),
            Output("slip_reserve", "Force that the pulley can pass on over the highest force.", "1", "r_s"),
            Output("belt_strength", "Strength of the belt needed.", "N/mm", "k_N"),
        ),
        formulas=(
            "T_2 = ξ·T_E/(e^(μ·φ) − 1)",
            "T_1 = T_E + T_2, T_1s = ξ·T_E + T_2",
            "T_c = P_c·(m_B + m_G)·g/(8·S), T_r = P_r·m_B·g/(8·S)",
            "r_s = T_2u·(e^(μ·φ) − 1)/(ξ·T_E), k_N = S_F·T_1/B",
        ),
        assumptions=(
            "The slack side tension stays the same in start and run, as with a take-up weight.",
            "One drive pulley, or a pair whose load is shared in the best way.",
        ),
        limitations=(
            "The lowest tension of the carrying run is usually at the tail or at the loading point, not at the drive: compare it with sag_carrying there.",
            "The highest tension is at the drive only for level or rising belts with a head drive.",
            "The start must be checked too: the code asks for a factor of at least 6 for fabric and 5 for steel cord belts on the tension in start.",
        ),
        sources=(
            belt_code(
                "Clauses 8.5.4, 8.6.2.2 and 8.10, equations 30 to 34, tables 15, 16 and 20",
                "Read for the tensions, the friction, the start factor and the safety factors. Equation 34 is printed with a minus sign before the 1; its table 20 and the balance of forces show that it must be a plus, which is used here.",
            ),
        ),
        related=(
            "mechanical/Z-2101",
            "mechanical/Z-2201",
            "mechanical/Z-2106",
            "mechanical/M-6003",
            "mechanical/M-6313",
        ),
        formula=_formula,
    )
)
