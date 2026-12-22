"""Shared geometry of internal gear pairs (M-4004, M-4010): a pinion inside a ring gear, all numbers of teeth positive."""

from __future__ import annotations

import math
from typing import NamedTuple

from calcbasis import CalcError, Param, Source

from ._gear import ADDENDUM, HELIX, MODULE, PRESSURE, Gear, gear, inverse_involute, involute, shift
from ._strength import optional

INTERNAL = Source(
    title="Involute gear pair with a ring gear",
    license_status="own_derivation",
    note="The tooth space of the ring has the shape of an external tooth with the same number of teeth and the same profile shift, so the pair runs "
    "without backlash when the pinion tooth fills the space on the working circles: inv α_wt = inv α_t + 2·tan α_n·(x_2 − x_1)/(z_2 − z_1).",
)
RING_PAIR = (
    MODULE,
    Param("teeth_1", "Number of teeth of the pinion.", unit="1", symbol="z_1", hard_min=3.0),
    Param("teeth_2", "Number of teeth of the ring gear, as a positive number.", unit="1", symbol="z_2", hard_min=4.0),
    HELIX,
    PRESSURE,
    shift("profile_shift_1", "x_1", "the pinion"),
    Param(
        "profile_shift_2",
        "Profile shift coefficient of the ring gear; positive moves its teeth outwards, away from the axis. Some standards use the other sign.",
        unit="1",
        symbol="x_2",
        default=0.0,
        default_reason="no profile shift",
        hard_min=-3.0,
        hard_max=3.0,
    ),
    optional("centre_distance", "Centre distance. Leave out to mesh the pair without backlash.", "mm", "a"),
    ADDENDUM,
    optional("tip_diameter_1", "Tip diameter of the pinion, if it differs from the basic rack.", "mm", "d_a1"),
    optional(
        "tip_diameter_2",
        "Tip diameter of the ring gear, its smallest diameter, if it differs from the basic rack.",
        "mm",
        "d_a2",
    ),
)


class RingMesh(NamedTuple):
    first: Gear
    ring: Gear  # the external gear that would fill the ring
    a: float
    tight: float  # centre distance without backlash
    alpha_wt: float
    tip_1: float
    tip_2: float
    line: float  # distance of the points where the line of action touches the two base circles
    reach_1: float
    reach_2: float
    p_bt: float


def ring_mesh(calc_id: str, v) -> RingMesh:
    first = gear(calc_id, v, "teeth_1", "profile_shift_1")
    ring = gear(calc_id, v, "teeth_2", "profile_shift_2")
    if ring.z <= first.z:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: a pinion with {first.z} teeth does not fit into a ring with {ring.z} teeth.",
            hint="The ring gear needs more teeth than the pinion.",
        )
    base = (ring.d_b - first.d_b) / 2.0
    total = involute(first.alpha_t) + 2.0 * math.tan(first.alpha_n) * (ring.x - first.x) / (ring.z - first.z)
    if total < 0.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the pinion teeth are too thick for the ring.",
            hint="Raise profile_shift_2 or lower profile_shift_1.",
        )
    angle = inverse_involute(total)
    tight = base / math.cos(angle)
    a = v["centre_distance"]
    if a is None:
        a = tight
    else:
        if not base < a <= tight * (1.0 + 1e-6):
            raise CalcError(
                "invalid_value",
                f"{calc_id}: the pair cannot run at a centre distance of {a:.6g} mm.",
                hint=f"Give a value between {base:.6g} mm and {tight:.6g} mm, where the backlash is zero.",
            )
        angle = math.acos(min(1.0, base / a))
    addendum = v["addendum_coefficient"]
    tip_1 = v["tip_diameter_1"] or first.d + 2.0 * first.m_n * (addendum + first.x)
    tip_2 = v["tip_diameter_2"] or ring.d - 2.0 * ring.m_n * (addendum - ring.x)
    for tip, g, name in ((tip_1, first, "tip_diameter_1"), (tip_2, ring, "tip_diameter_2")):
        if tip <= g.d_b:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: the tip diameter {tip:.6g} mm lies inside the base circle ({g.d_b:.6g} mm).",
                hint=f"Give a larger {name}.",
            )
    if a + tip_1 / 2.0 <= tip_2 / 2.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the teeth do not reach each other at a centre distance of {a:.6g} mm.",
            hint="Check the tip diameters and the centre distance.",
        )
    return RingMesh(
        first=first,
        ring=ring,
        a=a,
        tight=tight,
        alpha_wt=angle,
        tip_1=tip_1,
        tip_2=tip_2,
        line=a * math.sin(angle),
        reach_1=math.sqrt(tip_1**2 - first.d_b**2) / 2.0,
        reach_2=math.sqrt(tip_2**2 - ring.d_b**2) / 2.0,
        p_bt=math.pi * first.d_b / first.z,
    )
