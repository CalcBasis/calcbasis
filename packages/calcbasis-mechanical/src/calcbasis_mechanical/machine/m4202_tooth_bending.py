"""mechanical/M-4202 — tooth root bending stress by the Lewis method."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._gear import ADDENDUM, HELIX, INVOLUTE, MODULE, PRESSURE, TEETH, gear, involute, shift, virtual_teeth
from ._strength import need, optional

CALC_ID = "mechanical/M-4202"
LEWIS = Source(
    title="Gear tooth as a cantilever of equal strength (Lewis)",
    license_status="own_derivation",
    note="The normal force at the tooth meets the centre line of the tooth at the load height. A parabola from there touches the tooth "
    "outline where the bending stress is largest. The outline is the involute and the root curve that a rack with a rounded tip cuts; "
    "the touching point is found numerically and not read from a table.",
)


class _Outline:
    """Half of one tooth of a spur gear with the module 1; the tooth stands upright on the y axis."""

    def __init__(self, v, teeth: float, calc_id: str = CALC_ID):
        self.alpha = math.radians(v["pressure_angle"])
        x, dedendum, rho = v["profile_shift"], v["dedendum_coefficient"], v["root_radius_coefficient"]
        self.teeth, self.r, self.rho = teeth, teeth / 2.0, rho
        self.base = self.r * math.cos(self.alpha)
        self.half_base = (math.pi / 2.0 + 2.0 * x * math.tan(self.alpha)) / teeth + involute(self.alpha)
        self.depth = dedendum - x - rho  # centre of the rack tip rounding below the rolling line
        self.side = math.pi / 4.0 - (dedendum - rho) * math.tan(self.alpha) - rho / math.cos(self.alpha)
        if self.side < 0.0:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: a rounding of {rho:g} does not fit on the tip of the rack.",
                hint="Give a smaller root_radius_coefficient or dedendum_coefficient.",
            )
        if self.depth <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{calc_id}: with this profile shift the tool does not reach below the reference circle.",
                hint="Give a smaller profile_shift.",
            )

    def root(self, psi: float) -> tuple[float, float]:
        """Point of the root curve; psi runs from the pressure angle (flank) to 90° (root circle)."""
        reach = self.depth / math.sin(psi) + self.rho
        x, y = reach * math.cos(psi), self.r - reach * math.sin(psi)
        turn = (self.depth / math.tan(psi) - self.side) / self.r
        half = math.pi / self.teeth - math.atan2(x, y) + turn
        size = math.hypot(x, y)
        return size * math.sin(half), size * math.cos(half)

    def flank(self, radius: float) -> tuple[float, float]:
        half = self.half_base - involute(math.acos(min(1.0, self.base / radius)))
        return radius * math.sin(half), radius * math.cos(half)


def _least(function, low: float, high: float) -> tuple[float, float]:
    """(place, value) of the smallest value between low and high."""
    count = 200
    step = (high - low) / count
    best = min(range(count + 1), key=lambda i: function(low + i * step))
    a, b = low + max(best - 1, 0) * step, low + min(best + 1, count) * step
    golden = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(80):
        c, d = b - golden * (b - a), a + golden * (b - a)
        a, b = (a, d) if function(c) < function(d) else (c, b)
    place = (a + b) / 2.0
    return place, function(place)


def weakest(tooth: _Outline, slope: float) -> tuple[float, float, float]:
    """(chord, bending lever, load angle) of the weakest section; the load meets the flank where its pressure angle has the tangent slope."""
    load_angle = slope - tooth.half_base
    height = tooth.base / math.cos(load_angle)

    def strength(point: tuple[float, float]) -> float:
        lever = height - point[1]
        return point[0] ** 2 / lever if lever > 1e-9 else math.inf

    psi, least = _least(lambda p: strength(tooth.root(p)), tooth.alpha, math.pi / 2.0)
    point = tooth.root(psi)
    join = max(math.hypot(*tooth.root(tooth.alpha)), tooth.base)
    top = tooth.base * math.hypot(1.0, slope)
    if join < top:
        radius, value = _least(lambda r: strength(tooth.flank(r)), join, top)
        if value < least:
            point = tooth.flank(radius)
    return 2.0 * point[0], height - point[1], load_angle


def _formula(v, ctx):
    g = gear(CALC_ID, v)
    m = g.m_n
    given = exactly_one(CALC_ID, v, "torque", "tangential_force")
    force = v["tangential_force"] if given == "tangential_force" else 2e3 * v["torque"] / g.d
    teeth = virtual_teeth(g)
    tooth = _Outline(v, teeth)
    tip = tooth.r + v["addendum_coefficient"] + g.x
    if tip <= tooth.base or tooth.flank(tip)[0] <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tooth comes to a point below its tip circle, or the tip lies inside the base circle.",
            hint="Check profile_shift and addendum_coefficient; mechanical/M-4008 gives the limits.",
        )
    slope = math.sqrt((tip / tooth.base) ** 2 - 1.0)
    if v["load_position"] == "single_contact":
        need(CALC_ID, v, "single_contact", "contact_ratio")
        ratio = v["contact_ratio"]
        if not 1.0 <= ratio < 2.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a contact ratio of {ratio:g} has no single tooth contact.",
                hint="Give a contact ratio from 1 to below 2, or use load_position tip.",
            )
        slope -= (ratio - 1.0) * 2.0 * math.pi / teeth
        if slope <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the point of single contact lies below the base circle.",
                hint="Check contact_ratio; mechanical/M-4007 calculates it.",
            )
    chord, lever, load_angle = weakest(tooth, slope)
    lewis = chord**2 / (6.0 * lever)
    turn = math.cos(load_angle) / math.cos(tooth.alpha)
    stress = force * v["load_factor"] * turn / (v["face_width"] * m * lewis)
    out = {
        "bending_stress": stress,
        "lewis_form_factor": lewis,
        "form_factor": turn / lewis,
        "root_chord": chord * m,
        "bending_lever": lever * m,
        "load_direction_angle": math.degrees(load_angle),
        "tangential_force_result": force,
        "virtual_teeth": teeth,
    }
    if v["allowable_stress"] is not None:
        out["utilization"] = stress / v["allowable_stress"]
        out["allowable_torque"] = force * g.d / 2e3 / out["utilization"]
        out["required_width"] = v["face_width"] * out["utilization"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overloaded", "The bending stress is above the allowable stress.")
    straight = tooth.depth + tooth.rho * math.sin(tooth.alpha)  # end of the straight flank of the tool
    if straight > tooth.r * math.sin(tooth.alpha) ** 2 * (1.0 + 1e-9):
        ctx.warn(
            "undercut",
            "The tool cuts into the foot of the teeth. The weaker tooth is counted; positive profile shift avoids it.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gear tooth bending stress (Lewis)",
        version="1.0.1",
        summary="Nominal bending stress at the root of a spur or helical gear tooth with the Lewis form factor calculated from the real "
        "tooth outline, for the load at the tip or at the highest point of single tooth contact.",
        keywords=(
            "Lewis bending stress",
            "Lewis form factor",
            "gear tooth bending",
            "tooth root stress",
            "gear face width from bending",
            "齿根弯曲应力",
            "刘易斯公式",
            "齿形系数",
            "齿轮弯曲强度",
            "轮齿折断",
        ),
        inputs=(
            MODULE,
            TEETH,
            positive("face_width", "Width of the teeth in mesh.", "mm", "b"),
            optional("torque", "Torque of this gear. Give this or tangential_force.", "N*m", "T"),
            optional("tangential_force", "Tangential force on the reference circle.", "N", "F_t"),
            positive(
                "load_factor",
                "Factor for shocks, speed and uneven load along the tooth.",
                None,
                "K",
                required=False,
                default=1.0,
                default_reason="static, evenly spread load",
            ),
            HELIX,
            PRESSURE,
            shift(),
            ADDENDUM,
            Param(
                "dedendum_coefficient",
                "Dedendum of the basic rack over the module.",
                symbol="h_f*",
                default=1.25,
                default_reason="standard basic rack of ISO 53",
                hard_min=0.5,
                hard_max=2.0,
            ),
            Param(
                "root_radius_coefficient",
                "Rounding at the tip of the rack tool over the module.",
                symbol="ρ_f*",
                default=0.38,
                default_reason="largest rounding of the standard basic rack of ISO 53",
                hard_min=0.0,
                hard_max=0.6,
            ),
            Param(
                "load_position",
                "tip: the whole load at the tip, for gears of ordinary accuracy; single_contact: at the highest point where one pair "
                "of teeth carries alone, for accurate gears.",
                kind="choice",
                choices=("tip", "single_contact"),
                default="tip",
                default_reason="on the safe side",
            ),
            optional(
                "contact_ratio", "Transverse contact ratio, for single_contact; from mechanical/M-4007.", None, "ε_α"
            ),
            optional("allowable_stress", "Allowable nominal bending stress of the tooth.", "MPa", "σ_zul"),
        ),
        outputs=(
            Output("bending_stress", "Nominal bending stress at the weakest section.", "MPa", "σ_b"),
            Output("utilization", "Stress over allowable stress.", "1", "u"),
            Output("allowable_torque", "Torque of this gear at the allowable stress.", "N*m", "T_zul"),
            Output("required_width", "Face width for the allowable stress.", "mm", "b_req"),
            Output("lewis_form_factor", "Lewis form factor.", "1", "Y"),
            Output("form_factor", "Stress over F_t·K/(b·m_n), with the direction of the force.", "1", "Y_F"),
            Output("root_chord", "Thickness of the tooth at the weakest section.", "mm", "s_F"),
            Output("bending_lever", "Height of the force above the weakest section.", "mm", "h_F"),
            Output("load_direction_angle", "Angle of the force to the normal of the tooth centre line.", "deg", "φ_L"),
            Output("tangential_force_result", "Tangential force on the reference circle.", "N", "F_0"),
            Output("virtual_teeth", "Teeth of the equal spur gear.", "1", "z_v"),
        ),
        formulas=(
            "F_0 = 2·T/d, d = z·m_n/cos β, z_v = z/(cos²β_b·cos β)",
            "φ_L = tan α_L − s_b/d_b, h_L = d_b/(2·cos φ_L), s_b = tooth thickness on the base circle",
            "tan α_L = √(d_a² − d_b²)/d_b; single contact: less (ε_α − 1)·2·π/z_v",
            "weakest section: smallest s²/h along the tooth outline",
            "Y = s_F²/(6·h_F·m_n), Y_F = cos φ_L/(Y·cos α_n)",
            "σ_b = K·F_0·Y_F/(b·m_n), T_zul = T·σ_zul/σ_b, b_req = b·σ_b/σ_zul",
        ),
        assumptions=(
            "The teeth are cut by a rack-shaped tool or a hob with the given tip rounding.",
            "One tooth carries the whole force, spread evenly over the face width.",
            "Helical gears are replaced by a spur gear with z_v teeth and the normal module.",
        ),
        limitations=(
            "The stress peak in the rounding is not included; the allowable stress has to belong to nominal stresses.",
            "The radial part of the force, which presses the tooth, is left out.",
            "This is a first check. Gears that matter are rated by ISO 6336 or AGMA 2001.",
            "Internal gears are not covered.",
        ),
        sources=(LEWIS, INVOLUTE),
        related=("mechanical/M-4203", "mechanical/M-4201", "mechanical/M-4007", "mechanical/M-4008"),
        formula=_formula,
    )
)
