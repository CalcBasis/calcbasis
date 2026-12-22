"""mechanical/M-5607 — gas spring that holds a flap or lid."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import GRAVITY, positive, whole
from ._strength import bisect

CALC_ID = "mechanical/M-5607"
LEVER = Source(
    title="Flap on a hinge with a strut between two points",
    license_status="own_derivation",
    note="The strut pushes along the line between its two fixing points; its lever about the hinge follows from their positions. The gas in it is "
    "compressed slowly, so its pressure times volume stays constant, and grows with the absolute temperature.",
)


def _signed(name: str, text: str, unit: str, symbol: str, **more) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, **more)


def _formula(v, ctx):
    shut, wide = v["closed_angle"], v["open_angle"]
    if wide <= shut:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the open angle is not above the closed angle.",
            hint="Both angles are counted upwards from the horizontal line through the hinge.",
        )
    count = whole(CALC_ID, v["spring_count"], "the number of gas springs", 1)
    fx, fy, radius = v["frame_x"], v["frame_y"], v["flap_radius"]
    long, stroke, growth = v["extended_length"], v["stroke"], v["force_ratio"]
    warm = (v["temperature"] + 273.15) / 293.15
    weight = v["flap_mass"] * GRAVITY

    def at(angle: float) -> dict:
        turn = math.radians(angle + v["flap_offset"])
        ax, ay = radius * math.cos(turn), radius * math.sin(turn)
        size = math.hypot(ax - fx, ay - fy)
        if size == 0.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: both ends of the gas spring meet.", hint="Move one of the fixing points."
            )
        pushed = long - size
        lever = (ay * fx - ax * fy) / size
        force = 0.0
        if pushed >= 0.0:
            force = v["nominal_force"] * warm / (1.0 - (1.0 - 1.0 / growth) * min(pushed / stroke, 1.0))
        lift = count * force * lever / 1e3
        load = weight * v["centre_radius"] * math.cos(math.radians(angle + v["centre_offset"])) / 1e3
        return {
            "length": size,
            "pushed": pushed,
            "force": force,
            "lever": lever,
            "lift": lift,
            "load": load,
            "hand": (load - lift) * 1e3 / v["hand_radius"],
        }

    ends = {"closed": at(shut), "open": at(wide)}
    steps = [shut + (wide - shut) * k / 200.0 for k in range(201)]
    places = [at(angle) for angle in steps]
    for place in places:
        if place["pushed"] < -1e-9 or place["pushed"] > stroke * (1.0 + 1e-9):
            state = "longer than it can be" if place["pushed"] < 0.0 else "pushed in further than its stroke"
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: between the end positions the gas spring gets {state}.",
                hint=f"It needs lengths from {min(p['length'] for p in places):.4g} to {max(p['length'] for p in places):.4g} mm "
                f"and has {long - stroke:.4g} to {long:.4g} mm. Move the fixing points or take another spring.",
            )
    out = {}
    for name, place in ends.items():
        out[f"hand_force_{name}"] = place["hand"]
        out[f"length_{name}"] = place["length"]
        out[f"spring_force_{name}"] = place["force"]
        out[f"spring_moment_{name}"] = place["lift"]
        out[f"weight_moment_{name}"] = place["load"]
    out["largest_hand_force"] = max((p["hand"] for p in places), key=abs)
    net = [p["load"] - p["lift"] for p in places]
    for k in range(200):
        if net[k] > 0.0 >= net[k + 1]:
            out["balance_angle"] = bisect(lambda a: at(a)["load"] - at(a)["lift"], steps[k], steps[k + 1])
            break
    if v["angle"] is not None:
        if not shut <= v["angle"] <= wide:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the angle of interest is outside the travel of the flap.",
                hint="Give an angle between closed_angle and open_angle.",
            )
        out["hand_force"] = at(v["angle"])["hand"]
    if ends["open"]["hand"] > 1e-9:
        ctx.warn("falls_shut", "The open flap falls shut. Take a stronger spring or a longer lever.")
    if ends["closed"]["hand"] < -1e-9:
        ctx.warn("springs_open", "The closed flap opens by itself. It needs a lock.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas spring for a flap or lid: forces and fixing points",
        version="1.0.0",
        summary="Hand force to open and close a hinged flap with gas springs, from the fixing points, the weight and the spring data, with a check of "
        "stroke and length, the angle from which the flap opens by itself, and the effect of temperature.",
        keywords=(
            "gas spring",
            "gas strut lid",
            "hatch strut mounting points",
            "tailgate strut force",
            "lift support",
            "gas spring force ratio",
            "气弹簧",
            "气弹簧选型",
            "舱门支撑杆",
            "后备箱撑杆",
            "掀盖支撑力",
            "气弹簧安装点",
        ),
        inputs=(
            positive("flap_mass", "Mass of the flap.", "kg", "m"),
            positive("centre_radius", "Distance of its centre of gravity from the hinge.", "mm", "r_g"),
            _signed(
                "centre_offset",
                "Angle of the centre of gravity from the line of the flap, upwards plus.",
                "deg",
                "γ",
                default=0.0,
                default_reason="flat flap",
            ),
            _signed(
                "closed_angle",
                "Angle of the closed flap from the horizontal, upwards plus.",
                "deg",
                "φ_c",
                hard_min=-180.0,
                hard_max=180.0,
            ),
            _signed("open_angle", "Angle of the open flap.", "deg", "φ_o", hard_min=-180.0, hard_max=180.0),
            _signed(
                "frame_x",
                "Fixing point on the frame: horizontal distance from the hinge towards the flap.",
                "mm",
                "x_b",
            ),
            _signed("frame_y", "Fixing point on the frame: height over the hinge, below it minus.", "mm", "y_b"),
            positive("flap_radius", "Distance of the fixing point on the flap from the hinge.", "mm", "r_a"),
            _signed(
                "flap_offset",
                "Angle of this point from the line of the flap, upwards plus.",
                "deg",
                "δ",
                default=0.0,
                default_reason="point on the line of the flap",
            ),
            positive("hand_radius", "Distance of the handle from the hinge.", "mm", "r_h"),
            positive("nominal_force", "Force of one spring when it is extended, at 20 °C.", "N", "F_1"),
            Param(
                "force_ratio",
                "Force pushed in over force extended, from the catalogue.",
                symbol="x",
                hard_min=1.0,
                hard_max=5.0,
            ),
            positive("extended_length", "Length of the extended spring between its fixing points.", "mm", "l_e"),
            positive("stroke", "Stroke of the spring.", "mm", "s"),
            Param(
                "spring_count", "Number of springs.", symbol="z", default=1.0, default_reason="one spring", hard_min=1.0
            ),
            Param(
                "temperature",
                "Temperature of the spring.",
                unit="degC",
                symbol="t",
                default=20.0,
                default_reason="room temperature",
                hard_min=-60.0,
                hard_max=120.0,
            ),
            _signed("angle", "Angle at which the hand force is wanted too.", "deg", "φ", required=False),
        ),
        outputs=(
            Output(
                "hand_force_closed",
                "Force at the handle to lift the closed flap; minus: it opens by itself.",
                "N",
                "H_c",
            ),
            Output(
                "hand_force_open", "Force at the handle to hold the open flap up; minus: pull to close it.", "N", "H_o"
            ),
            Output("hand_force", "Force at the handle at the angle of interest.", "N", "H"),
            Output("largest_hand_force", "Largest force at the handle on the way, with its sign.", "N", "H_max"),
            Output("balance_angle", "Angle from which the flap opens by itself.", "deg", "φ_b"),
            Output("length_closed", "Length of the spring with the flap closed.", "mm", "l_c"),
            Output("length_open", "Length of the spring with the flap open.", "mm", "l_o"),
            Output("spring_force_closed", "Force of one spring with the flap closed.", "N", "F_c"),
            Output("spring_force_open", "Force of one spring with the flap open.", "N", "F_o"),
            Output("spring_moment_closed", "Lifting moment of all springs, closed.", "N*m", "M_c"),
            Output("spring_moment_open", "Lifting moment of all springs, open.", "N*m", "M_o"),
            Output("weight_moment_closed", "Moment of the weight, closed.", "N*m", "G_c"),
            Output("weight_moment_open", "Moment of the weight, open.", "N*m", "G_o"),
        ),
        formulas=(
            "x_a = r_a·cos(φ + δ), y_a = r_a·sin(φ + δ), l = √[(x_a − x_b)² + (y_a − y_b)²]",
            "F = F_1·[(t + 273.15)/293.15]/[1 − (1 − 1/x)·(l_e − l)/s]",
            "M = z·F·(y_a·x_b − x_a·y_b)/l, G = m·g·r_g·cos(φ + γ)",
            "H = (G − M)/r_h",
            "φ_b: G = M; l_e − s ≤ l ≤ l_e",
        ),
        assumptions=(
            "The hinge and the spring move without friction.",
            "The gas has time to take the temperature of the air.",
        ),
        limitations=(
            "Friction in the seal makes a spring push less when it extends and hold more when it is pushed in; see the catalogue.",
            "Gas springs lose force over the years. Leave a reserve and check a cold day.",
            "A spring that fails must not let a heavy lid fall on anybody.",
        ),
        sources=(LEVER,),
        related=("mechanical/M-5305", "mechanical/M-5604"),
        formula=_formula,
    )
)
