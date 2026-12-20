"""mechanical/G-9204 — fixed industrial stairs to OSHA 29 CFR 1910.25: geometry limits and stringer demand."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9204"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
INCH = 25.4  # mm
LBF = 4.4482216152605  # N

# 29 CFR 1910.25, read on the Cornell LII copy of the eCFR text. Lengths in inches, angles in degrees.
# type: (angle min, angle max, riser min, riser max, tread min, width min, headroom min)
LIMITS = {
    "standard": (30.0, 50.0, None, 9.5, 9.5, 22.0, 80.0),  # (c)(1)–(4), (b)(2) 6 ft 8 in
    "spiral": (None, None, None, 9.5, 7.5, 26.0, 78.0),  # (d)(1)–(4), 6 ft 6 in
    "ship": (50.0, 70.0, 6.5, 12.0, 4.0, 18.0, 80.0),  # (e)(1)–(4)
    "alternating_tread": (50.0, 70.0, None, None, 8.5, 7.0, 80.0),  # (f)(1), (f)(3), (f)(5)
}
LANDING_DEPTH = 30.0  # in, (b)(4)
CONCENTRATED = 1000.0 * LBF  # N, (b)(6)
LIVE_LOAD_MULTIPLE = 5.0  # (b)(6)

OSHA = Source(
    title="29 CFR 1910.25, Stairways (OSHA walking-working surfaces, 2016 rule)",
    license_status="public_domain",
    note="(b)(2) headroom at least 6 ft 8 in; (b)(4) landings at least 30 in deep and as wide as the stair; (b)(6) "
    "stairs designed for at least five times the normal anticipated live load, never less than a concentrated "
    "1,000 lb at any point; (c) standard stairs 30 to 50 degrees, riser at most 9.5 in, tread at least 9.5 in, "
    "width at least 22 in between vertical barriers; (d) spiral stairs clear width 26 in, riser 9.5 in, headroom "
    "6 ft 6 in, tread 7.5 in measured 12 in from the narrow edge; (e) ship stairs 50 to 70 degrees, rise 6.5 to "
    "12 in, tread 4 in, tread width 18 in; (f) alternating tread stairs 50 to 70 degrees, handrails 17 to 24 in "
    "apart, tread 8.5 in (open risers below 9.5 in), tread width 7 in. US federal regulation, public domain.",
)
STATICS = Source(
    title="Stringer as a simply supported inclined beam (elementary statics)",
    license_status="own_derivation",
    note="Stringer bending on the horizontal span L: the uniform live load q on the stair width b shared by the n "
    "stringers, multiplied by 5 as (b)(6) requires, gives 5·q·b·L²/(8n); the 1,000 lb concentrated load at "
    "mid-span on one stringer gives P·L/4. The larger is the moment the stringer must withstand. Angle from "
    "riser and tread: θ = atan(r/g).",
)


def _formula(v, ctx):
    kind = v["stair_type"]
    a_min, a_max, r_min, r_max, g_min, b_min, head_min = LIMITS[kind]
    r = v["riser_height"]
    g = v["tread_depth"]
    b = v["width"]
    angle = v["angle"] if v["angle"] is not None else math.degrees(math.atan2(r, g))
    fails = 0

    def check(ok, code, msg):
        nonlocal fails
        if not ok:
            fails += 1
            ctx.warn(code, msg)

    tol = 1e-9
    if a_min is not None:
        check(a_min - tol <= angle <= a_max + tol, "angle_out_of_range",
              f"The stair angle {angle:.1f}° is outside {a_min:.0f}° to {a_max:.0f}° for {kind} stairs.")  # fmt: skip
    if r_max is not None:
        check(r <= r_max * INCH + tol, "riser_too_high", f"The riser {r:.0f} mm exceeds {r_max} in.")
    if r_min is not None:
        check(r >= r_min * INCH - tol, "riser_too_low", f"The rise {r:.0f} mm is below {r_min} in.")
    check(g >= g_min * INCH - tol, "tread_too_shallow", f"The tread {g:.0f} mm is below {g_min} in.")
    check(b >= b_min * INCH - tol, "too_narrow", f"The width {b:.0f} mm is below {b_min} in.")
    if kind == "alternating_tread" and g < 9.5 * INCH - tol:
        ctx.warn("open_risers_required", "Alternating tread stairs with treads under 9.5 in need open risers.")
    if v["headroom"] is not None:
        check(v["headroom"] >= head_min * INCH - tol, "headroom_too_low",
              f"The headroom {v['headroom']:.0f} mm is below {head_min / 12:.0f} ft {head_min % 12:.0f} in.")  # fmt: skip
    if v["landing_depth"] is not None:
        check(v["landing_depth"] >= LANDING_DEPTH * INCH - tol, "landing_too_short",
              f"The landing {v['landing_depth']:.0f} mm is less than 30 in deep.")  # fmt: skip

    out = {"angle": angle, "checks_failed": fails, "stringer_moment": None, "stringer_ratio": None,
           "uniform_moment": None, "concentrated_moment": None}  # fmt: skip
    span = v["stringer_span"]
    if span is not None:
        n = v["stringers"]
        m_u = LIVE_LOAD_MULTIPLE * v["live_load"] * 1e-3 * b * span**2 / (8.0 * n)  # N·mm (kN/m² → N/mm²)
        m_c = CONCENTRATED * span / 4.0
        m = max(m_u, m_c)
        out.update(uniform_moment=m_u * 1e-6, concentrated_moment=m_c * 1e-6, stringer_moment=m * 1e-6)
        if v["stringer_capacity"] is not None:
            ratio = m * 1e-6 / v["stringer_capacity"]
            out["stringer_ratio"] = ratio
            if ratio > 1.0:
                ctx.warn("stringer_too_weak", f"The stringer needs {m * 1e-6:.2f} kN·m, more than its capacity.")
    elif v["stringer_capacity"] is not None:
        raise CalcError("missing_input", "The stringer check needs the span.", hint="Give stringer_span.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Industrial stairs to OSHA 1910.25: geometry and stringer load",
        version="1.0.0",
        summary=(
            "Checks the angle, riser, tread, width, headroom and landing depth of standard, spiral, ship and "
            "alternating tread stairs against the OSHA general-industry rule, and gives the stringer moment "
            "for five times the live load or the 1,000 lb concentrated load."
        ),
        keywords=(
            "stair OSHA 1910.25",
            "ship stairs",
            "alternating tread stair",
            "stair riser tread limits",
            "stair stringer",
            "钢梯",
            "钢梯 踏步 梯梁",
        ),
        inputs=(
            Param(
                "stair_type",
                "Kind of stair.",
                kind="choice",
                choices=("standard", "spiral", "ship", "alternating_tread"),
                symbol="type",
            ),
            Param("riser_height", "Riser height (vertical rise between treads).", unit="mm", symbol="r", **_POS),
            Param(
                "tread_depth",
                "Tread depth (for spiral stairs measured 12 in from the narrow edge).",
                unit="mm",
                symbol="g",
                **_POS,
            ),
            Param(
                "width",
                "Clear width between vertical barriers (tread width for ship and alternating tread stairs).",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param(
                "angle",
                "Stair angle from the horizontal; leave empty to take atan(r/g).",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "headroom", "Clear headroom above the tread nosings.", unit="mm", symbol="h_c", required=False, **_POS
            ),
            Param(
                "landing_depth",
                "Depth of the landings in the direction of travel.",
                unit="mm",
                symbol="d_L",
                required=False,
                **_POS,
            ),
            Param(
                "stringer_span",
                "Horizontal span of the stringers between supports.",
                unit="mm",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param(
                "live_load",
                "Normal anticipated live load on the stair.",
                unit="kN/m**2",
                symbol="q",
                required=False,
                default=0.0,
                default_reason="Concentrated load only.",
                hard_min=0.0,
            ),
            Param(
                "stringers",
                "Number of stringers sharing the uniform load.",
                symbol="n",
                required=False,
                default=2,
                default_reason="One stringer each side.",
                whole=True,
                hard_min=1,
            ),
            Param(
                "stringer_capacity",
                "Bending capacity of one stringer.",
                unit="kN*m",
                symbol="M_c",
                required=False,
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("angle", "Stair angle used.", "deg", "θ"),
            Output("checks_failed", "Number of geometric limits not met.", "1", "n_fail"),
            Output("stringer_moment", "Moment one stringer must withstand.", "kN*m", "M"),
            Output("stringer_ratio", "M/M_c.", "1", "M/M_c"),
            Output("uniform_moment", "From five times the live load.", "kN*m", "M_q", intermediate=True),
            Output("concentrated_moment", "From 1,000 lb at mid-span.", "kN*m", "M_P", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "standard: 30° ≤ θ ≤ 50°, r ≤ 9.5 in, g ≥ 9.5 in, b ≥ 22 in",
            "ship: 50°–70°, 6.5 ≤ r ≤ 12 in, g ≥ 4 in;   spiral: b ≥ 26 in, g ≥ 7.5 in",
            "headroom ≥ 6 ft 8 in (spiral 6 ft 6 in),   landing ≥ 30 in",
            "M = max(5·q·b·L²/(8n), 1000 lb·L/4)",
        ),
        assumptions=("The stringer is simply supported on its horizontal span.",),
        limitations=(
            "OSHA general industry (Part 1910) only; the Table D-1 alternative for stairs built before 17 January "
            "2017 and the GB 4053 and EN ISO 14122 rules are not covered. Treads and handrails are not checked "
            "here (see G-9203 for rails).",
        ),
        sources=(OSHA, STATICS),
        related=("mechanical/G-9203", "mechanical/G-9205"),
        formula=_formula,
    )
)
