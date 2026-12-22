"""mechanical/M-4411 — how deep an oil jet reaches on the gear teeth when it is aimed at the side where they part."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._gear import involute
from ._strength import bisect

CALC_ID = "mechanical/M-4411"
KINEMATICS = Source(
    title="Path of an oil jet between involute teeth that leave the mesh",
    license_status="own_derivation",
    note="The jet runs along the common tangent of the pitch circles towards the pitch point. Its front starts again each time the tip of a "
    "tooth has passed, and meets the leading flank of the next tooth. Checked against a step by step simulation.",
)
TOWNSEND = Source(
    title="Townsend, D. P.; Akin, L. S.: Gear lubrication and cooling experiment and analysis (NASA TM-81419 and TM-73694)",
    publisher="NASA",
    license_status="public_domain",
    section="impingement depth out of mesh",
    url="https://ntrs.nasa.gov/citations/19830011875",
    note="Read for the arrangement of the jet and for the finding that the smaller gear can be missed. The equations here are derived anew.",
)


def _tip(teeth: int, module: float, angle: float, addendum: float) -> tuple[float, float, float, float]:
    """Pitch radius, tip radius, distance from the pitch point where the tip crosses the jet, and growth of the involute to the tip."""
    r = module * teeth / 2.0
    ro = r + addendum * module
    return r, ro, math.sqrt(ro * ro - r * r), involute(math.acos(r * math.cos(angle) / ro)) - involute(angle)


def _depth(
    own, lead: float, speed: float, jet: float, shield, shield_trail: float, pitch: float, thick: float, angle: float
):
    """Depth below the tip, least jet speed (None: never reached) and depth for a very fast jet. Arcs lead and trail at time 0."""
    r, ro, reach, grow = own
    q, qo, far, qgrow = shield
    # times at which the tooth of the other gear and the previous tooth of the same gear have left the line
    blocks = [
        ((q * (math.acos(q / qo) - qgrow) - shield_trail) / speed, far),
        ((r * (math.acos(r / ro) - grow) - lead - (pitch - thick)) / speed, reach),
    ]
    last = max(t for t, _ in blocks)
    leave = (r * (math.acos(r / ro) + grow) - lead) / speed  # the leading edge of the tip leaves the line

    def flank(t: float) -> float:
        turn = (lead + speed * t) / r

        def miss(x: float) -> float:
            rho = math.hypot(r, x)
            return math.atan2(x, r) + involute(math.acos(r * math.cos(angle) / rho)) - involute(angle) - turn

        return bisect(miss, 0.0, reach)

    if leave <= last:
        return 0.0, None, 0.0
    least = max(0.0, max((x - reach) / (leave - t) for t, x in blocks))
    limit = ro - math.hypot(r, flank(last))
    if jet <= least:
        return 0.0, least, limit

    def gap(t: float) -> float:
        return max(x - jet * (t - start) for start, x in blocks) - flank(t)

    return ro - math.hypot(r, flank(bisect(gap, last, leave))), least, limit


def _formula(v, ctx):
    z1 = whole(CALC_ID, v["pinion_teeth"], "pinion_teeth", 6)
    z2 = whole(CALC_ID, v["gear_teeth"], "gear_teeth", 6)
    if z2 < z1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the gear has {z2} teeth, fewer than the pinion with {z1}.",
            hint="Call the smaller wheel the pinion.",
        )
    module, angle = v["module"], math.radians(v["pressure_angle"])
    pitch = math.pi * module
    thick = (pitch - v["backlash"]) / 2.0
    pinion = _tip(z1, module, angle, v["pinion_addendum"])
    gear = _tip(z2, module, angle, v["gear_addendum"])
    for wheel, name in ((pinion, "pinion"), (gear, "gear")):
        if thick / wheel[0] <= 2.0 * wheel[3]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the teeth of the {name} end in a point below their tip circle.",
                hint=f"Reduce {name}_addendum or backlash.",
            )
    speed = math.pi * module * z1 * v["pinion_speed"] / 60000.0
    jet = v["jet_speed"]
    driver, driven = (pinion, gear) if v["driver"] == "pinion" else (gear, pinion)
    # At time 0 the leading flank of a driver tooth touches the trailing flank of the driven tooth ahead of it at the pitch point.
    first = _depth(driver, 0.0, speed, jet, driven, 0.0, pitch, thick, angle)
    second = _depth(driven, thick, speed, jet, driver, pitch - thick, pitch, thick, angle)
    small, large = (first, second) if v["driver"] == "pinion" else (second, first)
    out = {
        "pinion_depth": small[0],
        "gear_depth": large[0],
        "pinion_share": small[0] / (v["pinion_addendum"] * module),
        "gear_share": large[0] / (v["gear_addendum"] * module),
        "pinion_limit_depth": small[2],
        "gear_limit_depth": large[2],
        "pitch_line_speed": speed,
        "speed_ratio": jet / speed,
    }
    for name, result in (("pinion", small), ("gear", large)):
        if result[1] is not None:
            out[f"{name}_least_jet_speed"] = result[1]
        if result[0] == 0.0:
            cure = "no jet speed changes that" if result[1] is None else f"it needs more than {result[1]:.3g} m/s"
            ctx.warn(
                f"{name}_missed",
                f"The jet does not reach the {name}: a tooth of the other wheel covers it ({cure}). Aim the jet at the {name} separately.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Depth of an oil jet on gear teeth",
        version="1.0.0",
        summary="How far below the tooth tips an oil jet hits the pinion and the gear of a spur gear pair when it is aimed at the pitch point "
        "from the side where the teeth part, and the least jet speed.",
        keywords=(
            "oil jet lubrication gears",
            "impingement depth",
            "jet speed gear cooling",
            "out of mesh lubrication",
            "spray lubrication gear",
            "nozzle speed gear teeth",
            "喷油润滑",
            "喷油深度",
            "齿轮喷油冷却",
            "啮出侧喷油",
            "喷油速度",
        ),
        inputs=(
            positive("module", "Module.", "mm", "m"),
            Param("pinion_teeth", "Teeth of the smaller wheel.", symbol="z_1", hard_min=6.0),
            Param("gear_teeth", "Teeth of the larger wheel.", symbol="z_2", hard_min=6.0),
            positive("pinion_speed", "Speed of the pinion.", "rpm", "n_1"),
            positive("jet_speed", "Speed of the oil jet.", "m/s", "v_j"),
            Param(
                "driver",
                "The wheel that drives.",
                kind="choice",
                choices=("pinion", "gear"),
                default="pinion",
                default_reason="speed-reducing pair",
            ),
            Param(
                "pressure_angle",
                "Pressure angle.",
                unit="deg",
                symbol="α",
                default=20.0,
                default_reason="standard rack",
                hard_min=10.0,
                hard_max=35.0,
            ),
            positive(
                "pinion_addendum",
                "Addendum of the pinion over the module.",
                None,
                "h_1",
                required=False,
                default=1.0,
                default_reason="standard rack",
            ),
            positive(
                "gear_addendum",
                "Addendum of the gear over the module.",
                None,
                "h_2",
                required=False,
                default=1.0,
                default_reason="standard rack",
            ),
            Param(
                "backlash",
                "Backlash along the pitch circle, shared by both wheels.",
                unit="mm",
                symbol="j",
                default=0.0,
                default_reason="small against the tooth",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("pinion_depth", "Depth below the tip where the jet hits the pinion; 0 when it misses.", "mm", "d_1"),
            Output("gear_depth", "Depth below the tip where the jet hits the gear; 0 when it misses.", "mm", "d_2"),
            Output("pinion_share", "Depth on the pinion over its addendum.", "1", "d_1/h_a1"),
            Output("gear_share", "Depth on the gear over its addendum.", "1", "d_2/h_a2"),
            Output("pinion_least_jet_speed", "Jet speed above which the pinion is hit.", "m/s", "v_1"),
            Output("gear_least_jet_speed", "Jet speed above which the gear is hit.", "m/s", "v_2"),
            Output("pinion_limit_depth", "Depth on the pinion for a very fast jet.", "mm", "d_1∞"),
            Output("gear_limit_depth", "Depth on the gear for a very fast jet.", "mm", "d_2∞"),
            Output("pitch_line_speed", "Speed at the pitch circle.", "m/s", "V"),
            Output("speed_ratio", "Jet speed over pitch line speed.", "1", "v_j/V"),
        ),
        formulas=(
            "V = π·m·z_1·n_1/60000, r = m·z/2, r_a = r + h·m, L_a = √(r_a² − r²)",
            "s = (π·m − j)/2; δ(ρ) = inv α_ρ − inv α, cos α_ρ = r·cos α/ρ",
            "tip passed at t_i: θ_i(t_i) + δ(r_a) = arccos(r/r_a), θ_i of the trailing flank",
            "front of the jet: L(t) = max[L_a,i − v_j·(t − t_i)] over both teeth ahead",
            "leading flank: arctan(L/r) + δ(ρ) = θ + V·t/r, ρ = √(r² + L²)",
            "d = r_a − ρ where both meet; no hit when the front is still beyond L_a at the tip",
        ),
        assumptions=(
            "Spur gears with their standard centre distance. The jet is thin, straight and lies in the pitch line.",
            "The jet stops at the first tooth it meets and starts again behind it.",
        ),
        limitations=(
            "What the oil does after it has hit, such as flowing off, spinning off and mist, is not described.",
            "Air dragged along by fast gears can turn the jet away.",
            "A jet into the closing side of the mesh, or one from another direction, behaves differently.",
        ),
        sources=(KINEMATICS, TOWNSEND),
        related=("mechanical/M-4407", "mechanical/M-4404"),
        formula=_formula,
    )
)
