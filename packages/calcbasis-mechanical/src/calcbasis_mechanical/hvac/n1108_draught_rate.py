"""mechanical/N-1108 — draught rate."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ISO_7730, ISO_7730_NEW, bisect, degrees, scope_error, share

CALC_ID = "mechanical/N-1108"


def _formula(v, ctx):
    ta, tu = v["air_temperature"], 100.0 * v["turbulence"]

    def rate(velocity):
        excess = max(velocity - 0.05, 0.0)
        return min((34.0 - ta) * excess**0.62 * (0.37 * velocity * tu + 3.14) / 100.0, 1.0)

    out = {"draught_rate": rate(v["air_velocity"])}
    allowed = v["allowed_rate"]
    if allowed is not None:
        if not 0.0 < allowed < 1.0:
            raise scope_error(
                CALC_ID, "the allowed share must lie between 0 and 100 %.", "Usual values are 10 to 30 %."
            )
        if rate(1.0) >= allowed:
            out["velocity_limit"] = bisect(lambda x: rate(x) - allowed, 0.05, 1.0)
        else:
            ctx.warn("no_limit", "Up to 1 m/s the allowed share is not reached.")
        if out["draught_rate"] > allowed:
            ctx.warn("draught", "More people than allowed feel a draught.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Draught rate: people bothered by moving air",
        version="1.0.0",
        summary=(
            "Share of people who feel a draught at the neck from the local air temperature, velocity and "
            "turbulence, and the highest velocity for a share that you allow, after ISO 7730."
        ),
        keywords=(
            "draught rate",
            "draft risk",
            "air velocity limit in offices",
            "turbulence intensity comfort",
            "local discomfort",
            "cold air on the neck",
            "吹风感",
            "吹风感不满意率",
            "工作区风速限值",
            "紊流强度",
        ),
        inputs=(
            degrees(
                "air_temperature",
                "Temperature of the air at the person.",
                "t_a",
                10.0,
                34.0,
                soft_min=20.0,
                soft_max=26.0,
                range_reason="the model covers 20 to 26 °C; at 34 °C no draught is felt",
            ),
            Param(
                "air_velocity",
                "Mean velocity of the air at the person.",
                unit="m/s",
                symbol="v_a",
                hard_min=0.0,
                hard_max=1.0,
                soft_max=0.5,
                range_reason="the model covers less than 0.5 m/s",
            ),
            Param(
                "turbulence",
                "Turbulence intensity: spread of the velocity over its mean. Give 0.4 or 40 %.",
                unit="1",
                symbol="T_u",
                hard_min=0.0,
                hard_max=1.0,
                soft_min=0.1,
                soft_max=0.6,
                range_reason="the model covers 10 to 60 %",
                default=0.4,
                default_reason="value of the standard when it is unknown",
            ),
            share(
                "allowed_rate",
                "Share of bothered people that you allow, to find the highest velocity.",
                "DR_a",
                required=False,
            ),
        ),
        outputs=(
            Output("draught_rate", "Share of people bothered by the draught.", "1", "DR"),
            Output("velocity_limit", "Highest mean velocity for the allowed share.", "m/s", "v_m"),
        ),
        formulas=(
            "DR = (34 − t_a)·(v − 0.05)^0.62·(0.37·v·100·T_u + 3.14)/100 ≤ 1",
            "v = max(v_a, 0.05 m/s)",
            "DR(v_m) = DR_a",
        ),
        assumptions=("People sit or do light work, feel neutral as a whole and are bothered at the neck.",),
        limitations=(
            "At the arms and feet, for active people and for those who feel warm the model gives too much.",
            (
                "The equation is that of ISO 7730:2005. The edition of 2025 has replaced it; the list of changes in "
                "its final draft names none of this equation, but the clause itself was not read."
            ),
        ),
        sources=(
            ISO_7730,
            ISO_7730_NEW,
        ),
        related=(
            "mechanical/N-1101",
            "mechanical/N-1109",
        ),
        formula=_formula,
    )
)
