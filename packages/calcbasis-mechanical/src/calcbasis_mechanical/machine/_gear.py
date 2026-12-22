"""Shared sources, inputs and involute geometry of the cylindrical gear calculations (M-40xx to M-42xx)."""

from __future__ import annotations

import math
from typing import NamedTuple

from calcbasis import CalcError, Param, Source

from ._drive import positive, whole

ISO_53 = Source(
    title="ISO 53:1998, Cylindrical gears for general and heavy engineering — Standard basic rack tooth profile "
    "(as IS 2535 (Part 1):2004)",
    publisher="ISO, 1998; Bureau of Indian Standards, 2004",
    license_status="cite_only",
    section="Table 2 and 5.4 to 5.10",
    url="https://law.resource.org/pub/in/bis/S01/is.2535.1.2004.pdf",
    note="Read in the identical Indian Standard: pressure angle 20°, addendum 1·m, dedendum 1.25·m, tooth thickness "
    "π·m/2 on the datum line.",
)
IS_3756 = Source(
    title="IS 3756:2002, Method for gear correction — Addendum modification for external cylindrical gears with "
    "parallel axes",
    publisher="Bureau of Indian Standards, 2002",
    license_status="cite_only",
    section="5 to 7",
    url="https://law.resource.org/pub/in/bis/S01/is.3756.2002.pdf",
    note="Based on DIN 3992:1964 and ISO/TR 4467:1982, which were not read themselves.",
)
IS_7504 = Source(
    title="IS 7504:1995, Gears — Cylindrical gears — Accuracies — Methods of inspection",
    publisher="Bureau of Indian Standards, 1995",
    license_status="cite_only",
    section="6.4",
    url="https://law.resource.org/pub/in/bis/S01/is.7504.1995.pdf",
)
INVOLUTE = Source(
    title="Geometry of involute cylindrical gears",
    license_status="own_derivation",
    note="A point of the involute at the pressure angle α lies on the diameter d_b/cos α, and its polar angle is "
    "inv α = tan α − α. Helical gears are treated in the transverse plane with tan α_t = tan α_n/cos β and "
    "sin β_b = sin β·cos α_n.",
)


def involute(angle: float) -> float:
    """inv α = tan α − α; the angle in radians."""
    return math.tan(angle) - angle


def inverse_involute(value: float) -> float:
    """Pressure angle in radians for a value of the involute function (value ≥ 0)."""
    if value <= 0.0:
        return 0.0
    low, high = 0.0, math.pi / 2.0
    for _ in range(200):
        middle = 0.5 * (low + high)
        if middle in (low, high):
            break
        low, high = (middle, high) if involute(middle) < value else (low, middle)
    return 0.5 * (low + high)


class Gear(NamedTuple):
    """Transverse data of one external gear; lengths in mm, angles in radians."""

    z: int
    m_n: float
    x: float
    alpha_n: float
    beta: float
    alpha_t: float
    beta_b: float
    d: float
    d_b: float
    s_t: float  # transverse tooth thickness on the reference circle

    def thickness(self, diameter: float) -> float:
        """Transverse tooth thickness (arc) at a diameter on the involute."""
        angle = math.acos(self.d_b / diameter)
        return diameter * (self.s_t / self.d + involute(self.alpha_t) - involute(angle))

    def helix_at(self, diameter: float) -> float:
        return math.atan(math.tan(self.beta) * diameter / self.d)


def gear(calc_id: str, v: dict, teeth: str = "teeth", shift: str = "profile_shift") -> Gear:
    z = whole(calc_id, v[teeth], f"the input {teeth}", 1)
    alpha_n, beta, m_n, x = math.radians(v["pressure_angle"]), math.radians(v["helix_angle"]), v["module"], v[shift]
    alpha_t = math.atan(math.tan(alpha_n) / math.cos(beta))
    d = z * m_n / math.cos(beta)
    return Gear(
        z=z,
        m_n=m_n,
        x=x,
        alpha_n=alpha_n,
        beta=beta,
        alpha_t=alpha_t,
        beta_b=math.asin(math.sin(beta) * math.cos(alpha_n)),
        d=d,
        d_b=d * math.cos(alpha_t),
        s_t=m_n / math.cos(beta) * (math.pi / 2.0 + 2.0 * x * math.tan(alpha_n)),
    )


def virtual_teeth(g: Gear) -> float:
    """z_v = z/(cos²β_b·cos β), as in IS 3756, 5.1."""
    return g.z / (math.cos(g.beta_b) ** 2 * math.cos(g.beta))


def least_shift(g: Gear, straight: float) -> float:
    """Smallest profile shift coefficient that a rack-shaped cutter cuts without undercut."""
    return straight - g.z * math.sin(g.alpha_t) ** 2 / (2.0 * math.cos(g.beta))


MODULE = positive("module", "Normal module of the teeth.", "mm", "m_n")
TEETH = positive("teeth", "Number of teeth.", None, "z")
HELIX = Param(
    "helix_angle",
    "Helix angle on the reference cylinder, without a sign. Zero for spur gears.",
    unit="deg",
    symbol="β",
    default=0.0,
    default_reason="spur gear",
    hard_min=0.0,
    hard_max=60.0,
)
PRESSURE = Param(
    "pressure_angle",
    "Normal pressure angle of the basic rack.",
    unit="deg",
    symbol="α_n",
    default=20.0,
    default_reason="standard basic rack of ISO 53",
    hard_min=5.0,
    hard_max=35.0,
)


def shift(name: str = "profile_shift", symbol: str = "x", of: str = "the gear") -> Param:
    return Param(
        name,
        f"Profile shift coefficient of {of}; positive moves the profile away from the axis.",
        unit="1",
        symbol=symbol,
        default=0.0,
        default_reason="no profile shift",
        hard_min=-3.0,
        hard_max=3.0,
    )


ADDENDUM = Param(
    "addendum_coefficient",
    "Addendum of the basic rack over the module.",
    unit="1",
    symbol="h_a*",
    default=1.0,
    default_reason="standard basic rack of ISO 53",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=2.0,
)
STRAIGHT = Param(
    "straight_dedendum_coefficient",
    "Dedendum of the basic rack as far as its flank is straight, over the module.",
    unit="1",
    symbol="h_Ff*",
    default=1.0,
    default_reason="ISO 53: 1.25 less the fillet, 0.38·(1 − sin 20°)",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=2.0,
)
SHORTENING = Param(
    "tip_shortening",
    "Shortening of the addendum over the module, for example from mechanical/M-4005.",
    unit="1",
    symbol="k",
    default=0.0,
    default_reason="full addendum",
    hard_min=0.0,
    hard_max=1.0,
)
PAIR = (
    MODULE,
    positive("teeth_1", "Number of teeth of the pinion.", None, "z_1"),
    positive("teeth_2", "Number of teeth of the gear.", None, "z_2"),
    HELIX,
    PRESSURE,
    shift("profile_shift_1", "x_1", "the pinion"),
    shift("profile_shift_2", "x_2", "the gear"),
)
MESH = (
    *PAIR,
    positive(
        "centre_distance",
        "Centre distance. Leave out to mesh the two gears without backlash.",
        "mm",
        "a",
        required=False,
    ),
    ADDENDUM,
    SHORTENING,
    positive(
        "tip_diameter_1", "Tip diameter of the pinion, if it differs from the basic rack.", "mm", "d_a1", required=False
    ),
    positive(
        "tip_diameter_2", "Tip diameter of the gear, if it differs from the basic rack.", "mm", "d_a2", required=False
    ),
)


class Mesh(NamedTuple):
    """A gear pair in the transverse plane; the lengths run along the line of action."""

    first: Gear
    second: Gear
    a: float
    alpha_wt: float
    tip_1: float
    tip_2: float
    line: float  # distance of the two points where the line of action touches the base circles
    reach_1: float  # from the base circle of the pinion to the end of contact at the pinion tip
    reach_2: float  # from the base circle of the gear to the start of contact at the gear tip
    p_bt: float

    @property
    def interferes(self) -> bool:
        return max(self.reach_1, self.reach_2) > self.line * (1.0 + 1e-9)


def working_angle(first: Gear, second: Gear) -> float:
    """Transverse working pressure angle of a pair without backlash."""
    total = involute(first.alpha_t) + 2.0 * math.tan(first.alpha_n) * (first.x + second.x) / (first.z + second.z)
    if total < 0.0:
        raise CalcError(
            "invalid_value",
            "The sum of the profile shifts is so negative that the flanks cannot mesh without backlash.",
            hint="Give larger profile shift coefficients.",
        )
    return inverse_involute(total)


def mesh(calc_id: str, v: dict) -> Mesh:
    first = gear(calc_id, v, "teeth_1", "profile_shift_1")
    second = gear(calc_id, v, "teeth_2", "profile_shift_2")
    base = (first.d_b + second.d_b) / 2.0
    tight = working_angle(first, second)
    a = v["centre_distance"]
    if a is None:
        a, alpha = base / math.cos(tight), tight
    else:
        if a < base / math.cos(tight) * (1.0 - 1e-6):
            raise CalcError(
                "invalid_value",
                f"{calc_id}: at a centre distance of {a:.6g} mm the teeth jam.",
                hint=f"With these profile shifts the least centre distance is {base / math.cos(tight):.6g} mm.",
            )
        alpha = math.acos(min(1.0, base / a))
    tips = []
    for g, name in ((first, "tip_diameter_1"), (second, "tip_diameter_2")):
        tip = v[name] or g.d + 2.0 * g.m_n * (v["addendum_coefficient"] + g.x - v["tip_shortening"])
        if tip <= g.d_b:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: the tip diameter {tip:.6g} mm lies inside the base circle ({g.d_b:.6g} mm).",
                hint=f"Give a larger {name}.",
            )
        tips.append(tip)
    if tips[0] / 2.0 + tips[1] / 2.0 <= a:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the tip circles do not reach each other at a centre distance of {a:.6g} mm.",
            hint=f"The centre distance has to be less than {(tips[0] + tips[1]) / 2.0:.6g} mm.",
        )
    return Mesh(
        first=first,
        second=second,
        a=a,
        alpha_wt=alpha,
        tip_1=tips[0],
        tip_2=tips[1],
        line=a * math.sin(alpha),
        reach_1=math.sqrt(tips[0] ** 2 - first.d_b**2) / 2.0,
        reach_2=math.sqrt(tips[1] ** 2 - second.d_b**2) / 2.0,
        p_bt=math.pi * first.d_b / first.z,
    )
