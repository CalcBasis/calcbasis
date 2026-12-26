"""mechanical/N-3113 — emergency ventilation."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50019, GB_50736, missing, scope_error

CALC_ID = "mechanical/N-3113"


def _formula(v, ctx):
    height = v["room_height"]
    if v["building"] == "industrial":
        height = min(height, 6.0)
    volume = v["floor_area"] * height
    least = 12.0 * volume
    out = {"minimum_flow": least, "counted_volume": volume}
    flow = least
    if v["release"] > 0.0:
        if v["allowed"] is None:
            raise missing(CALC_ID, "the release needs the allowed concentration.", "Give allowed.")
        if v["incoming"] >= v["allowed"]:
            raise scope_error(CALC_ID, "the air that enters is not cleaner than allowed.", "Check both values.")
        out["dilution_flow"] = 1000.0 * v["release"] / (v["allowed"] - v["incoming"])
        flow = max(least, out["dilution_flow"])
        if flow > least:
            ctx.warn("release_decides", "The release needs more than 12 air changes per hour.")
    return out | {
        "emergency_flow": flow,
        "extra_flow": max(flow - v["normal_flow"], 0.0),
        "air_changes": flow / volume,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Emergency ventilation of a room with dangerous gas (GB 50736, GB 50019)",
        version="1.0.0",
        summary=(
            "Exhaust flow for a sudden release of toxic or explosive gas: from the rate of release and the limit, "
            "and at least 12 air changes per hour, with the height that counts in industrial halls and the flow "
            "that the daily fans leave open."
        ),
        keywords=(
            "emergency ventilation",
            "accident ventilation",
            "gas leak exhaust",
            "12 air changes per hour",
            "explosive gas ventilation",
            "事故通风",
            "事故排风",
            "12次换气",
            "泄漏排风",
            "防爆通风",
        ),
        inputs=(
            Param(
                "floor_area",
                "Floor area of the room.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("room_height", "Height of the room.", unit="m", symbol="H_r", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "building",
                "industrial: at most 6 m of height count (GB 50019). civil: the whole volume counts (GB 50736).",
                kind="choice",
                choices=("industrial", "civil"),
                default="civil",
                default_reason="the larger volume",
            ),
            Param(
                "release",
                "Gas set free in the accident.",
                unit="g/h",
                symbol="M",
                hard_min=0.0,
                default=0.0,
                default_reason="unknown: only the air changes count",
            ),
            Param(
                "allowed",
                "Concentration that must not be passed: the limit for health or a share of the lower explosion limit.",
                unit="mg/m**3",
                symbol="c_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "incoming",
                "Concentration in the air that enters.",
                unit="mg/m**3",
                symbol="c_i",
                hard_min=0.0,
                default=0.0,
                default_reason="clean air",
            ),
            Param(
                "normal_flow",
                "Exhaust of the daily ventilation that also runs in an accident.",
                unit="m**3/h",
                symbol="L_a",
                hard_min=0.0,
                default=0.0,
                default_reason="no other fans",
            ),
        ),
        outputs=(
            Output("emergency_flow", "Exhaust flow in an accident.", "m**3/h", "L_s"),
            Output("minimum_flow", "Flow of 12 air changes per hour.", "m**3/h", "L_12"),
            Output("dilution_flow", "Flow that dilutes the gas to the limit.", "m**3/h", "L_g"),
            Output("extra_flow", "Flow that the emergency fans must add.", "m**3/h", "L_x"),
            Output("counted_volume", "Volume that counts.", "m**3", "V_c"),
            Output("air_changes", "Air changes of the counted volume.", "1/h", "n_a"),
        ),
        formulas=(
            "V_c = A_f·min(H_r, 6 m) (industrial), V_c = A_f·H_r (civil)",
            "L_12 = 12·V_c",
            "L_g = 1000·M/(c_y − c_i)",
            "L_s = max(L_12, L_g)",
            "L_x = max(L_s − L_a, 0), n_a = L_s/V_c",
        ),
        assumptions=("The gas mixes with the air of the room before it is taken out.",),
        limitations=(
            "Smoke exhaust in a fire is another task.",
            (
                "Near the leak the concentration is far higher. Place the inlets where the gas gathers: near the "
                "floor for heavy gas, below the ceiling for light gas."
            ),
            "Explosive gas needs explosion-proof fans, detectors, and switches inside and outside the room.",
            "Outlets: 20 m away from air intakes or 6 m higher, and away from sources of ignition.",
        ),
        sources=(
            GB_50736,
            GB_50019,
        ),
        related=(
            "mechanical/N-3201",
            "mechanical/N-3001",
        ),
        formula=_formula,
    )
)
