"""mechanical/M-6307 — forces in a chain drive."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import GRAVITY, positive, whole

CALC_ID = "mechanical/M-6307"

FORCES = Source(
    title="Forces in a chain drive",
    license_status="own_derivation",
    note="Working pull P/v, centrifugal tension q·v², and the tension of the sagging span: a parabola with the load q·g "
    "per length of chord has the tension q·g·l²·cos α/(8·f) along the chord for the sag f across it. At the upper end "
    "the weight of half the span along the chord is added. A chain cannot push, so in steep spans the lower end carries "
    "at least nothing.",
)


def _formula(v, ctx):
    teeth = whole(CALC_ID, v["teeth"], "the number of teeth", 5)
    speed = teeth * v["pitch"] * v["speed"] / 60000.0
    pull = 1000.0 * v["power"] / speed
    mass, span = v["mass_per_length"], v["span_length"] / 1000.0
    centrifugal = mass * speed**2
    incline = math.radians(v["incline"])
    weight = mass * GRAVITY * span
    along, across = 0.5 * weight * math.sin(incline), 0.5 * weight * math.cos(incline)
    middle = max(weight * math.cos(incline) / (8.0 * v["sag_ratio"]), along)
    sagging = math.hypot(middle + along, across)
    tight = v["shock_factor"] * pull + centrifugal + sagging
    out = {
        "tight_side_tension": tight,
        "slack_side_tension": centrifugal + sagging,
        "working_pull": pull,
        "centrifugal_tension": centrifugal,
        "sag_tension": sagging,
        "shaft_load": v["shock_factor"] * pull + 2.0 * sagging,
        "chain_speed": speed,
    }
    if v["breaking_load"] is not None:
        out["breaking_safety"] = 1000.0 * v["breaking_load"] / tight
        if out["breaking_safety"] < v["required_safety"] * (1.0 - 1e-9):
            ctx.warn(
                "safety_too_low",
                f"The safety against the breaking load is {out['breaking_safety']:.3g}, below the required "
                f"{v['required_safety']:.3g}. Take a larger or a multiple chain.",
            )
    if v["bearing_area"] is not None:
        out["joint_pressure"] = tight / v["bearing_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Chain drive forces, shaft load and breaking safety",
        version="1.0.0",
        summary=(
            "Tension of the tight and slack side of a chain drive from working pull, centrifugal force and sag, the load on "
            "the shaft, the safety against the breaking load and the pressure in the joints."
        ),
        keywords=(
            "chain tension",
            "chain pull",
            "chain drive forces",
            "shaft load of chain drive",
            "breaking load safety",
            "slow chain static strength",
            "joint pressure",
            "roller chain",
            "链条拉力",
            "有效拉力",
            "悬垂拉力",
            "压轴力",
            "静强度安全系数",
            "低速链",
            "链传动",
            "铰链压强",
        ),
        inputs=(
            positive("power", "Power transmitted.", "kW", "P"),
            positive("speed", "Speed of the wheel.", "rpm", "n"),
            positive("teeth", "Teeth of the same wheel.", None, "z"),
            positive("pitch", "Pitch of the chain.", "mm", "p"),
            positive("mass_per_length", "Mass of the chain per length.", "kg/m", "q"),
            positive("span_length", "Length of the slack span, about the centre distance.", "mm", "l"),
            Param(
                "sag_ratio",
                "Sag of the slack span over its length.",
                symbol="f/l",
                default=0.02,
                default_reason="2 % sag, a common setting of a chain drive",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.1,
            ),
            Param(
                "incline",
                "Angle of the line of centres to the horizontal.",
                unit="deg",
                symbol="α",
                default=0.0,
                default_reason="wheels side by side",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "shock_factor",
                "Service factor on the working pull for shocks.",
                symbol="K_A",
                default=1.0,
                default_reason="smooth running",
                hard_min=1.0,
            ),
            positive("breaking_load", "Breaking load of the chain, all strands.", "kN", "F_B", required=False),
            Param(
                "required_safety",
                "Safety against the breaking load asked for.",
                symbol="S_req",
                default=1.0,
                default_reason="no requirement given; take the value of your rule or chain maker",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "bearing_area", "Projected joint area of the chain, pin times bush.", "mm**2", "A", required=False
            ),
        ),
        outputs=(
            Output("tight_side_tension", "Largest tension, on the tight side.", "N", "F_1"),
            Output("slack_side_tension", "Largest tension on the slack side.", "N", "F_2"),
            Output("working_pull", "Working pull.", "N", "F_u"),
            Output("centrifugal_tension", "Centrifugal tension.", "N", "F_c"),
            Output("sag_tension", "Tension from the weight of the sagging span, upper end.", "N", "F_f"),
            Output("shaft_load", "Load on the shaft.", "N", "F_s"),
            Output("chain_speed", "Mean chain speed.", "m/s", "v"),
            Output("breaking_safety", "Breaking load over largest tension.", "1", "S"),
            Output("joint_pressure", "Pressure in the joint.", "MPa", "p_r"),
        ),
        formulas=(
            "v = z·p·n/60, F_u = P/v",
            "F_c = q·v²",
            "F_m = max[q·g·l²·cos α/(8·f), q·g·l·sin α/2]",
            "F_f = √[(F_m + q·g·l·sin α/2)² + (q·g·l·cos α/2)²]",
            "F_1 = K_A·F_u + F_c + F_f, F_2 = F_c + F_f",
            "F_s = K_A·F_u + 2·F_f",
            "S = F_B/F_1, p_r = F_1/A",
        ),
        assumptions=(
            "The sag tension acts on both sides, and the two spans are taken as parallel for the shaft load.",
            "The centrifugal tension stays within the chain and does not load the shaft.",
            "Sag is small, so the span is a parabola.",
        ),
        limitations=(
            "The breaking safety is a static check for slow chains; faster chains are limited by fatigue, impact and wear, for "
            "which the power charts of the chain maker apply.",
            "Forces from the polygon effect are not included; see mechanical/M-6306.",
            "The default sag is a customary value, not a rule from a standard that was read.",
        ),
        sources=(FORCES,),
        related=("mechanical/M-6303", "mechanical/M-6306", "mechanical/M-6311", "mechanical/M-2006"),
        formula=_formula,
    )
)
