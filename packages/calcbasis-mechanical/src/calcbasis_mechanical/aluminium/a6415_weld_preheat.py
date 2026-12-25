"""mechanical/A-6415 — preheat and interpass temperature of aluminium welds."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._en1999 import EPS, choice, load, positive

CALC_ID = "mechanical/A-6415"
PREHEAT, HOURS = 121.0, 2.0
INTERPASS = {"no": 177.0, "yes": 343.0}


def _formula(v, ctx):
    room = v["ambient_temperature"]
    limit = INTERPASS[v["heat_treated_after"]]
    out = {
        "preheat_margin": PREHEAT - v["preheat_temperature"],
        "interpass_limit": limit,
        "interpass_margin": limit - v["interpass_temperature"],
        "time_ratio": v["hold_time"] / HOURS,
    }
    failed = 0
    if v["preheat_temperature"] > PREHEAT * (1.0 + EPS):
        failed += 1
        ctx.warn("preheat_too_hot", "The preheat is above 121 °C.")
    if v["interpass_temperature"] > limit * (1.0 + EPS):
        failed += 1
        ctx.warn("interpass_too_hot", f"The interpass temperature is above {limit:.0f} °C.")
    if v["hold_time"] > HOURS * (1.0 + EPS):
        failed += 1
        ctx.warn("held_too_long", "The metal stays at the preheat for more than 2 hours. That needs approval.")
    out["failed_limits"] = failed
    if v["mass"] is not None and v["preheat_temperature"] > room:
        out["preheat_heat"] = v["mass"] * v["specific_heat"] * (v["preheat_temperature"] - room) / 1.0e6
    return out


_TEMPERATURE = {"unit": "degC", "hard_min": -60.0, "hard_max": 600.0}

register(
    Calculation(
        id=CALC_ID,
        name="Preheat and interpass temperature limits for welding aluminium",
        version="1.0.0",
        summary=(
            "Check of the preheat, the time at preheat and the temperature between weld runs of an aluminium part against the "
            "limits of a NASA welding specification, with the heat that the preheat takes."
        ),
        keywords=(
            "aluminium welding preheat temperature limit",
            "interpass temperature aluminium weld maximum",
            "preheat 250 F interpass 350 F aluminum",
            "time at preheat aluminium 6061 welding",
            "铝合金 焊接 预热温度 限值",
            "铝焊接 层间温度",
            "铝合金 焊前预热 时间",
        ),
        inputs=(
            Param(
                "preheat_temperature",
                "Preheat; without preheat the temperature of the part.",
                symbol="T_p",
                **_TEMPERATURE,
            ),
            Param(
                "interpass_temperature",
                "Highest temperature of the part before the next run.",
                symbol="T_i",
                **_TEMPERATURE,
            ),
            load(
                "hold_time",
                "Time that the part stays at the preheat.",
                "h",
                "t_h",
                default=0.0,
                default_reason="Welding starts at once.",
            ),
            choice(
                "heat_treated_after",
                "yes if the whole part is solution heat treated and aged after welding.",
                "no",
                "yes",
                default="no",
                default_reason="The usual case, with the lower limit.",
            ),
            positive("mass", "Mass that is preheated, for the heat needed.", "kg", "m", required=False),
            positive(
                "specific_heat",
                "Specific heat capacity.",
                "J/(kg*K)",
                "c_p",
                default=900.0,
                default_reason="Usual value for aluminium.",
            ),
            Param(
                "ambient_temperature",
                "Temperature of the part before the preheat.",
                symbol="T_0",
                default=20.0,
                default_reason="Workshop.",
                **_TEMPERATURE,
            ),
        ),
        outputs=(
            Output("failed_limits", "Number of limits that are not met.", "1", "n_f"),
            Output("preheat_margin", "Room below the preheat limit; negative above it.", "delta_degC", "m_p"),
            Output("interpass_margin", "Room below the interpass limit; negative above it.", "delta_degC", "m_i"),
            Output("interpass_limit", "Interpass limit that applies.", "degC", "T_u", intermediate=True),
            Output("time_ratio", "Time at preheat over the 2 hours allowed.", "1", "r_t"),
            Output("preheat_heat", "Heat that the preheat puts into the part.", "MJ", "Q_p"),
        ),
        formulas=(
            "m_p = 121 °C − T_p",
            "T_u = 177 °C, or 343 °C with solution heat treatment and ageing after welding",
            "m_i = T_u − T_i",
            "r_t = t_h/(2 h)",
            "Q_p = m·c_p·(T_p − T_0)",
        ),
        assumptions=(
            "The limits are those of NASA PRC-0001, a specification for hand welding of aluminium flight hardware.",
            "The heat does not include losses.",
        ),
        limitations=(
            "Your own welding code or procedure may set other limits. It goes first.",
            "The specification does not allow alloys with more than 3 % magnesium for long service in the heat.",
            "Staying within the limits does not remove the soft zone beside the weld (A-1201).",
        ),
        sources=(
            Source(
                title="PRC-0001 Rev. J, Process Specification for the Manual Arc Welding of Aluminum Alloy Hardware",
                publisher="NASA Johnson Space Center",
                license_status="public_domain",
                section="6.3 and 6.4",
                note="Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-1201", "mechanical/A-6403", "mechanical/A-6407"),
        formula=_formula,
    )
)
