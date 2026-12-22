"""mechanical/M-4013 — root fillet of a spur gear cut with a rack-shaped tool."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import whole
from ._gear import INVOLUTE, MODULE, PRESSURE, TEETH, involute, shift
from ._strength import bisect, optional
from .m4202_tooth_bending import _Outline

CALC_ID = "mechanical/M-4013"
TROCHOID = Source(
    title="Root curve cut by a rack with a rounded tip",
    license_status="own_derivation",
    note="The rack rolls on the reference circle. The centre of its tip rounding, h below the rolling line, describes a trochoid, and the "
    "fillet is the curve at the distance ρ_f from it. The common normal always passes through the rolling point.",
)


def _formula(v, ctx):
    teeth, m = whole(CALC_ID, v["teeth"], "the number of teeth", 4), v["module"]
    tooth = _Outline(v, teeth, CALC_ID)
    r, alpha, rho, depth = tooth.r, tooth.alpha, tooth.rho, tooth.depth
    root = r - depth - rho
    if root <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the tool cuts to the centre of the gear.",
            hint="Take more teeth or a larger profile_shift.",
        )
    straight = depth + rho * math.sin(alpha)
    undercut = straight > r * math.sin(alpha) ** 2 * (1.0 + 1e-9)

    def inside(psi: float) -> float:
        """How far the root curve lies inside the involute, as an angle; negative outside."""
        x, y = tooth.root(psi)
        size = math.hypot(x, y)
        if size <= tooth.base:
            return 1.0
        return tooth.half_base - involute(math.acos(tooth.base / size)) - math.atan2(x, y)

    if undercut:
        steps = 400
        low = high = math.pi / 2.0
        for i in range(1, steps + 1):
            low = math.pi / 2.0 - (math.pi / 2.0 - alpha) * i / steps
            if inside(low) < 0.0:
                break
            high = low
        else:
            low = alpha
        meet = bisect(inside, low, high) if inside(low) < 0.0 else alpha
        form = math.hypot(*tooth.root(meet))
        ctx.warn("undercut", "The tool cuts away part of the involute at the foot. Positive profile shift avoids it.")
    else:
        form = math.hypot(tooth.base, r * math.sin(alpha) - straight / math.sin(alpha))

    def slope(psi: float) -> float:
        """Angle between the fillet and the centre line of the tooth."""
        return psi - math.pi / teeth - (depth / math.tan(psi) - tooth.side) / r

    def fillet(psi: float) -> float:
        return rho + depth**2 / (math.sin(psi) * (depth + r * math.sin(psi) ** 2))

    out = {
        "root_diameter": 2.0 * root * m,
        "form_diameter": 2.0 * form * m,
        "base_diameter": 2.0 * tooth.base * m,
        "root_radius": fillet(math.pi / 2.0) * m,
        "least_shift": v["profile_shift"] + straight - r * math.sin(alpha) ** 2,
        "undercut": 1.0 if undercut else 0.0,
        "root_land": 2.0 * tooth.side / r * root * m,
    }
    wanted = math.radians(30.0)
    if slope(alpha) < wanted < slope(math.pi / 2.0):
        psi = bisect(lambda p: slope(p) - wanted, alpha, math.pi / 2.0)
        x, y = tooth.root(psi)
        out["critical_thickness"] = 2.0 * x * m
        out["critical_radius"] = fillet(psi) * m
        out["critical_diameter"] = 2.0 * math.hypot(x, y) * m
        out["notch_parameter"] = x / fillet(psi)
    if v["contact_diameter"] is not None:
        out["contact_margin"] = (v["contact_diameter"] - out["form_diameter"]) / 2.0
        if out["contact_margin"] < 0.0:
            ctx.warn(
                "fillet_interference",
                "The mating tip runs below the start of the involute and cuts into the fillet. Shorten the mating tooth or shift the profile.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gear root fillet from the rack cutter",
        version="1.0.0",
        summary="Root diameter, start of the usable involute, fillet radius and thickness at the 30° tangent of a spur gear cut by a hob or rack.",
        keywords=(
            "gear root fillet",
            "trochoid root curve",
            "form diameter gear",
            "start of active profile",
            "30 degree tangent",
            "undercut hob",
            "齿根过渡曲线",
            "齿根圆",
            "渐开线起始圆",
            "30°切线",
            "齿根圆角半径",
        ),
        inputs=(
            MODULE,
            TEETH,
            PRESSURE,
            shift(),
            Param(
                "dedendum_coefficient",
                "Addendum of the tool over the module, which cuts the dedendum of the gear.",
                symbol="h_f*",
                default=1.25,
                default_reason="standard basic rack of ISO 53",
                hard_min=0.5,
                hard_max=2.0,
            ),
            Param(
                "root_radius_coefficient",
                "Rounding at the tip of the tool over the module.",
                symbol="ρ_f*",
                default=0.38,
                default_reason="largest rounding of the standard basic rack of ISO 53",
                hard_min=0.0,
                hard_max=0.6,
            ),
            optional(
                "contact_diameter",
                "Diameter at which the tip of the mating gear leaves this tooth, for a check.",
                "mm",
                "d_Nf",
            ),
        ),
        outputs=(
            Output("root_diameter", "Root diameter.", "mm", "d_f"),
            Output("form_diameter", "Diameter at which the usable involute begins.", "mm", "d_Ff"),
            Output("base_diameter", "Base diameter.", "mm", "d_b"),
            Output("undercut", "1 if the tooth is undercut, else 0.", "1", "U"),
            Output("least_shift", "Smallest profile shift without undercut.", "1", "x_min"),
            Output("root_radius", "Radius of the fillet at the root circle, its smallest one.", "mm", "ρ_0"),
            Output("root_land", "Length of the root circle between two fillets.", "mm", "e_f"),
            Output("critical_thickness", "Tooth thickness where the 30° tangents touch the fillet.", "mm", "s_Fn"),
            Output("critical_radius", "Radius of the fillet there.", "mm", "ρ_F"),
            Output("critical_diameter", "Diameter on which these points lie.", "mm", "d_Fn"),
            Output("notch_parameter", "Half thickness over fillet radius there.", "1", "q_s"),
            Output("contact_margin", "Distance from the fillet to the lowest contact.", "mm", "c_F"),
        ),
        formulas=(
            "r = z·m/2, h = (h_f* − x − ρ_f*)·m, ρ_f = ρ_f*·m, d_f = 2·(r − h − ρ_f)",
            "h_Ff = h + ρ_f·sin α, x_min = x + h_Ff/m − z·sin² α/2",
            "d_Ff = 2·√(r_b² + (r·sin α − h_Ff/sin α)²); if undercut: crossing point",
            "ρ(ψ) = ρ_f + h²/(sin ψ·(h + r·sin² ψ)), ρ_0 = ρ_f + h²/(h + r)",
            "s_Fn, ρ_F, d_Fn: point of the fillet with a tangent at 30°",
            "q_s = s_Fn/(2·ρ_F), c_F = (d_Nf − d_Ff)/2",
        ),
        assumptions=(
            "The tool is a rack or a hob without protuberance, and the gear is finished with it (no grinding stock).",
            "ψ is the angle of the common normal to the rolling line; it runs from α at the flank to 90° at the root circle.",
        ),
        limitations=(
            "Spur gears only. Gears shaped with a pinion cutter have another fillet.",
            "ISO 6336-3 was not used; its stress correction needs more than the notch parameter.",
        ),
        sources=(TROCHOID, INVOLUTE),
        related=("mechanical/M-4202", "mechanical/M-4007", "mechanical/M-4006"),
        formula=_formula,
    )
)
