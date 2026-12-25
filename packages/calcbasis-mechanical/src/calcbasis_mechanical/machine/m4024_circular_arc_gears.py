"""mechanical/M-4024 — circular-arc (Wildhaber-Novikov) helical gears: geometry and contact stress."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._contact import HERTZ, MATERIAL, effective_modulus, hertz_ellipse
from ._drive import positive, whole

CALC_ID = "mechanical/M-4024"
LITVIN = Source(
    title="Litvin, F. L.; Feng, P.-H.; Lagutin, S. A.: Computerized Generation and Simulation of Meshing and Contact of New "
    "Type of Novikov-Wildhaber Helical Gears (NASA/CR-2000-209415)",
    publisher="NASA, 2000",
    license_status="method_cited",
    section="Equation 2.8.7 and tables 6.2.1 to 6.2.4",
    url="https://ntrs.nasa.gov/api/citations/20000120452/downloads/20000120452.pdf",
    note="The proposed flank radii are those of version 2, which the report gives for the Russian and Chinese standards. The "
    "report prints a helix angle of 19.548° with a centre distance of 10 in. The centre distance needs 19.948°, and with "
    "this value the contact ellipses of table 6.2.4 come out.",
)
CURVATURE = Source(
    title="Curvature of flanks cut by a rack with circular-arc profile",
    license_status="own_derivation",
    note="Each gear touches its rack along a line, so its curvature differs from that of the rack only across this line. The "
    "difference follows from the equation of meshing. Both racks touch at the distance ρ_1 from the pitch point.",
)


def _relative_curvatures(convex: float, concave: float, alpha: float, beta: float, rho1: float, rho2: float):
    """Relative curvatures (small, large) of a convex flank on pitch radius ``convex`` and a concave one, or None."""
    sin_a, sin_b, cos_b = math.sin(alpha), math.sin(beta), math.cos(beta)
    s, q = sin_b * sin_b * sin_a, 1.0 - rho1 / rho2
    depth = concave * sin_a - rho1 * (q * cos_b * cos_b + s * sin_a)
    if depth <= 0.0:
        return None
    across = 1.0 / rho1 - 1.0 / rho2 + (q * cos_b) ** 2 / depth
    along = s / (convex + rho1 * s) + s * sin_a / depth
    mixed = q * cos_b * sin_b * sin_a / depth
    root = math.hypot(0.5 * (across - along), mixed)
    mean = 0.5 * (across + along)
    return mean - root, mean + root


def _formula(v, ctx):
    z1, z2 = whole(CALC_ID, v["teeth_1"], "teeth_1", 5), whole(CALC_ID, v["teeth_2"], "teeth_2", 5)
    zones = whole(CALC_ID, v["zones"], "zones", 1)
    m, alpha, beta = v["normal_module"], math.radians(v["pressure_angle"]), math.radians(v["helix_angle"])
    rho1 = v["convex_radius"] if v["convex_radius"] is not None else 1.15 * m
    rho2 = v["concave_radius"] if v["concave_radius"] is not None else 1.29 / 1.15 * rho1
    if rho2 <= rho1 * (1.0 + 1e-6):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the concave flank radius {rho2:.4g} mm is not larger than the convex one, {rho1:.4g} mm.",
            hint="Give a concave_radius a little larger than the convex_radius, for example 1.12 times.",
        )
    d1, d2 = (m * z / math.cos(beta) for z in (z1, z2))
    axial_pitch = math.pi * m / math.sin(beta)
    overlap = v["face_width"] / axial_pitch
    contacts = zones * math.floor(overlap + 1e-9)
    if contacts < 1:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the face width is only {overlap:.3g} axial pitches ({axial_pitch:.4g} mm).",
            hint="Circular-arc gears have no profile contact ratio. Give a face_width of at least one axial pitch.",
        )
    pairs = [_relative_curvatures(d1 / 2.0, d2 / 2.0, alpha, beta, rho1, rho2)]
    if zones == 2:
        pairs.append(_relative_curvatures(d2 / 2.0, d1 / 2.0, alpha, beta, rho1, rho2))
    if None in pairs:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a flank radius of {rho2:.4g} mm is too large for these pitch circles.",
            hint="Take smaller flank radii (about 1.1 to 1.6 times the normal module) or more teeth.",
        )
    tangential = 2000.0 * v["torque_1"] / d1
    normal = v["load_factor"] * tangential / (math.cos(alpha) * math.cos(beta) * contacts)
    modulus = effective_modulus(v)
    a, b, pressure, approach, small, large = max(
        (hertz_ellipse(normal, modulus, *pair) + pair for pair in pairs), key=lambda x: x[2]
    )
    out = {
        "pitch_diameter_1": d1,
        "pitch_diameter_2": d2,
        "centre_distance": (d1 + d2) / 2.0,
        "axial_pitch": axial_pitch,
        "overlap_ratio": overlap,
        "contact_points": float(contacts),
        "contact_force": normal / 1e3,
        "max_pressure": pressure,
        "ellipse_length": 2.0 * a,
        "ellipse_width": 2.0 * b,
        "approach": approach * 1e3,
        "convex_radius_used": rho1,
        "concave_radius_used": rho2,
        "relative_radius_long": 1.0 / small,
        "relative_radius_short": 1.0 / large,
        "tangential_force": tangential / 1e3,
    }
    if rho2 < 1.02 * rho1:
        ctx.warn(
            "radii_too_close",
            "The flank radii differ by less than 2 %. The contact pressure is low on paper, but a small error of the centre "
            "distance moves the contact to the edge of the tooth.",
        )
    error = v["centre_distance_error"]
    if error is not None:
        shifted = math.sin(alpha) - error / (rho2 - rho1)
        if 0.0 < shifted < 1.0:
            out["shifted_pressure_angle"] = math.degrees(math.asin(shifted))
        else:
            ctx.warn(
                "contact_lost",
                "With this error of the centre distance the flanks no longer touch at a point inside the profile. Take radii "
                "that differ more, or hold the centre distance closer.",
            )
    if b > 0.1 * rho1 * 2.0:
        ctx.warn(
            "large_contact", "The contact ellipse is wide against the flank radius. Hertz theory is only an estimate."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Circular-arc (Novikov) gears: geometry and contact stress",
        version="1.0.0",
        summary="Pitch diameters, overlap, number of contact points and Hertz contact stress of helical gears with circular-arc teeth, "
        "and how far an error of the centre distance moves the contact.",
        keywords=(
            "circular arc gear",
            "Novikov gear",
            "Wildhaber-Novikov gear",
            "W-N gear",
            "double circular arc gear",
            "convex concave tooth contact",
            "conformal gear",
            "圆弧齿轮",
            "双圆弧齿轮",
            "诺维科夫齿轮",
            "圆弧齿轮接触应力",
            "圆弧齿轮重合度",
            "GB/T 12759",
        ),
        inputs=(
            positive("teeth_1", "Number of teeth of the pinion.", None, "z_1"),
            positive("teeth_2", "Number of teeth of the wheel.", None, "z_2"),
            positive("normal_module", "Normal module.", "mm", "m_n"),
            Param(
                "helix_angle",
                "Helix angle at the pitch circle.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
                range_reason="the gears need a helix; common values are 10° to 35°",
            ),
            positive("face_width", "Common face width.", "mm", "b"),
            positive("torque_1", "Torque of the pinion.", "N*m", "T_1"),
            Param(
                "zones",
                "Contact zones: 1 for single arcs (only the tip of the pinion is convex), 2 for double circular-arc teeth.",
                symbol="k",
                default=2.0,
                default_reason="double circular-arc teeth",
                hard_min=1.0,
                hard_max=2.0,
                range_reason="a tooth has one or two circular arcs per flank",
            ),
            Param(
                "pressure_angle",
                "Normal pressure angle at the contact point.",
                unit="deg",
                symbol="α",
                default=27.0,
                default_reason="value of the NASA report for the Russian and Chinese standards",
                hard_min=5.0,
                hard_max=60.0,
                range_reason="common values are 20° to 30°",
            ),
            positive("convex_radius", "Radius of the convex flank. Left out: 1.15·m_n.", "mm", "ρ_1", required=False),
            positive("concave_radius", "Radius of the concave flank. Left out: 1.12·ρ_1.", "mm", "ρ_2", required=False),
            positive(
                "load_factor",
                "Factor for shocks and for uneven sharing between the contact points.",
                None,
                "K",
                required=False,
                default=1.0,
                default_reason="nominal load, shared equally",
            ),
            Param(
                "centre_distance_error",
                "Error of the centre distance, positive when it is too large. Left out: not calculated.",
                unit="mm",
                symbol="Δa",
                required=False,
            ),
            *MATERIAL,
        ),
        outputs=(
            Output("pitch_diameter_1", "Pitch diameter of the pinion.", "mm", "d_1"),
            Output("pitch_diameter_2", "Pitch diameter of the wheel.", "mm", "d_2"),
            Output("centre_distance", "Centre distance.", "mm", "a"),
            Output("axial_pitch", "Axial pitch.", "mm", "p_x"),
            Output("overlap_ratio", "Overlap ratio, face width over axial pitch.", "1", "ε_β"),
            Output("contact_points", "Least number of contact points that carry at the same time.", "1", "n"),
            Output("contact_force", "Normal force on one contact point.", "kN", "F_n"),
            Output("max_pressure", "Largest Hertz pressure.", "MPa", "p_max"),
            Output("ellipse_length", "Long axis of the contact ellipse.", "mm", "l_a"),
            Output("ellipse_width", "Short axis of the contact ellipse.", "mm", "l_b"),
            Output("approach", "Elastic approach of the flanks.", "um", "δ"),
            Output(
                "shifted_pressure_angle", "Pressure angle at which the flanks touch with the error Δa.", "deg", "α_e"
            ),
            Output("tangential_force", "Tangential force at the pitch circle.", "kN", "F_t", intermediate=True),
            Output("convex_radius_used", "Radius of the convex flank.", "mm", "ρ_1", intermediate=True),
            Output("concave_radius_used", "Radius of the concave flank.", "mm", "ρ_2", intermediate=True),
            Output(
                "relative_radius_long", "Larger relative radius of curvature, about along the tooth.", "mm", "R_L", True
            ),
            Output(
                "relative_radius_short",
                "Smaller relative radius of curvature, about across the tooth.",
                "mm",
                "R_P",
                True,
            ),
        ),
        formulas=(
            "d = m_n·z/cos β, a = (d_1 + d_2)/2",
            "p_x = π·m_n/sin β, ε_β = b/p_x, n = k·(ε_β rounded down)",
            "F_t = 2·T_1/d_1, F_n = K·F_t/(n·cos α·cos β)",
            "s = sin²β·sin α, q = 1 − ρ_1/ρ_2, N = (d_2/2)·sin α − ρ_1·(q·cos²β + s·sin α)",
            "κ_P = 1/ρ_1 − 1/ρ_2 + q²·cos²β/N, κ_L = s/(d_1/2 + ρ_1·s) + s·sin α/N, κ_M = q·cos β·sin β·sin α/N",
            "1/R_L, 1/R_P = (κ_P + κ_L)/2 ∓ √(((κ_P − κ_L)/2)² + κ_M²)",
            "p_max = 6·F_n/(π·l_a·l_b), l_a and l_b from Hertz theory with R_L and R_P",
            "sin α_e = sin α − Δa/(ρ_2 − ρ_1)",
        ),
        assumptions=(
            "External gears, no profile shift. The centres of the convex arcs lie on the pitch line.",
            "All contact points carry the same load. In the second zone the pinion is concave: d_1 and d_2 change places in κ_P, κ_L, "
            "κ_M and N, and the zone with the higher pressure counts.",
            "New flanks. Running in widens the contact and lowers the pressure.",
        ),
        limitations=(
            "The bending stress of the tooth root is not covered. GB/T 13799 was not read.",
            "The tooth proportions of GB/T 12759 were not read. Give the flank radii of your cutter.",
            "Tilted shafts shift the contact along the tooth and raise the pressure. This is not covered.",
            "No allowable pressure is given. Values for involute gears do not hold for this kind of contact.",
        ),
        sources=(LITVIN, CURVATURE, HERTZ),
        related=("mechanical/M-4003", "mechanical/M-1403", "mechanical/M-4005"),
        formula=_formula,
    )
)
