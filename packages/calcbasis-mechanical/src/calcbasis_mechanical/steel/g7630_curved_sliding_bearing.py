"""mechanical/G-7630 — spherical or cylindrical sliding bearing of a bridge, AASHTO LRFD 14.7.3 after the FHWA superstructure manual."""

from __future__ import annotations

from math import asin, atan, degrees, pi, sin

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7630"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    radius, chord, stress = v["surface_radius"], v["projected_length"], v["contact_stress_limit"]
    if chord >= 2.0 * radius:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the projected length must be below twice the radius. No result is returned.",
            hint="Check projected_length and surface_radius.",
        )
    spherical = v["shape"] == "spherical"
    if spherical:
        area = pi * chord**2 / 4.0
    else:
        if v["cylinder_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a cylindrical bearing needs cylinder_length. No result is returned.",
                hint="Enter the length of the cylinder.",
            )
        area = chord * v["cylinder_length"]
    vertical = area * stress / 1000.0
    half = asin(chord / (2.0 * radius))
    out = {
        "vertical_resistance": vertical,
        "vertical_ratio": v["service_load"] / vertical,
        "half_angle": degrees(half),
    }
    if out["vertical_ratio"] > 1.0:
        ctx.warn("contact_stress", "The contact stress is above its limit.")
    if v["horizontal_load"] > 0.0:
        lean = atan(v["horizontal_load"] / v["permanent_load"])
        left = half - lean - v["rotation"]
        if left <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the resultant leaves the curved surface. No result is returned.",
                hint="Use an outer restraint for the horizontal load, a smaller radius or a longer surface.",
            )
        reach = pi * (radius * sin(left)) ** 2 if spherical else 2.0 * radius * sin(left) * v["cylinder_length"]
        out["horizontal_resistance"] = reach * stress * sin(lean) / 1000.0
        out["horizontal_ratio"] = v["horizontal_load"] / out["horizontal_resistance"]
        out["load_angle"] = degrees(lean)
        if out["horizontal_ratio"] > 1.0:
            ctx.warn("horizontal", "The horizontal load is too large for the curved surface: use an outer restraint.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spherical or cylindrical sliding bridge bearing: contact stress and horizontal load (AASHTO LRFD)",
        version="1.0.0",
        summary="Vertical resistance of a bridge bearing with a curved low-friction surface, and the horizontal load that the curved surface can take without an outer restraint.",
        keywords=(
            "spherical bearing bridge PTFE contact stress",
            "cylindrical sliding bearing AASHTO 14.7.3",
            "curved sliding surface horizontal load resistance",
            "bridge bearing lateral load spherical surface",
            "球型支座 接触应力 AASHTO",
            "柱面 滑动支座 水平力 承载力",
            "桥梁 球形支座 聚四氟乙烯 水平荷载",
        ),
        inputs=(
            Param("shape", "Shape of the sliding surface.", kind="choice", choices=("spherical", "cylindrical")),
            Param("surface_radius", "Radius of the curved surface.", unit="mm", symbol="R", **_POS),
            Param(
                "projected_length",
                "Projected length of the surface across the axis of rotation. Spherical: its projected diameter.",
                unit="mm",
                symbol="L",
                **_POS,
            ),
            Param("cylinder_length", "Length of the cylinder.", unit="mm", symbol="W", required=False, **_POS),
            Param(
                "contact_stress_limit",
                "Average contact stress that the sliding material may take in service.",
                unit="MPa",
                symbol="σ_ss",
                **_POS,
            ),
            Param("service_load", "Largest vertical service load.", unit="kN", symbol="P_s", **_POS),
            Param("permanent_load", "Vertical load from permanent loads, service.", unit="kN", symbol="P_D", **_POS),
            Param(
                "horizontal_load",
                "Horizontal service load on the curved surface.",
                unit="kN",
                symbol="H_s",
                default=0.0,
                default_reason="Taken by an outer restraint.",
                hard_min=0.0,
            ),
            Param(
                "rotation",
                "Largest design rotation for strength.",
                unit="rad",
                symbol="θ_u",
                default=0.0,
                default_reason="No rotation entered.",
                hard_min=0.0,
                hard_max=0.2,
            ),
        ),
        outputs=(
            Output("vertical_ratio", "Vertical load over the resistance.", "1", "η_v"),
            Output("horizontal_ratio", "Horizontal load over the resistance.", "1", "η_h"),
            Output("vertical_resistance", "Vertical load at the contact stress limit.", "kN", "P_r"),
            Output("horizontal_resistance", "Horizontal load that the surface can take.", "kN", "H_r"),
            Output("half_angle", "Half angle of the curved surface.", "deg", "ψ", intermediate=True),
            Output("load_angle", "Angle of the resultant from the vertical.", "deg", "β", intermediate=True),
        ),
        formulas=(
            "Spherical: P_r = π·L²·σ_ss/4",
            "Cylindrical: P_r = L·W·σ_ss",
            "ψ = asin[L/(2R)], β = atan(H_s/P_D), γ = ψ − β − θ_u",
            "Spherical: H_r = π·R²·σ_ss·sin²γ·sin β",
            "Cylindrical: H_r = 2·R·W·σ_ss·sin γ·sin β",
        ),
        assumptions=(
            "Both halves have the same nominal radius.",
            "The surface that stays in contact is centred on the resultant and has the half angle γ. Its projected area times σ_ss gives the resultant.",
        ),
        limitations=(
            "Take the contact stress limit from the specification or from the maker of the sliding material.",
            "Friction, uplift and the metal parts are not checked. For large horizontal loads an outer restraint is more reliable.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "8.2.4.2.3 (pages 8.41 to 8.43)",
                "The manual prints sin γ without the square for the spherical bearing. The projected area of a cap is π·(R·sin γ)², so the square is used here. It gives the lower value.",
            ),
        ),
        related=(
            "mechanical/G-7629",
            "mechanical/G-7631",
        ),
        formula=_formula,
    )
)
