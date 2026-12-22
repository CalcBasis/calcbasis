"""mechanical/M-6310 — wear elongation of a roller chain and its limit on the sprocket."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import need, optional

CALC_ID = "mechanical/M-6310"
JOINT = Source(
    title="Wear of a chain joint and climbing on the teeth",
    license_status="own_derivation",
    note="A link with the pitch p·(1 + ε) lies on a circle that is larger by ε·p/sin(π/z), so the rollers climb up the teeth. A joint turns by 2·π/z at the "
    "start and the end of each contact and slides on half of its pin diameter. With Archard's law the wear is a coefficient times force times "
    "sliding distance, spread over the bearing area of the pin.",
)


def _formula(v, ctx):
    pitch = v["pitch"]
    small = whole(CALC_ID, v["teeth_1"], "the number of teeth of the small sprocket", 5)
    large = whole(CALC_ID, v["teeth_2"], "the number of teeth of the large sprocket", 5)
    most = max(small, large)
    out = {}
    limit = None
    if v["allowable_rise"] is not None:
        limit = 100.0 * v["allowable_rise"] * 2.0 * math.sin(math.pi / most) / pitch
        out["elongation_for_rise"] = limit
    if v["allowable_elongation"] is not None:
        limit = v["allowable_elongation"] if limit is None else min(limit, v["allowable_elongation"])
    if limit is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: nothing limits the elongation.",
            hint="Give allowable_elongation, such as 3 percent, or allowable_rise of the rollers on the teeth.",
        )
    out["elongation_limit"] = limit
    out["rise_at_limit"] = limit / 100.0 * pitch / (2.0 * math.sin(math.pi / most))
    if v["measured_elongation"] is not None:
        need(CALC_ID, v, "a forecast from a measurement", "measured_time")
        if v["wear_coefficient"] is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: both a measurement and a wear coefficient are given.",
                hint="Give one of them.",
            )
        rate = v["measured_elongation"] / v["measured_time"]
        out["elongation_now"] = v["measured_elongation"]
        out["rise_now"] = v["measured_elongation"] / 100.0 * pitch / (2.0 * math.sin(math.pi / most))
        if v["measured_elongation"] >= limit:
            ctx.warn(
                "worn_out",
                "The chain is longer than allowed. Replace it, with the sprockets if their teeth are hooked.",
            )
        out["time_left"] = max(limit - v["measured_elongation"], 0.0) / rate
    elif v["wear_coefficient"] is not None:
        need(CALC_ID, v, "the wear", "pin_diameter", "bush_length", "tight_force", "speed", "chain_links")
        links = whole(CALC_ID, v["chain_links"], "the number of links", 10)
        turn = 2.0 * math.pi / small + 2.0 * math.pi / large
        slide = v["pin_diameter"] / 2.0 * turn
        area = v["pin_diameter"] * v["bush_length"]
        both = v["tight_force"] + v["slack_force"]
        depth = v["wear_coefficient"] * both * slide * 1e-3 / area
        rounds = v["speed"] * 1e3 / (links * pitch) * 3600.0
        rate = 100.0 * depth * rounds / pitch
        out["joint_pressure"] = v["tight_force"] / area
        out["sliding_per_round"] = slide
        out["wear_per_round"] = depth * 1e3
    else:
        rate = None
    if rate is not None:
        out["elongation_rate"] = 1e3 * rate
        out["wear_life"] = limit / rate
        if v["target_life"] is not None and out["wear_life"] < v["target_life"]:
            ctx.warn(
                "life_short", "The chain wears out before the wanted life. Lubricate better or take a larger chain."
            )
    if v["chain_links"] is not None:
        out["length_increase"] = limit / 100.0 * pitch * v["chain_links"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roller chain wear: elongation limit and life",
        version="1.0.0",
        summary="How much a roller chain may lengthen before it climbs up the teeth of the large sprocket, and the time until then from a measurement or "
        "from a wear coefficient.",
        keywords=(
            "chain wear",
            "chain elongation",
            "chain stretch limit",
            "3 percent elongation",
            "chain replacement",
            "chain climbs sprocket teeth",
            "链条磨损",
            "链条伸长",
            "链条伸长率",
            "链条更换",
            "跳齿",
            "链条磨损寿命",
        ),
        inputs=(
            positive("pitch", "Pitch of the chain.", "mm", "p"),
            positive("teeth_1", "Teeth of the small sprocket.", None, "z_1"),
            positive("teeth_2", "Teeth of the large sprocket.", None, "z_2"),
            optional("allowable_elongation", "Largest elongation allowed by the chain maker.", "percent", "ε_zul"),
            optional("allowable_rise", "How far the rollers may climb up the teeth.", "mm", "h_zul"),
            optional("measured_elongation", "Elongation measured now.", "percent", "ε_m"),
            optional("measured_time", "Running time until this measurement.", "h", "t_m"),
            optional(
                "wear_coefficient", "Wear volume of pin and bush per force and sliding distance.", "mm**3/(N*m)", "k"
            ),
            optional("pin_diameter", "Diameter of the pin.", "mm", "d_p"),
            optional("bush_length", "Length of the bush on the pin.", "mm", "b"),
            optional("tight_force", "Force in the pulling span.", "N", "F_1"),
            Param(
                "slack_force",
                "Force in the slack span.",
                unit="N",
                symbol="F_2",
                default=0.0,
                default_reason="slack span without load",
                hard_min=0.0,
            ),
            optional("speed", "Speed of the chain.", "m/s", "v"),
            optional("chain_links", "Number of links of the chain.", None, "X"),
            optional("target_life", "Wanted life.", "h", "t_z"),
        ),
        outputs=(
            Output("elongation_limit", "Elongation at which the chain has to go.", "percent", "ε_g"),
            Output("wear_life", "Running time from new to this elongation.", "h", "t_L"),
            Output("time_left", "Running time left from now.", "h", "t_r"),
            Output("elongation_rate", "Elongation in 1000 hours.", "percent", "q"),
            Output("rise_at_limit", "Climb of the rollers on the large sprocket at the limit.", "mm", "h_g"),
            Output("rise_now", "Climb of the rollers now.", "mm", "h_m"),
            Output("elongation_now", "Elongation now.", "percent", "ε_n"),
            Output("elongation_for_rise", "Elongation that belongs to the allowed climb.", "percent", "ε_h"),
            Output("length_increase", "Increase of the chain length at the limit.", "mm", "Δ L"),
            Output("joint_pressure", "Pressure in the joint.", "MPa", "p_r"),
            Output("sliding_per_round", "Sliding in a joint in one round of the chain, at each load.", "mm", "s"),
            Output("wear_per_round", "Lengthening of a pitch in one round.", "um", "w"),
        ),
        formulas=(
            "ε_h = 2·h_zul·sin(π/z)/p, z = max(z_1, z_2), ε_g = min(ε_h, ε_zul)",
            "h = ε·p/[2·sin(π/z)], ΔL = ε_g·p·X",
            "measured: q = ε_m/t_m (for 1000 h), t_L = ε_g/q, t_r = (ε_g − ε_m)/q",
            "s = (d_p/2)·(2·π/z_1 + 2·π/z_2), p_r = F_1/(d_p·b)",
            "w = k·(F_1 + F_2)·s/(d_p·b), q = w·v/(X·p²), t_L = ε_g/q",
        ),
        assumptions=(
            "The chain wears at an even rate and all joints wear alike.",
            "The chain runs over two sprockets.",
        ),
        limitations=(
            "Poor lubrication and dirt wear a chain many times faster; a wear coefficient holds only for its test.",
            "Measure under a light tension over many links.",
        ),
        sources=(JOINT,),
        related=("mechanical/M-6302", "mechanical/M-6307", "mechanical/M-1418"),
        formula=_formula,
    )
)
