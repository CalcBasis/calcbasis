"""mechanical/Z-8108 — stepped pipe of a pneumatic conveying line: where to enlarge the bore."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import LINE_GAS, gas_density, scope_error

CALC_ID = "mechanical/Z-8108"


def _formula(v, ctx):
    start, end, least = v["start_pressure"], v["end_pressure"], v["least_speed"]
    if end >= start:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: pressure must fall along the line.", hint="Give absolute pressures."
        )
    bores = [b / 1000.0 for b in (v["first_bore"], v["second_bore"], v["third_bore"]) if b is not None]
    if any(b <= a for a, b in zip(bores, bores[1:], strict=False)):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: each pipe must be wider than the one before.", hint="Check units."
        )
    # speed times pressure in each pipe, m/s·kPa
    flow = v["air_mass_flow"] / 3600.0 / gas_density(1.0, v["temperature"])
    drive = [flow / (math.pi / 4.0 * b**2) for b in bores]
    first = drive[0] / start
    if first < least * (1.0 - 1e-12):
        raise scope_error(
            CALC_ID, "the air is too slow at the start already.", "Take more air or a smaller first pipe."
        )
    steps = [x / least for x in drive[1:]]
    if steps[-1] <= end:
        raise scope_error(
            CALC_ID, "the last pipe would be too wide up to the end.", "Leave it out or take a smaller one."
        )
    if steps[0] >= start:
        ctx.warn("start_wider", "The second pipe is fast enough from the start: the first one is not needed.")
    out = {
        "first_step_pressure": steps[0],
        "start_speed": first,
        "speed_before_first": drive[0] / steps[0],
        "end_speed": drive[-1] / end,
        "end_speed_one_bore": drive[0] / end,
        "least_air_flow": v["air_mass_flow"] * least / first,
    }
    if len(steps) == 2:
        out["second_step_pressure"] = steps[1]
        out["speed_before_second"] = drive[1] / steps[1]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stepped pipe of a pneumatic conveying line: where to enlarge the bore",
        version="1.0.0",
        summary="Pressures at which a pneumatic conveying line can change to a larger bore without the air speed falling below the least value, with the speeds before and behind each step and at the end.",
        keywords=(
            "stepped pipeline",
            "pipe enlargement",
            "telescoped conveying line",
            "air expansion",
            "minimum air speed",
            "阶梯管",
            "变径管",
            "扩径",
            "气力输送管道",
            "末端风速",
        ),
        inputs=(
            Param(
                "air_mass_flow",
                "Mass flow of the air.",
                unit="kg/h",
                symbol="Q_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Temperature of the air in the pipe.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="usual room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "start_pressure",
                "Absolute pressure where the material enters.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_pressure",
                "Absolute pressure at the end of the line.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "least_speed",
                "Least air speed allowed anywhere.",
                unit="m/s",
                symbol="v_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_bore",
                "Inner diameter of the first pipe.",
                unit="mm",
                symbol="D_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_bore",
                "Inner diameter of the second pipe.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "third_bore",
                "Inner diameter of the third pipe.",
                unit="mm",
                symbol="D_3",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("first_step_pressure", "Absolute pressure at which the second pipe may begin.", "kPa", "p_12"),
            Output("second_step_pressure", "Absolute pressure at which the third pipe may begin.", "kPa", "p_23"),
            Output("start_speed", "Air speed at the start.", "m/s", "v_1"),
            Output("speed_before_first", "Air speed at the end of the first pipe.", "m/s", "v_12"),
            Output("speed_before_second", "Air speed at the end of the second pipe.", "m/s", "v_23"),
            Output("end_speed", "Air speed at the end of the line.", "m/s", "v_2"),
            Output("end_speed_one_bore", "Air speed at the end if the first bore went right through.", "m/s", "v_0"),
            Output("least_air_flow", "Air flow that just gives the least speed at the start.", "kg/h", "Q_min"),
        ),
        formulas=(
            "v = 4·Q_g·R·T/(π·D²·p)",
            "p_12 = 4·Q_g·R·T/(π·D_2²·v_m)",
            "v_12 = v_m·(D_2/D_1)²",
        ),
        assumptions=(
            "The air is dry, behaves as an ideal gas and keeps its temperature.",
            "The same least speed holds in every pipe.",
        ),
        limitations=(
            "The place along the pipe follows only from the pressure drop: find where the pressure has fallen to the step pressure.",
            "The least speed can rise with the bore, so take the value for the wider pipe.",
        ),
        sources=(LINE_GAS,),
        related=(
            "mechanical/Z-8001",
            "mechanical/Z-8004",
            "mechanical/Z-8102",
        ),
        formula=_formula,
    )
)
