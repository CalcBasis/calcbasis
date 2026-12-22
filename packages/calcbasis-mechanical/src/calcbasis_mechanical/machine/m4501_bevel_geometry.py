"""mechanical/M-4501 — geometry of straight bevel gears."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._bevel_worm import BEVEL, CONES, bevel
from ._gear import ADDENDUM
from ._gear_train import nasa

CALC_ID = "mechanical/M-4501"


def _formula(v, ctx):
    g = bevel(CALC_ID, v, ctx)
    m, x, alpha = v["module"], v["profile_shift"], math.radians(v["pressure_angle"])
    result = {
        "pitch_angle_1": math.degrees(g.delta_1),
        "pitch_angle_2": math.degrees(g.delta_2),
        "pitch_diameter_1": g.d1,
        "pitch_diameter_2": g.d2,
        "cone_distance": g.cone,
        "mean_module": m * g.mean,
        "mean_diameter_1": g.d1 * g.mean,
        "mean_diameter_2": g.d2 * g.mean,
        "largest_face_width": g.cone / 3.0,
        "gear_ratio": g.z2 / g.z1,
    }
    for number, z, delta, d, shift in ((1, g.z1, g.delta_1, g.d1, x), (2, g.z2, g.delta_2, g.d2, -x)):
        head = m * (v["addendum_coefficient"] + shift)
        foot = m * (v["dedendum_coefficient"] - shift)
        virtual = z / math.cos(delta)
        result[f"tip_angle_{number}"] = math.degrees(delta + math.atan(head / g.cone))
        result[f"root_angle_{number}"] = math.degrees(delta - math.atan(foot / g.cone))
        result[f"tip_diameter_{number}"] = d + 2.0 * head * math.cos(delta)
        result[f"crown_distance_{number}"] = g.cone * math.cos(delta) - head * math.sin(delta)
        result[f"virtual_teeth_{number}"] = virtual
        least = v["addendum_coefficient"] - virtual * math.sin(alpha) ** 2 / 2.0
        if shift < least - 1e-9:
            ctx.warn(
                f"undercut_{number}",
                f"Gear {number} has {virtual:.1f} virtual teeth; without undercut it needs a profile shift of at least "
                f"{least:.3f}, but has {shift:g}.",
            )
    return result


def _both(name: str, text: str, unit: str, symbol: str) -> tuple[Output, Output]:
    return (
        Output(f"{name}_1", f"{text} of the pinion.", unit, f"{symbol}1"),
        Output(f"{name}_2", f"{text} of the gear.", unit, f"{symbol}2"),
    )


register(
    Calculation(
        id=CALC_ID,
        name="Straight bevel gear geometry",
        version="1.0.0",
        summary=(
            "Pitch, tip and root angles, cone distance, tip diameters, mean module and virtual numbers of teeth of a straight bevel "
            "gear pair for any shaft angle."
        ),
        keywords=(
            "bevel gear geometry",
            "pitch cone angle",
            "cone distance",
            "mitre gear",
            "bevel gear tip diameter",
            "face angle",
            "virtual number of teeth bevel",
            "锥齿轮几何",
            "伞齿轮",
            "分锥角",
            "锥距",
            "当量齿数",
        ),
        inputs=(
            *BEVEL,
            Param(
                "pressure_angle",
                "Pressure angle.",
                unit="deg",
                symbol="α",
                default=20.0,
                default_reason="usual for straight bevel gears",
                hard_min=5.0,
                hard_max=35.0,
            ),
            ADDENDUM,
            Param(
                "dedendum_coefficient",
                "Dedendum at the large end over the module.",
                unit="1",
                symbol="h_f*",
                default=1.25,
                default_reason="as the basic rack of cylindrical gears (ISO 53)",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "profile_shift",
                "Profile shift coefficient of the pinion; the gear gets the same with the opposite sign.",
                unit="1",
                symbol="x_1",
                default=0.0,
                default_reason="no profile shift",
                hard_min=-0.9,
                hard_max=0.9,
            ),
        ),
        outputs=(
            *_both("pitch_angle", "Pitch angle", "deg", "δ_"),
            Output("cone_distance", "Outer cone distance.", "mm", "R_e"),
            *_both("pitch_diameter", "Outer pitch diameter", "mm", "d_e"),
            *_both("tip_diameter", "Outer tip diameter", "mm", "d_ae"),
            *_both("tip_angle", "Tip (face) angle", "deg", "δ_a"),
            *_both("root_angle", "Root angle", "deg", "δ_f"),
            *_both("crown_distance", "Distance from the apex to the outer tip edge, along the axis,", "mm", "t_e"),
            Output("mean_module", "Transverse module in the middle of the face width.", "mm", "m_m"),
            *_both("mean_diameter", "Mean pitch diameter", "mm", "d_m"),
            *_both("virtual_teeth", "Virtual number of teeth", "1", "z_v"),
            Output(
                "largest_face_width",
                "One third of the cone distance, the usual limit of the face width.",
                "mm",
                "b_max",
            ),
            Output("gear_ratio", "Gear ratio.", "1", "u"),
        ),
        formulas=(
            "tan δ_1 = sin Σ/(z_2/z_1 + cos Σ), δ_2 = Σ − δ_1",
            "d_e = m_e·z, R_e = d_e1/(2·sin δ_1)",
            "h_a1 = (h_a* + x_1)·m_e, h_a2 = (h_a* − x_1)·m_e",
            "d_ae = d_e + 2·h_a·cos δ, t_e = R_e·cos δ − h_a·sin δ",
            "δ_a = δ + arctan(h_a/R_e), δ_f = δ − arctan(h_f/R_e)",
            "m_m = m_e·(1 − b/(2·R_e)), d_m = z·m_m",
            "z_v = z/cos δ",
        ),
        assumptions=(
            "Standard taper: pitch, tip and root cones meet in one apex.",
            "Undercut is checked on the virtual spur gear of the back cone (Tredgold).",
        ),
        limitations=(
            "Tip cones parallel to the mating root cone, uniform depth and spiral bevel or hypoid gears have other angles.",
            "ISO 23509 was not available; compare with it where drawings have to follow that standard.",
        ),
        sources=(
            CONES,
            nasa(
                "2.2, equation 22",
                "Read for the virtual number of teeth N/cos Γ (Tredgold's approximation) and for the limit of the face width, one "
                "third of the cone distance.",
            ),
        ),
        related=("mechanical/M-4504", "mechanical/M-4003", "mechanical/M-4019"),
        formula=_formula,
    )
)
