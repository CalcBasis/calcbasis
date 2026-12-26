"""mechanical/N-4207 — stack effect in a building shaft and its neutral plane."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NBS_141, NISTIR_4551, ZERO, missing, scope_error
from ._smoke import PRESSURE, column

CALC_ID = "mechanical/N-4207"


def _formula(v, ctx):
    high, kind = v["shaft_height"], v["leakage"]
    gradient = column(v["outdoor_temperature"], v["shaft_temperature"], v["atmospheric_pressure"])
    if abs(v["shaft_temperature"] - v["outdoor_temperature"]) < 1e-6:
        raise scope_error(CALC_ID, "the shaft is as warm as the outdoors.", "There is no stack effect.")
    warm = max(v["shaft_temperature"], v["outdoor_temperature"]) + ZERO
    ratio = warm / (min(v["shaft_temperature"], v["outdoor_temperature"]) + ZERO)

    def need(*names: str) -> list[float]:
        for name in names:
            if v[name] is None:
                raise missing(CALC_ID, f"{name} is missing for this kind of leakage.", f"Give {' and '.join(names)}.")
        return [v[name] for name in names]

    if kind == "even":
        neutral = high / (1.0 + ratio ** (1 / 3))
    elif kind == "two_openings":
        lower, upper = need("lower_area", "upper_area")
        neutral = high / (1.0 + ratio * (lower / upper) ** 2)
    elif kind == "given":
        neutral = need("neutral_height")[0]
        if neutral > high:
            ctx.warn("neutral_plane_above", "The neutral plane lies above the shaft.")
    else:
        gaps, vent, place = need("gap_area", "vent_area", "vent_height")
        if place > high:
            raise scope_error(CALC_ID, "the vent lies above the shaft.", "Check the height of the vent.")

        def surplus(y: float) -> float:
            out = 2.0 / 3.0 * gaps / high * (high - y) ** 1.5
            into = 2.0 / 3.0 * gaps / high * y**1.5
            if place > y:
                out += vent * math.sqrt(place - y)
            else:
                into += vent * math.sqrt(y - place)
            return out - into * math.sqrt(ratio)

        low, top = 0.0, high
        for _ in range(100):
            neutral = (low + top) / 2.0
            if surplus(neutral) > 0.0:
                low = neutral
            else:
                top = neutral
    at = high if v["height"] is None else v["height"]
    if at > high:
        raise scope_error(CALC_ID, "the height lies above the shaft.", "Take a point within the shaft.")
    pressure = gradient * (at - neutral)
    out = {
        "neutral_plane": neutral,
        "gradient": gradient,
        "pressure": pressure,
        "top_pressure": gradient * (high - neutral),
        "bottom_pressure": -gradient * neutral,
    }
    if v["area_ratio"] is not None:
        out["room_pressure"] = pressure / (1.0 + v["area_ratio"] ** 2)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stack effect in a building shaft: pressures and neutral plane (NIST)",
        version="1.0.0",
        summary=(
            "Pressure between a stair or lift shaft and the outdoors at any height, from the temperatures, with "
            "the height of the neutral plane for even leakage, for two openings or for a vented shaft, and the "
            "part of the pressure between shaft and rooms."
        ),
        keywords=(
            "stack effect",
            "neutral plane",
            "chimney effect tall building",
            "shaft pressure difference",
            "reverse stack effect",
            "smoke movement shaft",
            "烟囱效应",
            "中和面",
            "热压",
            "竖井压差",
            "高层建筑 烟囱效应",
            "逆烟囱效应",
        ),
        inputs=(
            Param(
                "shaft_height",
                "Height of the shaft, or from the lower to the upper opening.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outdoor_temperature", "Temperature outdoors.", unit="degC", symbol="t_o", hard_min=-60.0, hard_max=60.0
            ),
            Param(
                "shaft_temperature",
                "Temperature in the shaft.",
                unit="degC",
                symbol="t_s",
                hard_min=-40.0,
                hard_max=60.0,
                default=21.0,
                default_reason="usual room temperature",
            ),
            Param(
                "leakage",
                "even: gaps of the same width over the height. two_openings: one at the bottom, one at the top. vented: even gaps and a vent. given: the neutral plane is known.",
                kind="choice",
                choices=("even", "two_openings", "vented", "given"),
                default="even",
                default_reason="usual building",
            ),
            Param(
                "lower_area",
                "Area of the lower opening.",
                unit="m**2",
                symbol="A_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "upper_area",
                "Area of the upper opening.",
                unit="m**2",
                symbol="A_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "gap_area",
                "Area of the even gaps over the whole height, for a vented shaft.",
                unit="m**2",
                symbol="A_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "vent_area",
                "Area of the vent.",
                unit="m**2",
                symbol="A_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "vent_height",
                "Height of the vent above the bottom.",
                unit="m",
                symbol="H_v",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "neutral_height",
                "Known height of the neutral plane.",
                unit="m",
                symbol="H_k",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "height",
                "Height above the bottom at which the pressure is wanted; the top if left out.",
                unit="m",
                symbol="y",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "area_ratio",
                "Gap area between shaft and rooms over that between rooms and outdoors, on each floor; often 1.7 to 7.",
                unit="1",
                symbol="r_a",
                hard_min=0.0,
                required=False,
            ),
            PRESSURE,
        ),
        outputs=(
            Output("neutral_plane", "Height of the neutral plane above the bottom.", "m", "H_n"),
            Output("gradient", "Pressure per height.", "Pa/m", "b"),
            Output("pressure", "Pressure in the shaft above that outdoors at the height.", "Pa", "Δp"),
            Output("top_pressure", "The same at the top.", "Pa", "Δp_a"),
            Output("bottom_pressure", "The same at the bottom.", "Pa", "Δp_b"),
            Output("room_pressure", "Pressure in the shaft above that in the rooms at the height.", "Pa", "Δp_r"),
        ),
        formulas=(
            "b = (g·p_a/R)·(1/T_o − 1/T_s), R = 287 J/(kg·K), T in K",
            "Δp = b·(y − H_n), Δp_a = b·(H − H_n), Δp_b = −b·H_n",
            "even: H_n = H/[1 + (T_w/T_c)^(1/3)], T_w and T_c the warmer and the colder of the two",
            "two_openings: H_n = H/[1 + (T_w/T_c)·(A_b/A_a)²]",
            ("vented: (2/3)·(A_g/H)·(H − H_n)^(3/2) + A_v·(H_v − H_n)^(1/2) = (2/3)·(A_g/H)·H_n^(3/2)·(T_w/T_c)^(1/2)"),
            "Δp_r = Δp/(1 + r_a²)",
        ),
        assumptions=(
            "The air stands almost still in the shaft, no wind blows and no fan runs.",
            "No air passes through the floors. Tests in tall buildings support this.",
            "A positive pressure drives air out of the shaft.",
        ),
        limitations=(
            (
                "The report derives the neutral plane for a warm shaft. For a shaft colder than the outdoors the same "
                "balance of mass is used here, and for a vent below the neutral plane the vent counts among the gaps "
                "below."
            ),
            "Smoke from a fire below the neutral plane rises through a warm shaft to the floors above it.",
        ),
        sources=(
            NISTIR_4551,
            NBS_141,
        ),
        related=(
            "mechanical/N-4206",
            "mechanical/N-4208",
            "mechanical/N-4209",
            "mechanical/N-3004",
        ),
        formula=_formula,
    )
)
