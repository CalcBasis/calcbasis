"""mechanical/Q-4105 — flow of a peristaltic pump and the life of its hose."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CONTINUITY, circle, one_of

CALC_ID = "mechanical/Q-4105"


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("speed", "flow"))
    around = math.pi * v["track_diameter"] - v["rollers"] * v["closed_length"]
    if around <= 0.0 or v["hose_bore"] >= v["track_diameter"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the hose does not fit on this track.", hint="Check the sizes in mm."
        )
    turn = circle(v["hose_bore"]) * around / 1000.0  # m³
    if given == "speed":
        speed = v["speed"]
    else:
        speed = v["flow"] / (60.0 * turn * (1.0 - v["slip"]))
    flow = 60.0 * turn * speed * (1.0 - v["slip"])  # m³/h
    if v["rollers"] < 2.0:
        ctx.warn("one_roller", "With one roller the pump is open during a part of the turn and lets liquid run back.")
    squeezes = 60.0 * v["rollers"] * speed
    out = {
        "volume_per_turn": 1000.0 * turn,
        "flow_result": flow,
        "speed_result": speed,
        "mean_velocity": math.pi * v["track_diameter"] / 1000.0 * speed / 60.0,
        "squeezes_per_hour": squeezes,
    }
    if v["squeezes_to_failure"] is not None:
        out["hose_life"] = v["squeezes_to_failure"] / squeezes
        out["volume_per_hose"] = out["hose_life"] * flow
    if v["total_efficiency"] is not None:
        if v["pressure"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: the power needs the pressure.", hint="Give pressure as well.")
        out["shaft_power"] = flow / 3600.0 * v["pressure"] / v["total_efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flow of a peristaltic pump and the life of its hose",
        version="1.0.0",
        summary="Volume per turn of a peristaltic hose pump from the hose and the track, its flow with slip, the speed for a wanted flow, the squeezes of the hose per hour, its life in hours and the shaft power.",
        keywords=(
            "peristaltic pump",
            "hose pump flow",
            "tube pump",
            "hose life",
            "蠕动泵",
            "软管泵",
            "挤压泵",
            "软管寿命",
        ),
        inputs=(
            Param(
                "hose_bore",
                "Inner diameter of the hose.",
                unit="mm",
                symbol="d_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "track_diameter",
                "Diameter of the circle on which the middle of the hose lies.",
                unit="mm",
                symbol="D_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("rollers", "Number of rollers or shoes.", symbol="z", hard_min=1.0, whole=True, hard_max=20.0),
            Param(
                "closed_length",
                "Length of hose that one roller keeps free of liquid.",
                unit="mm",
                symbol="l_c",
                required=False,
                default=0.0,
                default_reason="line contact",
                hard_min=0.0,
            ),
            Param(
                "speed",
                "Speed of the rotor.",
                unit="rpm",
                symbol="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Flow that is wanted, in place of the speed.",
                unit="m**3/h",
                symbol="Q_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slip",
                "Share of the flow lost by backflow and a hose that does not open fully.",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="hose recovers fully",
                hard_min=0.0,
                hard_max=0.95,
            ),
            Param("pressure", "Pressure difference.", unit="kPa", symbol="Δp", required=False, hard_min=0.0),
            Param(
                "total_efficiency",
                "Power in the liquid over shaft power.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "squeezes_to_failure",
                "Squeezes that the hose stands at this pressure.",
                symbol="n_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("volume_per_turn", "Volume moved per turn, without slip.", "L", "V_t"),
            Output("flow_result", "Flow with slip.", "m**3/h", "Q"),
            Output("speed_result", "Speed.", "rpm", "N"),
            Output("mean_velocity", "Velocity of the rollers along the hose.", "m/s", "c"),
            Output("squeezes_per_hour", "Squeezes of each part of the hose per hour.", "1/hour", "n_h"),
            Output("hose_life", "Life of the hose.", "hour", "L_h"),
            Output("volume_per_hose", "Liquid moved in the life of a hose.", "m**3", "V_h"),
            Output("shaft_power", "Power at the shaft.", "kW", "P"),
        ),
        formulas=(
            "V_t = π/4·d_i²·(π·D_t − z·l_c)",
            "Q = V_t·N·(1 − s)",
            "n_h = z·N, L_h = n_f/n_h",
            "P = Q·Δp/η",
        ),
        assumptions=(
            "The hose fills round before each roller.",
            "Each roller closes the hose fully.",
        ),
        limitations=(
            "Suction lift and thick liquids keep the hose from filling: set the slip for them.",
            "The squeezes to failure depend on hose, pressure, temperature and gap, and come from the maker.",
        ),
        sources=(CONTINUITY,),
        related=(
            "mechanical/Q-4101",
            "mechanical/Q-4008",
        ),
        formula=_formula,
    )
)
