"""mechanical/N-1109 — local thermal discomfort."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ISO_7730, ISO_7730_NEW, degrees, missing, scope_error

CALC_ID = "mechanical/N-1109"


LIMITS = {
    "warm_ceiling": (23.0, 2.84, 0.174, 5.5),
    "cool_wall": (15.0, 6.61, 0.345, 0.0),
    "cool_ceiling": (15.0, 9.93, 0.50, 0.0),
    "warm_wall": (35.0, 3.72, 0.052, 3.5),
}


def _share(a: float, b: float, x: float) -> float:
    return 100.0 / (1.0 + math.exp(a - b * x))


def _formula(v, ctx):
    out = {}
    if v["vertical_difference"] is not None:
        out["vertical_dissatisfied"] = _share(5.76, 0.856, v["vertical_difference"]) / 100.0
    if v["floor_temperature"] is not None:
        t = v["floor_temperature"]
        out["floor_dissatisfied"] = 1.0 - 0.94 * math.exp(-1.387 + 0.118 * t - 0.0025 * t * t)
    if v["asymmetry"] is not None:
        top, a, b, offset = LIMITS[v["asymmetry_source"]]
        if v["asymmetry"] > top:
            raise scope_error(
                CALC_ID,
                f"the equation for this surface ends at {top:g} K.",
                "Larger differences are uncomfortable in any case.",
            )
        out["asymmetry_dissatisfied"] = max(_share(a, b, v["asymmetry"]) - offset, 0.0) / 100.0
    if not out:
        raise missing(CALC_ID, "nothing to work out.", "Give vertical_difference, floor_temperature or asymmetry.")
    out["largest"] = max(out.values())
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Discomfort by cold floors, warm ceilings, cold walls and temperature layers",
        version="1.0.0",
        summary=(
            "Share of people dissatisfied because of a warm head and cold feet, a cold or warm floor, or a "
            "ceiling or wall that is much warmer or colder than the rest of the room, after ISO 7730."
        ),
        keywords=(
            "local thermal discomfort",
            "radiant temperature asymmetry",
            "vertical air temperature difference",
            "cold floor discomfort",
            "warm ceiling",
            "cold window radiation",
            "percentage dissatisfied floor temperature",
            "局部不舒适",
            "垂直温差",
            "地面温度 不满意率",
            "辐射不对称",
            "冷辐射",
        ),
        inputs=(
            Param(
                "vertical_difference",
                "Air temperature at the head minus that at the ankles.",
                unit="delta_degC",
                symbol="Δt_h",
                hard_min=0.0,
                hard_max=8.0,
                range_reason="the equation holds below 8 K",
                required=False,
            ),
            degrees(
                "floor_temperature",
                "Temperature of the floor under light indoor shoes.",
                "t_F",
                5.0,
                42.0,
                required=False,
            ),
            Param(
                "asymmetry",
                "Difference of the plane radiant temperature between the two sides of a small plane.",
                unit="delta_degC",
                symbol="Δt_p",
                hard_min=0.0,
                hard_max=35.0,
                required=False,
            ),
            Param(
                "asymmetry_source",
                "Surface that causes the asymmetry.",
                kind="choice",
                choices=("warm_ceiling", "cool_wall", "cool_ceiling", "warm_wall"),
                default="warm_ceiling",
                default_reason="people are most sensitive to it",
            ),
        ),
        outputs=(
            Output("vertical_dissatisfied", "Share dissatisfied with the vertical difference.", "1", "PD_v"),
            Output("floor_dissatisfied", "Share dissatisfied with the floor.", "1", "PD_F"),
            Output("asymmetry_dissatisfied", "Share dissatisfied with the asymmetry.", "1", "PD_r"),
            Output("largest", "Largest of these shares.", "1", "PD"),
        ),
        formulas=(
            "PD_v = 100/[1 + exp(5.76 − 0.856·Δt_h)]",
            "PD_F = 100 − 94·exp(−1.387 + 0.118·t_F − 0.0025·t_F²)",
            "PD_r = 100/[1 + exp(2.84 − 0.174·Δt_p)] − 5.5 (warm ceiling, Δt_p < 23 K)",
            "PD_r = 100/[1 + exp(6.61 − 0.345·Δt_p)] (cool wall, Δt_p < 15 K)",
            "PD_r = 100/[1 + exp(9.93 − 0.50·Δt_p)] (cool ceiling, Δt_p < 15 K)",
            "PD_r = 100/[1 + exp(3.72 − 0.052·Δt_p)] − 3.5 (warm wall, Δt_p < 35 K)",
            "PD = max(PD_v, PD_F, PD_r)",
        ),
        assumptions=(
            "The person feels neutral as a whole and sits or does light work.",
            "Negative values of the adjusted equations count as 0.",
        ),
        limitations=(
            "The shares must not be added: often the same people complain.",
            "The air has to be warmer at the head; the other way round people are less sensitive.",
            "The floor equation is not for bare feet, nor for long stays on electrically heated floors.",
            (
                "The equations are those of ISO 7730:2005. The edition of 2025 has replaced it; the list of changes "
                "in its final draft names none of these equations, but the clauses themselves were not read."
            ),
        ),
        sources=(
            ISO_7730,
            ISO_7730_NEW,
        ),
        related=(
            "mechanical/N-1101",
            "mechanical/N-1108",
        ),
        formula=_formula,
    )
)
