"""mechanical/M-6309 — kind of lubrication and oil of a roller chain drive."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._chain_drive import AUTODESK, ISO_10823
from ._drive import exactly_one, whole
from ._strength import need, optional

CALC_ID = "mechanical/M-6309"
LIMITS = (2.8, 7.0, 35.0)
OILS = ((5.0, 68.0), (25.0, 100.0), (45.0, 150.0), (70.0, 220.0))


def _formula(v, ctx):
    pitch = v["pitch"]
    if exactly_one(CALC_ID, v, "chain_speed", "wheel_speed") == "wheel_speed":
        need(CALC_ID, v, "the speed of the chain", "teeth")
        speed = v["wheel_speed"] * whole(CALC_ID, v["teeth"], "teeth", 9) * pitch / 6e4
    else:
        speed = v["chain_speed"]
    limits = [c * pitch**-0.56 for c in LIMITS]
    kind = 1 + sum(speed > limit * (1.0 + 1e-12) for limit in limits)
    if v["supply"] != "not_chosen":
        planned = {"manual": 1, "drip": 2, "bath_or_disc": 3, "forced_feed": 4}[v["supply"]]
        if planned < kind:
            ctx.warn("too_little_oil", "The chain runs too fast for this oil supply and will wear quickly.")
    if kind == 4:
        ctx.warn("forced_feed", "Fit a filter and, for high power in a closed room, an oil cooler.")
    return {
        "method": float(kind),
        "viscosity_grade": next(grade for top, grade in OILS if v["ambient_temperature"] <= top),
        "chain_speed_result": speed,
        "manual_limit": limits[0],
        "drip_limit": limits[1],
        "bath_limit": limits[2],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Roller chain lubrication method and oil",
        version="1.0.0",
        summary="Least oil supply that a roller chain needs at its speed, from a brush by hand to forced feed, with the speed limits of "
        "each kind for the pitch of the chain, and the viscosity grade of the oil for the temperature around the drive.",
        keywords=(
            "chain lubrication",
            "roller chain oil",
            "drip lubrication chain",
            "oil bath chain",
            "forced feed lubrication",
            "chain oil viscosity",
            "ISO 10823 lubrication",
            "链条润滑方式",
            "链传动润滑",
            "滴油润滑",
            "油浴润滑",
            "压力喷油",
            "链条润滑油粘度",
        ),
        inputs=(
            Param("pitch", "Pitch of the chain.", unit="mm", symbol="p", hard_min=4.0, hard_max=115.0),
            optional("chain_speed", "Speed of the chain. Give this or wheel_speed with teeth.", "m/s", "v"),
            optional("wheel_speed", "Speed of one wheel.", "rpm", "n"),
            Param("teeth", "Teeth of the same wheel.", symbol="z", required=False, hard_min=9.0, hard_max=200.0),
            Param(
                "ambient_temperature",
                "Temperature around the drive.",
                unit="degC",
                symbol="t",
                default=20.0,
                default_reason="indoor drive",
                hard_min=-5.0,
                hard_max=70.0,
            ),
            Param(
                "supply",
                "Planned oil supply, to be checked.",
                kind="choice",
                choices=("not_chosen", "manual", "drip", "bath_or_disc", "forced_feed"),
                default="not_chosen",
                default_reason="only the answer is wanted",
            ),
        ),
        outputs=(
            Output("method", "1 brush or oil can, 2 drip, 3 oil bath or disc, 4 forced feed.", "1", "R"),
            Output("viscosity_grade", "Viscosity grade of the oil (ISO VG).", "1", "VG"),
            Output("chain_speed_result", "Speed of the chain.", "m/s", "v_0"),
            Output("manual_limit", "Highest speed with oiling by hand.", "m/s", "v_1"),
            Output("drip_limit", "Highest speed with drip oiling.", "m/s", "v_2"),
            Output("bath_limit", "Highest speed with an oil bath or disc.", "m/s", "v_3"),
        ),
        formulas=(
            "v_0 = n·z·p/60000",
            "v_1 = 2.8·p^(−0.56), v_2 = 7·p^(−0.56), v_3 = 35·p^(−0.56) (p in mm, v in m/s)",
            "R = 1 (v_0 ≤ v_1), 2 (≤ v_2), 3 (≤ v_3), 4 above",
            "VG 68 up to 5 °C, 100 up to 25 °C, 150 up to 45 °C, 220 up to 70 °C",
        ),
        assumptions=(
            "Clean surroundings; the oil reaches the gaps between the link plates on the slack side.",
            "On the border between two temperature ranges the thinner oil is named.",
        ),
        limitations=(
            "The limits are the least supply for normal wear. Dust, water or hot chains need the advice of the maker.",
            "Chains with dry-running bushings and stainless chains follow other rules.",
        ),
        sources=(ISO_10823, AUTODESK),
        related=("mechanical/M-6304", "mechanical/M-6305", "mechanical/M-6310"),
        formula=_formula,
    )
)
