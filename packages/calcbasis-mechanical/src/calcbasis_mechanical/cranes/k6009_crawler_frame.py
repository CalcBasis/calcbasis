"""mechanical/K-6009 — track frame and cross beams of a crawler crane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6009"


def _bending(place, front, rear, start, end, pressures, reactions):
    """Moment and shear at a place, from the ground pressure behind it and the cross beams behind it."""
    low, slope = pressures
    left, right = start, min(place, end)
    shear = moment = 0.0
    if right > left:
        near, wide = low, right - left
        rise = slope * wide
        shear = near * wide + rise * wide / 2.0
        moment = near * wide * (place - (left + right) / 2.0) + rise * wide / 2.0 * (place - right + wide / 3.0)
    for beam, force in ((rear, reactions[0]), (front, reactions[1])):
        if place > beam:
            shear -= force
            moment -= force * (place - beam)
    return moment, shear


def _formula(v, ctx):
    gauge, length, apart = v["gauge"], v["track_length"], v["beam_distance"]
    if apart >= length:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the cross beams do not fit on the track.", hint="Check beam_distance."
        )
    if v["ring_diameter"] >= gauge:
        raise CalcError("invalid_value", f"{CALC_ID}: the ring is wider than the gauge.", hint="Check ring_diameter.")
    track = v["vertical_load"] / 2.0 + v["side_moment"] / gauge
    other = v["vertical_load"] - track
    along = v["long_moment"] / 2.0  # each track takes half
    if other < 0.0 or along / track >= length / 2.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the crane tips.", hint="Lower the moments.")
    off = along / track
    if off <= length / 6.0:
        mean = track / length
        edge = 6.0 * off / length * mean
        start, low, slope = -length / 2.0, mean - edge, 2.0 * edge / length
        most = mean + edge
    else:
        contact = 3.0 * (length / 2.0 - off)
        most = 2.0 * track / contact
        start, low, slope = length / 2.0 - contact, 0.0, most / contact
    front, rear = apart / 2.0, -apart / 2.0
    loads = (track / 2.0 - along / apart, track / 2.0 + along / apart)

    def at(place):
        return _bending(place, front, rear, start, length / 2.0, (low, slope), loads)

    at_front, at_rear = at(front)[0], at(rear)[0]
    # Between the beams the moment is extreme where the shear is zero.
    lowest = min(at_front, at_rear)
    spots = [rear + apart * k / 200.0 for k in range(201)]
    for a, b in zip(spots, spots[1:], strict=False):
        fa, fb = at(a + 1e-12)[1], at(b)[1]
        if fa * fb <= 0.0:
            for _ in range(60):
                mid = (a + b) / 2.0
                if at(mid)[1] * fa > 0.0:
                    a = mid
                else:
                    b = mid
            lowest = min(lowest, at((a + b) / 2.0)[0])
    frame = max(at_front, at_rear, -lowest)
    beam = max(loads[1], loads[0]) * (gauge - v["ring_diameter"]) / 2.0
    out = {
        "track_load": track,
        "other_track_load": other,
        "line_pressure": most,
        "contact_length": length / 2.0 - start,
        "front_beam_load": loads[1],
        "rear_beam_load": loads[0],
        "front_moment": at_front,
        "rear_moment": at_rear,
        "middle_moment": lowest,
        "frame_moment": frame,
        "beam_moment": beam,
    }
    if v["shoe_width"] is not None:
        out["ground_pressure"] = most / v["shoe_width"]
    if v["frame_modulus"] is not None:
        out["frame_stress"] = 1000.0 * frame / v["frame_modulus"]
    if v["beam_modulus"] is not None:
        out["beam_stress"] = 1000.0 * beam / v["beam_modulus"]
    if loads[0] < 0.0:
        ctx.warn("beam_pulls", "The rear cross beam lifts the track frame. Its joint must take a pull.")
    if off > length / 6.0:
        ctx.warn("part_contact", "The rear part of the track has no ground pressure.")
    limit = v["permissible_stress"]
    if limit is not None and max(out.get("frame_stress", 0.0), out.get("beam_stress", 0.0)) > limit * (1.0 + 1e-9):
        ctx.warn("overloaded", "A stress is above the permissible stress.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crawler crane: track frame and cross beams",
        version="1.0.0",
        summary="Load of each track of a crawler crane, ground pressure along it, loads of the two cross beams, and the bending moments of the track frame and of a cross beam.",
        keywords=(
            "crawler crane track frame bending moment",
            "car body cross beam crawler crane",
            "crawler side frame stress",
            "track frame load from cross beams",
            "履带架 弯矩",
            "履带起重机 车架 横梁 受力",
            "履带架 与 横梁 连接 载荷",
            "履带梁 强度",
        ),
        inputs=(
            positive("vertical_load", "Vertical load on both tracks, without the weight of the tracks.", "kN", "V"),
            optional_zero(
                "long_moment",
                "Moment that tips along the tracks, about the middle of the car body.",
                "kN*m",
                "M_l",
                "none given",
            ),
            optional_zero("side_moment", "Moment that tips across the tracks.", "kN*m", "M_q", "none given"),
            positive("gauge", "Distance of the track middles.", "m", "b"),
            positive("track_length", "Length of a track on the ground.", "m", "l"),
            positive("beam_distance", "Distance of the two cross beams, placed evenly about the middle.", "m", "a"),
            positive("ring_diameter", "Diameter of the slewing ring on the cross beams.", "m", "D"),
            positive("shoe_width", "Width of the track shoes.", "m", "s", required=False),
            positive("frame_modulus", "Section modulus of one track frame.", "cm**3", "W_f", required=False),
            positive("beam_modulus", "Section modulus of one cross beam at the ring.", "cm**3", "W_b", required=False),
            positive("permissible_stress", "Permissible stress.", "MPa", "σ_a", required=False),
        ),
        outputs=(
            Output("track_load", "Load of the track with more load.", "kN", "V_1"),
            Output("other_track_load", "Load of the other track.", "kN", "V_2"),
            Output("line_pressure", "Largest ground pressure for each metre of track.", "kN/m", "p"),
            Output("ground_pressure", "Largest ground pressure.", "kPa", "p_s"),
            Output("contact_length", "Length of the track with ground pressure.", "m", "l_c"),
            Output("front_beam_load", "Load of the front cross beam on this track.", "kN", "R_1"),
            Output("rear_beam_load", "Load of the rear cross beam on this track. Negative: it pulls up.", "kN", "R_2"),
            Output(
                "front_moment",
                "Moment of the track frame at the front cross beam. Positive: tension on the underside.",
                "kN*m",
                "M_1",
            ),
            Output("rear_moment", "Moment at the rear cross beam.", "kN*m", "M_2"),
            Output("middle_moment", "Least moment between the cross beams. Negative: tension on top.", "kN*m", "M_3"),
            Output("frame_moment", "Largest amount of the moment in the track frame.", "kN*m", "M_f"),
            Output("beam_moment", "Moment of the cross beam at the edge of the ring.", "kN*m", "M_b"),
            Output("frame_stress", "Bending stress of the track frame.", "MPa", "σ_f"),
            Output("beam_stress", "Bending stress of the cross beam.", "MPa", "σ_b"),
        ),
        formulas=(
            "V_1 = V/2 + M_q/b, V_2 = V/2 − M_q/b",
            "e = M_l/(2·V_1)",
            "e ≤ l/6: p = V_1/l·(1 + 6·e/l), l_c = l",
            "e > l/6: l_c = 3·(l/2 − e), p = 2·V_1/l_c",
            "R_1 = V_1/2 + M_l/(2·a), R_2 = V_1/2 − M_l/(2·a)",
            "M(x) = ∫ p(ξ)·(x − ξ) dξ − Σ R_i·(x − x_i), for the parts behind x",
            "M_f = max |M(x)|, M_b = max(R_1, R_2)·(b − D)/2",
            "p_s = p/s, σ_f = M_f/W_f, σ_b = M_b/W_b",
        ),
        assumptions=(
            "Both tracks take half of the moment along the tracks.",
            "The track frame is stiff, so the ground pressure changes evenly along the track.",
            "The slewing ring rests on the cross beam at two points, one ring diameter apart.",
        ),
        limitations=(
            "The real load of the ring on the car body is spread. Check the car body with a full model.",
            "Soft or uneven ground changes the pressure. The rollers carry the load in points, so the track frame also bends between them.",
            "Turning on the spot and driving on a slope add side forces that are left out.",
            "Turn the upper part in steps and enter the two moments for each angle to find the worst one.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-6007",
            "mechanical/K-6008",
            "mechanical/K-8001",
            "mechanical/K-6003",
        ),
        formula=_formula,
    )
)
