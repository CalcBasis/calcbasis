"""mechanical/G-9203 — guardrail to OSHA 29 CFR 1910.29(b) or IBC 1607.7: geometry limits, post and rail bending."""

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
# IBC 1607.7.1: 50 plf in any direction at the top (20 plf for I-3, F, H, S areas not accessible to the public with
# an occupant load under 50; one- and two-family dwellings only the concentrated load); 1607.7.1.1: 200 lb, not
# concurrent with the line load; 1607.7.1.2: intermediate rails, balusters and panels 50 lb on 1 ft².
FOOT = 304.8  # mm
IBC_LINE = {"general": 50.0 * LBF / FOOT, "industrial_restricted": 20.0 * LBF / FOOT, "one_two_family": 0.0}
IBC_COMPONENT = 50.0 * LBF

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
IBC = Source(
    title="International Building Code 1607.7.1, loads on handrails and guards, as adopted in 780 CMR (Massachusetts "
    "State Building Code) 1607.7",
    license_status="public_domain",
    note="1607.7.1: handrails and guards resist 50 plf (0.73 kN/m) applied in any direction at the top; exception "
    "1: one- and two-family dwellings only the single concentrated load; exception 2: Group I-3, F, H and S areas "
    "not accessible to the public with an occupant load under 50, 20 plf (0.29 kN/m). 1607.7.1.1: a single "
    "concentrated load of 200 lb (0.89 kN) in any direction at any point along the top, not concurrent with the "
    "line load. 1607.7.1.2: intermediate rails, balusters and panel fillers resist 50 lb (0.22 kN) on 1 ft². Read "
    "on the published 780 CMR text; adopted codes are free to read.",
)
STATICS = Source(
    title="Post as a cantilever and rail as a simple span (elementary statics)",
    license_status="own_derivation",
    note="The concentrated load is applied outward at the top of one post (post base moment P·h) and at mid-span of "
    "the top rail between posts, taken as simply supported (M = P·s/4, conservative for a continuous rail). Under "
    "the IBC line load w a post carries its tributary length s (M = w·s·h) and the rail w·s²/8; the larger of the "
    "concentrated and line load effects governs. The IBC component load is applied as a point load at mid-span of "
    "the intermediate rail. The "
    "rule gives a load to withstand, not a stress limit: the strength the user enters decides the margin.",
)


def _formula(v, ctx):
    h, s = v["top_rail_height"], v["post_spacing"]
    f = v["design_strength"]
    osha = v["code"] == "osha"
    if osha and h < TOP_HEIGHT - TOP_TOLERANCE - 1e-9:
        ctx.warn(
            "top_rail_too_low",
            f"The top rail at {h:.0f} mm is below 42 in − 3 in = {TOP_HEIGHT - TOP_TOLERANCE:.1f} mm.",
        )
    if osha and h > TOP_HEIGHT + TOP_TOLERANCE + 1e-9:
        ctx.warn(
            "top_rail_above_45_in",
            "The top rail is above 45 in; (b)(1)(ii) allows this only when all other criteria are met.",
        )
    wall = v["wall_height"]
    mid = v["midrail_height"]
    opening = v["largest_opening"]
    if mid is not None and mid >= h:
        raise CalcError("invalid_value", "The midrail must be below the top rail.", hint="Check midrail_height.")
    if osha and wall < WALL_EXEMPTION:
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
    if osha and rail_size is not None and rail_size < MIN_RAIL_SIZE - 1e-9:
        ctx.warn("rail_too_thin", "Top rails and midrails must be at least 0.25 in in diameter or thickness.")

    line = 0.0 if osha else IBC_LINE[v["ibc_occupancy"]]  # N/mm
    post_m = max(TOP_LOAD * h, line * s * h)  # N·mm
    rail_m = max(TOP_LOAD * s / 4.0, line * s**2 / 8.0)
    mid_load = MIDRAIL_LOAD if osha else IBC_COMPONENT
    mid_m = mid_load * s / 4.0
    post_sigma = post_m / v["post_section_modulus"]
    rail_sigma = rail_m / v["rail_section_modulus"]
    if post_sigma > f:
        ctx.warn("post_overstressed", f"The post base stress {post_sigma:.0f} MPa exceeds {f:.0f} MPa.")
    if rail_sigma > f:
        ctx.warn("rail_overstressed", f"The top rail stress {rail_sigma:.0f} MPa exceeds {f:.0f} MPa.")
    out = {
        "top_load": TOP_LOAD,
        "midrail_load": mid_load,
        "line_load": line if not osha else None,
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
        name="Guardrail to OSHA 1910.29 or IBC 1607.7: height, openings and post and rail bending",
        version="1.1.0",
        summary=(
            "Checks a guardrail against the OSHA general-industry rule (top rail height 42 in ± 3 in, midrail or "
            "openings no wider than 19 in, 200 lb on the top rail, 150 lb on the midrail) or takes the IBC 1607.7 "
            "loads (50 plf or 200 lb, 50 lb on components), then the bending of a post and of the rails."
        ),
        keywords=(
            "guardrail",
            "OSHA 1910.29",
            "handrail post",
            "railing post 200 lb",
            "IBC guard load 50 plf",
            "platform railing",
            "防护栏杆",
            "栏杆立柱",
        ),
        inputs=(
            Param(
                "code",
                "Rule for the loads (and, for OSHA, the geometry).",
                kind="choice",
                choices=("osha", "ibc"),
                symbol="code",
                required=False,
                default="osha",
                default_reason="OSHA general industry, as in version 1.0.0.",
            ),
            Param(
                "ibc_occupancy",
                "IBC case: general, I-3/F/H/S areas not open to the public with fewer than 50 "
                "occupants (20 plf), or one- and two-family dwellings (no line load).",
                kind="choice",
                choices=tuple(IBC_LINE),
                symbol="occ",
                required=False,
                default="general",
                default_reason="50 plf.",
            ),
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
            Output("post_moment", "Post base moment under 200 lb at the top (or the IBC line load).", "kN*m", "M_p"),
            Output("post_stress", "M_p/W_p.", "MPa", "σ_p"),
            Output("post_ratio", "σ_p/f.", "1", "σ_p/f"),
            Output("rail_moment", "Top rail moment under 200 lb at mid-span (or the IBC line load).", "kN*m", "M_r"),
            Output("rail_stress", "M_r/W_r.", "MPa", "σ_r"),
            Output("rail_ratio", "σ_r/f.", "1", "σ_r/f"),
            Output("midrail_moment", "Midrail moment under 150 lb (IBC 50 lb) at mid-span.", "kN*m", "M_m"),
            Output("max_post_deflection", "Outward deflection of the post top under 200 lb.", "mm", "δ"),
            Output("top_load", "OSHA top rail load, 200 lb.", "N", "P", intermediate=True),
            Output("midrail_load", "Midrail load: OSHA 150 lb, IBC 50 lb.", "N", "P_m", intermediate=True),
            Output("line_load", "IBC line load on the top rail.", "kN/m", "w", intermediate=True),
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
            "P = 200 lb = 890 N,   M_p = max(P·h, w·s·h),   M_r = max(P·s/4, w·s²/8)",
            "IBC: w = 50 plf (20 plf restricted industrial),   M_m = P_m·s/4",
            "σ = M/W,   δ = P·h³/(3EI_p)",
        ),
        assumptions=(
            "The post is fixed at its base; the load is outward at the top rail; the rail spans simply between posts.",
        ),
        limitations=(
            "OSHA general industry (Part 1910) or IBC 1607.7 loads; the IBC guard height and opening rules (1015) and "
            "GB 4053.3 are not covered. The base plate, anchors and welds of the post are not checked.",
        ),
        sources=(OSHA, IBC, STATICS),
        related=("mechanical/G-9204", "mechanical/G-9205"),
        formula=_formula,
    )
)
