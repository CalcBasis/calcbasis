"""mechanical/M-4601 — geometry of a cylindrical worm and its wheel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._bevel_worm import AXIAL_MODULE, IS_3734, WHEEL_TEETH, WORM_PRESSURE, WORM_STARTS
from ._drive import exactly_one, positive, whole
from ._gear_train import nasa

CALC_ID = "mechanical/M-4601"

DEPTH = Source(
    title="Tooth depth of worm gears",
    license_status="own_derivation",
    note="Worm addendum m and total depth 2.2·m·cos γ. This gives the tip and root diameters of table 1 of IS 3734 to the last "
    "digit in the rows compared (1 to 5 starts, modules 0.55 to 14.5 mm). The wheel is set so that both gears "
    "have the same bottom clearance, 0.2·m·cos γ.",
)


def _formula(v, ctx):
    starts = whole(CALC_ID, v["starts"], "the number of starts", 1)
    teeth = whole(CALC_ID, v["wheel_teeth"], "the number of teeth of the wheel", starts)
    m, alpha = v["module"], math.radians(v["pressure_angle"])
    quotient = v["diameter_quotient"]
    if exactly_one(CALC_ID, v, "diameter_quotient", "worm_diameter") == "worm_diameter":
        quotient = v["worm_diameter"] / m
    d1, d2 = quotient * m, teeth * m
    lead_angle = math.atan(starts / quotient)
    m_n = m * math.cos(lead_angle)
    a0 = (d1 + d2) / 2.0
    if v["centre_distance"] is None:
        x = v["profile_shift"] or 0.0
    elif v["profile_shift"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: both a centre distance and a profile shift are given.",
            hint="Give one of centre_distance and profile_shift; the other one is calculated.",
        )
    else:
        x = (v["centre_distance"] - a0) / m
    a = a0 + x * m
    if abs(x) > 1.0:
        ctx.warn(
            "large_profile_shift",
            f"The wheel needs a profile shift of {x:.2f}·m. Values beyond ±1 undercut or thin the wheel teeth; change the number "
            "of teeth, the diameter quotient or the module.",
        )
    root = d1 - 2.0 * (2.2 * m_n - m)
    if root <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the worm has no core left (root diameter {root:.3g} mm).",
            hint="Take a larger diameter quotient.",
        )
    base_lead = math.acos(math.cos(lead_angle) * math.cos(alpha))
    return {
        "lead_angle": math.degrees(lead_angle),
        "worm_reference_diameter": d1,
        "worm_tip_diameter": d1 + 2.0 * m,
        "worm_root_diameter": root,
        "wheel_reference_diameter": d2,
        "wheel_throat_diameter": d2 + 2.0 * (2.0 * m_n - m + x * m),
        "wheel_root_diameter": d2 - 2.0 * (m + 0.2 * m_n - x * m),
        "centre_distance_result": a,
        "profile_shift_result": x,
        "gear_ratio": teeth / starts,
        "quotient_result": quotient,
        "axial_pitch": math.pi * m,
        "lead": math.pi * m * starts,
        "normal_module": m_n,
        "axial_pressure_angle": math.degrees(math.atan(math.tan(alpha) / math.cos(lead_angle))),
        "base_diameter": d1 * math.tan(lead_angle) / math.tan(base_lead),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Worm gear geometry",
        version="1.0.0",
        summary=(
            "Lead angle, diameters of worm and wheel, centre distance or profile shift, lead and pressure angles of a cylindrical "
            "worm gear from module, starts, teeth and diameter quotient."
        ),
        keywords=(
            "worm gear geometry",
            "lead angle",
            "diameter quotient",
            "worm wheel diameter",
            "worm centre distance",
            "worm lead",
            "ZI worm",
            "involute helicoid worm",
            "蜗杆传动几何",
            "蜗轮蜗杆",
            "导程角",
            "直径系数",
            "蜗杆中心距",
        ),
        inputs=(
            AXIAL_MODULE,
            WORM_STARTS,
            WHEEL_TEETH,
            positive(
                "diameter_quotient",
                "Reference diameter of the worm over the module. Give this or the worm diameter.",
                None,
                "q",
                required=False,
                soft_min=6.0,
                soft_max=20.0,
                range_reason="IS 3734 uses quotients from 6.5 to 20",
            ),
            positive("worm_diameter", "Reference diameter of the worm.", "mm", "d_1", required=False),
            positive(
                "centre_distance",
                "Centre distance wanted, for the profile shift of the wheel. Leave out for a wheel without shift.",
                "mm",
                "a",
                required=False,
            ),
            Param(
                "profile_shift",
                "Profile shift coefficient of the wheel, instead of the centre distance.",
                unit="1",
                symbol="x",
                required=False,
                hard_min=-2.0,
                hard_max=2.0,
            ),
            WORM_PRESSURE,
        ),
        outputs=(
            Output("centre_distance_result", "Centre distance.", "mm", "a"),
            Output("lead_angle", "Lead angle on the reference cylinder of the worm.", "deg", "γ"),
            Output("profile_shift_result", "Profile shift coefficient of the wheel.", "1", "x"),
            Output("worm_reference_diameter", "Reference diameter of the worm.", "mm", "d_1"),
            Output("worm_tip_diameter", "Tip diameter of the worm.", "mm", "d_a1"),
            Output("worm_root_diameter", "Root diameter of the worm.", "mm", "d_f1"),
            Output("wheel_reference_diameter", "Reference diameter of the wheel.", "mm", "d_2"),
            Output("wheel_throat_diameter", "Throat (tip) diameter of the wheel in its middle plane.", "mm", "d_a2"),
            Output("wheel_root_diameter", "Root diameter of the wheel in its middle plane.", "mm", "d_f2"),
            Output("gear_ratio", "Ratio, z_2/z_1.", "1", "i"),
            Output("quotient_result", "Diameter quotient.", "1", "q"),
            Output("axial_pitch", "Axial pitch of the worm.", "mm", "p_x"),
            Output("lead", "Lead of the worm.", "mm", "p_z"),
            Output("normal_module", "Normal module.", "mm", "m_n"),
            Output("axial_pressure_angle", "Pressure angle in the axial section.", "deg", "α_x"),
            Output("base_diameter", "Base diameter of an involute helicoid (ZI) worm.", "mm", "d_b1"),
        ),
        formulas=(
            "d_1 = q·m, d_2 = z_2·m, tan γ = z_1/q",
            "a = (d_1 + d_2)/2 + x·m",
            "p_x = π·m, p_z = z_1·p_x, m_n = m·cos γ",
            "d_a1 = d_1 + 2·m, d_f1 = d_1 − 2·m·(2.2·cos γ − 1)",
            "d_a2 = d_2 + 2·m·(2·cos γ − 1 + x)",
            "d_f2 = d_2 − 2·m·(1 + 0.2·cos γ − x)",
            "tan α_x = tan α_n/cos γ",
            "d_b1 = d_1·tan γ/tan γ_b, cos γ_b = cos γ·cos α_n",
        ),
        assumptions=(
            "Shafts at right angles; the pitch surface of the worm is its reference cylinder.",
            "Lead angle, diameters and pitches hold for every flank form (ZA, ZN, ZI, ZK); the base diameter only for ZI.",
        ),
        limitations=(
            "Tooth depths follow IS 3734. Other standards use a dedendum of 1.2·m; follow the drawing of the maker.",
            "IS 3734 makes some worms with a large lead angle less deep to avoid undercut; that is not included.",
            "Face width, outside diameter of the wheel rim and length of the worm are design choices and not calculated.",
        ),
        sources=(
            IS_3734,
            DEPTH,
            nasa(
                "2.3",
                "Read for the lead angle tan λ = L/(π·D_w), the lead L = N_w·p_a and the centre distance (D_w + D_G)/2.",
            ),
        ),
        related=("mechanical/M-4602", "mechanical/M-4604", "mechanical/M-4605", "mechanical/M-4019"),
        formula=_formula,
    )
)
