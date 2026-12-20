"""mechanical/G-9203 — guardrail to OSHA 29 CFR 1910.29(b): geometry limits and post and rail bending."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9203"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
INCH = 25.4  # mm
LBF = 4.4482216152605  # N

# 29 CFR 1910.29(b), read on the Cornell LII copy of the eCFR text.
TOP_HEIGHT = 42.0 * INCH  # (b)(1): 42 in ± 3 in
TOP_TOLERANCE = 3.0 * INCH
MIN_DEFLECTED_HEIGHT = 39.0 * INCH  # (b)(4)
WALL_EXEMPTION = 21.0 * INCH  # (b)(2): no midrail needed above a 21 in wall or parapet
MAX_OPENING = 19.0 * INCH  # (b)(2)(iii), (iv)
MIN_RAIL_SIZE = 0.25 * INCH  # (b)(9)
TOP_LOAD = 200.0 * LBF  # (b)(3): 200 lb downward or outward within 2 in of the top edge
MIDRAIL_LOAD = 150.0 * LBF  # (b)(5)

OSHA = Source(
    title="29 CFR 1910.29(b), Guardrail systems (OSHA walking-working surfaces, 2016 rule)",
    license_status="public_domain",
    note="(b)(1) top edge 42 in (107 cm) ± 3 in above the walking-working surface; (b)(2) midrails, screens or "
    "mesh unless a wall or parapet at least 21 in high; (b)(2)(i) midrail midway between the top edge and the "
    "surface; (b)(2)(iii)/(iv) balusters no more than 19 in apart, openings not more than 19 in wide; (b)(3) top "
    "edge withstands at least 200 lb (890 N) downward or outward within 2 in of the top edge; (b)(4) under that "
    "load the top edge must not deflect below 39 in; (b)(5) midrails and screens withstand 150 lb (667 N) in any "
    "downward or outward direction; (b)(9) rails at least 0.25 in in diameter or thickness. US federal "
    "regulation, public domain.",
)
STATICS = Source(
    title="Post as a cantilever and rail as a simple span (elementary statics)",
    license_status="own_derivation",
    note="The OSHA load is applied outward at the top of one post (post base moment P·h) and at mid-span of the "
    "top rail between posts, taken as simply supported (M = P·s/4, conservative for a continuous rail). The "
    "rule gives a load to withstand, not a stress limit: the strength the user enters decides the margin.",
)


def _formula(v, ctx):
    h, s = v["top_rail_height"], v["post_spacing"]
    f = v["design_strength"]
    if h < TOP_HEIGHT - TOP_TOLERANCE - 1e-9:
        ctx.warn(
            "top_rail_too_low",
            f"The top rail at {h:.0f} mm is below 42 in − 3 in = {TOP_HEIGHT - TOP_TOLERANCE:.1f} mm.",
        )
    if h > TOP_HEIGHT + TOP_TOLERANCE + 1e-9:
        ctx.warn(
            "top_rail_above_45_in",
            "The top rail is above 45 in; (b)(1)(ii) allows this only when all other criteria are met.",
        )
    wall = v["wall_height"]
    mid = v["midrail_height"]
    opening = v["largest_opening"]
    if wall < WALL_EXEMPTION:
        if mid is None and opening is None:
            ctx.warn(
                "no_intermediate_member",
                "Without a 21 in wall or parapet, (b)(2) needs a midrail, screen, mesh or balusters.",
            )
        if opening is not None and opening > MAX_OPENING + 1e-9:
            ctx.warn("opening_too_large", f"The opening {opening:.0f} mm exceeds 19 in ({MAX_OPENING:.1f} mm).")
        if mid is not None:
            if mid >= h:
                raise CalcError(
                    "invalid_value", "The midrail must be below the top rail.", hint="Check midrail_height."
                )
    rail_size = v["rail_size"]
    if rail_size is not None and rail_size < MIN_RAIL_SIZE - 1e-9:
        ctx.warn("rail_too_thin", "Top rails and midrails must be at least 0.25 in in diameter or thickness.")

    post_m = TOP_LOAD * h  # N·mm
    rail_m = TOP_LOAD * s / 4.0
    mid_m = MIDRAIL_LOAD * s / 4.0
    post_sigma = post_m / v["post_section_modulus"]
    rail_sigma = rail_m / v["rail_section_modulus"]
    if post_sigma > f:
        ctx.warn("post_overstressed", f"The post base stress {post_sigma:.0f} MPa exceeds {f:.0f} MPa.")
    if rail_sigma > f:
        ctx.warn("rail_overstressed", f"The top rail stress {rail_sigma:.0f} MPa exceeds {f:.0f} MPa.")
    out = {
        "top_load": TOP_LOAD,
        "midrail_load": MIDRAIL_LOAD,
        "post_moment": post_m * 1e-6,
        "post_stress": post_sigma,
        "post_ratio": post_sigma / f,
        "rail_moment": rail_m * 1e-6,
        "rail_stress": rail_sigma,
        "rail_ratio": rail_sigma / f,
        "midrail_moment": mid_m * 1e-6,
        "ideal_midrail_height": h / 2.0,
        "max_post_deflection": None,
    }
    e = v["elastic_modulus"]
    i = v["post_inertia"]
    if i is not None:
        out["max_post_deflection"] = TOP_LOAD * h**3 / (3.0 * e * i)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Guardrail to OSHA 1910.29: height, openings and post and rail bending",
        version="1.0.0",
        summary=(
            "Checks a guardrail against the OSHA general-industry rule: top rail height 42 in ± 3 in, midrail or "
            "openings no wider than 19 in, then the bending of a post and of the top rail under the 200 lb test "
            "load (and the midrail under 150 lb)."
        ),
        keywords=(
            "guardrail",
            "OSHA 1910.29",
            "handrail post",
            "railing post 200 lb",
            "platform railing",
            "防护栏杆",
            "栏杆立柱",
        ),
        inputs=(
            Param(
                "top_rail_height",
                "Height of the top edge of the top rail above the walking surface.",
                unit="mm",
                symbol="h",
                **_POS,
            ),
            Param("post_spacing", "Spacing of the posts (span of the top rail).", unit="mm", symbol="s", **_POS),
            Param(
                "post_section_modulus",
                "Elastic section modulus of a post about the outward bending axis.",
                unit="mm**3",
                symbol="W_p",
                **_POS,
            ),
            Param(
                "rail_section_modulus",
                "Elastic section modulus of the top rail about the outward bending axis.",
                unit="mm**3",
                symbol="W_r",
                **_POS,
            ),
            Param(
                "design_strength",
                "Stress the members may reach under the OSHA load (the user's choice, for example the yield strength).",
                unit="MPa",
                symbol="f",
                **_POS,
            ),
            Param(
                "midrail_height",
                "Height of the midrail, if there is one.",
                unit="mm",
                symbol="h_m",
                required=False,
                **_POS,
            ),
            Param(
                "largest_opening",
                "Largest opening between balusters or in a screen, if they are used instead of a midrail.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "wall_height",
                "Height of a wall or parapet under the rail.",
                unit="mm",
                symbol="h_w",
                required=False,
                default=0.0,
                default_reason="Open edge.",
                hard_min=0.0,
            ),
            Param(
                "rail_size",
                "Smallest diameter or thickness of the rails.",
                unit="mm",
                symbol="d",
                required=False,
                **_POS,
            ),
            Param(
                "post_inertia",
                "Second moment of area of a post, for the deflection at the top.",
                unit="mm**4",
                symbol="I_p",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                required=False,
                default=200000.0,
                default_reason="Steel, as in AISC 360.",
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("post_moment", "Post base moment under 200 lb at the top.", "kN*m", "M_p"),
            Output("post_stress", "M_p/W_p.", "MPa", "σ_p"),
            Output("post_ratio", "σ_p/f.", "1", "σ_p/f"),
            Output("rail_moment", "Top rail moment under 200 lb at mid-span.", "kN*m", "M_r"),
            Output("rail_stress", "M_r/W_r.", "MPa", "σ_r"),
            Output("rail_ratio", "σ_r/f.", "1", "σ_r/f"),
            Output("midrail_moment", "Midrail moment under 150 lb at mid-span.", "kN*m", "M_m"),
            Output("max_post_deflection", "Outward deflection of the post top under 200 lb.", "mm", "δ"),
            Output("top_load", "OSHA top rail load, 200 lb.", "N", "P", intermediate=True),
            Output("midrail_load", "OSHA midrail load, 150 lb.", "N", "P_m", intermediate=True),
            Output(
                "ideal_midrail_height",
                "Midway between the top edge and the walking surface, (b)(2)(i).",
                "mm",
                "h_m,mid",
                intermediate=True,
            ),
        ),  # fmt: skip
        formulas=(
            "39 in ≤ h ≤ 45 in (42 in ± 3 in),   openings ≤ 19 in",
            "P = 200 lb = 890 N,   M_p = P·h,   M_r = P·s/4,   M_m = 150 lb·s/4",
            "σ = M/W,   δ = P·h³/(3EI_p)",
        ),
        assumptions=(
            "The post is fixed at its base; the load is outward at the top rail; the rail spans simply between posts.",
        ),
        limitations=(
            "OSHA general industry (Part 1910) only; ASCE 7 4.5, IBC and GB 4053.3 loads are not covered. The base "
            "plate, anchors and welds of the post are not checked.",
        ),
        sources=(OSHA, STATICS),
        related=("mechanical/G-9204", "mechanical/G-9205"),
        formula=_formula,
    )
)
