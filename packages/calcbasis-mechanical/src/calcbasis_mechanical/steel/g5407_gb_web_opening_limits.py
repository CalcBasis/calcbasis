"""mechanical/G-5407 — GB 50017 detailing limits for circular and rectangular web openings in beams."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5407"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.5.2",
    note="Recommended limits for web openings, with h the beam depth: circular opening diameter up to 0.70·h; "
    "rectangular opening depth up to 0.50·h and length up to h and up to 3 times its depth; clear distance "
    "between circular openings at least 0.25·h, and from a rectangular opening to the next opening at least "
    "h and at least the length of the rectangular opening; tee sections above and below at least 0.15·h "
    "deep, and for rectangular openings at least 0.25·h from the opening edge to the outer face of the "
    "flange; opening length or diameter not more than 12 times the tee depth; no opening within h of the "
    "beam end; circular openings up to h/3 in diameter need no reinforcement; yield strength not above "
    "420 MPa. Method cited; text not reproduced. Checked against a public online copy of the text of "
    "GB 50017-2017 on 2026-12-19.",
)

SHAPES = ("circular", "rectangular")


def _formula(v, ctx):
    shape = v["shape"]
    h, d = v["beam_depth"], v["opening_depth"]
    top = v["tee_depth_top"]
    bottom = h - d - top
    if bottom <= 0.0:
        raise CalcError(
            "invalid_value",
            "The opening and the top tee leave no section below the opening.",
            hint="opening_depth plus tee_depth_top must be less than beam_depth.",
        )
    if shape == "rectangular":
        if v["opening_length"] is None:
            raise CalcError(
                "invalid_value",
                "A rectangular opening needs its length.",
                hint="Enter opening_length, measured along the beam.",
            )
        length = v["opening_length"]
        depth_limit = 0.5 * h
        tee_limit = 0.25 * h
        spacing_limit = max(h, length)
    else:
        if v["opening_length"] is not None:
            raise CalcError(
                "invalid_value",
                "A circular opening has no separate length.",
                hint="Leave opening_length out; opening_depth is the diameter.",
            )
        length = d
        depth_limit = 0.7 * h
        tee_limit = 0.15 * h
        spacing_limit = 0.25 * h
    tee = min(top, bottom)
    checks = {
        "depth_utilisation": d / depth_limit,
        "tee_utilisation": tee_limit / tee,
        "tee_slenderness_utilisation": length / tee / 12.0,
    }
    out = {
        "depth_limit": depth_limit,
        "tee_depth_limit": tee_limit,
        "tee_depth_bottom": bottom,
        "tee_slenderness": length / tee,
        "spacing_limit": spacing_limit,
        "end_distance_limit": h,
    }
    if shape == "rectangular":
        out["length_limit"] = min(h, 3.0 * d)
        checks["length_utilisation"] = length / out["length_limit"]
        ctx.warn("stiffen_edges", "Rectangular openings should have longitudinal and transverse edge stiffeners.")
    else:
        out["unreinforced_limit"] = h / 3.0
        if d > h / 3.0:
            ctx.warn(
                "reinforcement_needed", "Diameter above h/3: reinforce with a ring stiffener, sleeve or ring plate."
            )
    if v["clear_spacing"] is not None:
        checks["spacing_utilisation"] = spacing_limit / v["clear_spacing"]
    if v["end_distance"] is not None:
        checks["end_distance_utilisation"] = h / v["end_distance"]
    out.update(checks)
    out["governing_utilisation"] = max(checks.values())
    if out["governing_utilisation"] > 1.0:
        ctx.warn("limits_exceeded", "At least one recommended limit of clause 6.5.2 is exceeded.")
    if v["yield_strength"] is not None and v["yield_strength"] > 420.0:
        ctx.warn(
            "yield_strength_too_high", "Beams with web openings must not use steel with yield strength above 420 MPa."
        )
    return out


def _opt(name, description, unit, symbol):
    return Param(name, description, unit=unit, symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Web opening detailing limits (GB 50017)",
        version="1.0.0",
        summary=(
            "Checks a circular or rectangular web opening of a steel beam against the detailing limits of "
            "GB 50017 clause 6.5.2: opening size, depth and slenderness of the tee sections, spacing, distance "
            "from the beam end, and whether a circular opening needs reinforcement."
        ),
        keywords=(
            "GB 50017 web opening limits",
            "beam web penetration size spacing",
            "circular web opening reinforcement",
            "rectangular web opening tee depth",
            "腹板开孔梁",
            "腹板开孔 构造限值",
            "孔口补强",
            "梁腹板开洞 尺寸",
        ),
        inputs=(
            Param("shape", "Shape of the opening.", kind="choice", choices=SHAPES),
            Param("beam_depth", "Overall depth of the beam.", unit="mm", symbol="h", **_POS),
            Param(
                "opening_depth",
                "Diameter of a circular opening or depth of a rectangular one.",
                unit="mm",
                symbol="d_0",
                **_POS,
            ),
            Param(
                "tee_depth_top",
                "Depth of the tee above the opening, from the opening edge to the outer face of the top flange.",
                unit="mm",
                symbol="h_t",
                **_POS,
            ),
            _opt("opening_length", "Length of a rectangular opening along the beam.", "mm", "a_0"),
            _opt("clear_spacing", "Clear distance to the next opening.", "mm", "s"),
            _opt("end_distance", "Distance from the beam end to the opening edge.", "mm", "c"),
            _opt("yield_strength", "Nominal yield strength of the steel.", "MPa", "f_y"),
        ),
        outputs=(
            Output("governing_utilisation", "Largest of the limit ratios; 1.0 or less meets all limits.", "1", "u_max"),
            Output("depth_utilisation", "Opening depth over its limit.", "1", "u_d"),
            Output("length_utilisation", "Rectangular opening length over its limit.", "1", "u_a"),
            Output("tee_utilisation", "Least tee depth limit over the smaller tee depth.", "1", "u_t"),
            Output("tee_slenderness_utilisation", "Opening length over 12 times the smaller tee depth.", "1", "u_s"),
            Output("spacing_utilisation", "Spacing limit over the clear spacing.", "1", "u_p"),
            Output("end_distance_utilisation", "Beam depth over the end distance.", "1", "u_e"),
            Output("depth_limit", "Largest opening depth.", "mm", "d_0,max"),
            Output("length_limit", "Largest length of a rectangular opening.", "mm", "a_0,max"),
            Output("tee_depth_limit", "Least tee depth.", "mm", "h_t,min"),
            Output("spacing_limit", "Least clear distance to the next opening.", "mm", "s_min"),
            Output("end_distance_limit", "Least distance from the beam end.", "mm", "c_min"),
            Output("unreinforced_limit", "Largest circular opening without reinforcement.", "mm", "d_0,u"),
            Output("tee_depth_bottom", "Depth of the tee below the opening.", "mm", "h_b", intermediate=True),
            Output("tee_slenderness", "Opening length over the smaller tee depth.", "1", "a_0/h_t", intermediate=True),
        ),
        formulas=(
            "circular: d_0 ≤ 0.7·h, h_t ≥ 0.15·h, s ≥ 0.25·h",
            "rectangular: d_0 ≤ 0.5·h, a_0 ≤ h, a_0 ≤ 3·d_0",
            "rectangular: h_t ≥ 0.25·h, s ≥ h, s ≥ a_0",
            "a_0/h_t ≤ 12, c ≥ h",
            "circular, d_0 ≤ h/3: no reinforcement",
        ),
        assumptions=(
            "The spacing limit for a circular opening assumes that the next opening is circular too; next to a "
            "rectangular opening use the rectangular limit.",
        ),
        limitations=(
            "These are detailing limits only. The bending and shear resistance at the opening and of the tees "
            "(clause 6.5.1) must be checked separately.",
            "Sizes of ring stiffeners, sleeves and edge stiffeners are not checked.",
            "In seismic design no opening is allowed in the zone of knee braces and beam-to-column joints.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-5401", "mechanical/G-5403", "mechanical/G-5410"),
        formula=_formula,
    )
)
