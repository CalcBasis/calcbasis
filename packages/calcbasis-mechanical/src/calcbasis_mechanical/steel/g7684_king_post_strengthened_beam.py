"""mechanical/G-7684 — beam strengthened from below with a king post or queen post tie, own statics after FHWA-RD-78-133."""

from __future__ import annotations

from math import hypot

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7684"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    span, sag, area, inertia = v["span"] * 1000.0, v["sag"], v["beam_area"], v["beam_inertia"]
    post = span / 2.0 if v["post_position"] is None else v["post_position"] * 1000.0
    if post > span / 2.0 * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the post stands beyond midspan. No result is returned.",
            hint="Enter the distance from the nearer support. Leave it out for one post at midspan.",
        )
    post = min(post, span / 2.0)
    early, late, point = v["dead_load"], v["added_load"], v["point_load"] * 1000.0
    slope = hypot(post, sag)
    sine, cosine = sag / slope, post / slope
    stiff, tie = v["elastic_modulus"], v["tie_modulus"] * v["tie_area"]
    # Movement of the tie anchors per unit force in the sloping part of the tie
    bending = sine**2 * (2.0 * post**3 / 3.0 + post**2 * (span - 2.0 * post)) / (stiff * inertia)
    axial = cosine**2 * span / (stiff * area)
    stretch = (2.0 * slope + cosine**2 * (span - 2.0 * post)) / tie
    push = late * post * (span**3 - 2.0 * post**2 * span + post**3) / 12.0
    push += point * post * (3.0 * span**2 - 4.0 * post**2) / 24.0
    growth = sine * push / (stiff * inertia) / (bending + axial + stretch)
    first = v["tie_tension"] * 1000.0
    force = first + growth

    def bend(x, load, tip, pull):
        return load * x * (span - x) / 2.0 + tip * x / 2.0 - pull * sine * min(x, post)

    def range_of(load, tip, pull):
        turn = (load * span / 2.0 + tip / 2.0 - pull * sine) / load if load > 0.0 else 0.0
        places = [0.0, min(max(turn, 0.0), post), post, span / 2.0]
        values = [bend(x, load, tip, pull) for x in places]
        return max(values), min(values)

    before = early * span**2 / 8.0
    sagging_1, hogging_1 = range_of(early, 0.0, first)
    sagging, hogging = range_of(early + late, point, force)
    bare = (early + late) * span**2 / 8.0 + point * span / 4.0
    modulus = v["section_modulus"]
    squeeze = force * cosine / area
    peak = max(sagging, -hogging) / modulus
    peak_1 = max(sagging_1, -hogging_1) / modulus + first * cosine / area
    stress = max(squeeze + peak, peak_1)
    out = {
        "tie_force": force / 1000.0,
        "tie_force_growth": growth / 1000.0,
        "tie_stress": force / v["tie_area"],
        "tie_use": force / v["tie_area"] / v["tie_allowable"],
        "greatest_moment": sagging / 1.0e6,
        "least_moment": min(hogging, hogging_1) / 1.0e6,
        "moment_without_tie": bare / 1.0e6,
        "moment_ratio": sagging / bare,
        "beam_compression": force * cosine / 1000.0,
        "beam_stress": stress,
        "beam_use": stress / v["beam_allowable"],
        "post_force": (force * sine if post < span / 2.0 else 2.0 * force * sine) / 1000.0,
        "stress_before": before / modulus,
        "stress_after_tensioning": peak_1,
    }
    if min(hogging, hogging_1) < 0.0:
        ctx.warn(
            "hogging",
            "The tie bends the beam upwards at some point. Check a composite deck and the bracing of the bottom flange.",
        )
    if max(out["tie_use"], out["beam_use"]) > 1.0:
        ctx.warn("overstressed", "The beam or the tie is above its allowable stress.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Beam strengthened with a king post or queen post tie",
        version="1.0.0",
        summary="Tie force, moments and stresses of a simply supported steel beam after a tensioned rod and one or two posts are added below it.",
        keywords=(
            "king post truss beam strengthening",
            "queen post tie rod under beam",
            "trussed beam external tie rod",
            "strengthen bridge stringer tension rod posts",
            "下撑式 拉杆 加固梁",
            "张弦 撑杆 加固 钢梁",
            "体外拉杆 撑杆 钢梁加固",
        ),
        inputs=(
            Param(
                "span", "Span of the beam between supports. The tie is anchored there.", unit="m", symbol="L", **_POS
            ),
            Param(
                "post_position",
                "Distance from each support to its post. Left out: one post at midspan.",
                unit="m",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "sag",
                "Height from the axis of the beam at the supports down to the tie at the posts.",
                unit="mm",
                symbol="h",
                **_POS,
            ),
            Param("beam_area", "Area of the beam.", unit="mm^2", symbol="A", **_POS),
            Param("beam_inertia", "Moment of inertia of the beam.", unit="mm^4", symbol="I", **_POS),
            Param("section_modulus", "Smaller section modulus of the beam.", unit="mm^3", symbol="S", **_POS),
            Param("tie_area", "Area of all tie rods together.", unit="mm^2", symbol="A_t", **_POS),
            Param(
                "tie_tension",
                "Tension given to the tie when it is installed, in the sloping part.",
                unit="kN",
                symbol="T_0",
                default=0.0,
                default_reason="Tie made snug only.",
                hard_min=0.0,
            ),
            Param(
                "dead_load",
                "Uniform load on the beam before the tie is tensioned.",
                unit="N/mm",
                symbol="w_1",
                hard_min=0.0,
            ),
            Param(
                "added_load",
                "Uniform load that comes later, such as live load.",
                unit="N/mm",
                symbol="w_2",
                default=0.0,
                default_reason="Point load only.",
                hard_min=0.0,
            ),
            Param(
                "point_load",
                "Later point load at midspan.",
                unit="kN",
                symbol="P",
                default=0.0,
                default_reason="Uniform load only.",
                hard_min=0.0,
            ),
            Param(
                "beam_allowable",
                "Allowable stress of the beam for compression with bending.",
                unit="MPa",
                symbol="f_b",
                **_POS,
            ),
            Param("tie_allowable", "Allowable stress of the tie.", unit="MPa", symbol="f_t", **_POS),
            Param(
                "elastic_modulus",
                "Elastic modulus of the beam.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Structural steel.",
                **_POS,
            ),
            Param(
                "tie_modulus",
                "Elastic modulus of the tie.",
                unit="MPa",
                symbol="E_t",
                default=200000.0,
                default_reason="Steel rods. Strands are softer.",
                **_POS,
            ),
        ),
        outputs=(
            Output("beam_use", "Greatest beam stress over the allowable one. At most 1.", "1", "η_b"),
            Output("tie_use", "Tie stress over the allowable one. At most 1.", "1", "η_t"),
            Output("tie_force", "Tie force under all loads.", "kN", "T"),
            Output("tie_force_growth", "Part of the tie force from the later loads.", "kN", "X"),
            Output("tie_stress", "Tie stress.", "MPa", "f_T"),
            Output("greatest_moment", "Greatest sagging moment under all loads.", "kN*m", "M_max"),
            Output(
                "least_moment",
                "Least moment after tensioning or under all loads. Negative means hogging.",
                "kN*m",
                "M_min",
            ),
            Output("moment_without_tie", "Midspan moment without the tie.", "kN*m", "M_b"),
            Output("moment_ratio", "Greatest sagging moment over the one without the tie.", "1", "k_M"),
            Output("beam_compression", "Compression in the beam from the tie.", "kN", "N_b"),
            Output("beam_stress", "Greatest stress in the beam, all stages after tensioning.", "MPa", "f_B"),
            Output("post_force", "Force in each post.", "kN", "V_p"),
            Output("stress_before", "Beam stress before the tie is tensioned.", "MPa", "f_1", intermediate=True),
            Output(
                "stress_after_tensioning",
                "Beam stress right after the tie is tensioned.",
                "MPa",
                "f_2",
                intermediate=True,
            ),
        ),
        formulas=(
            "l = √(a² + h²); s = h/l; c = a/l; a = L/2 for one post",
            "D_b = s²·(2·a³/3 + a²·(L − 2·a))/(E·I)",
            "D_a = c²·L/(E·A)",
            "D_t = (2·l + c²·(L − 2·a))/(E_t·A_t)",
            "B = w_2·a·(L³ − 2·a²·L + a³)/12 + P·a·(3·L² − 4·a²)/24",
            "X = s·B/(E·I·(D_b + D_a + D_t)); T = T_0 + X",
            "M(x) = (w_1 + w_2)·x·(L − x)/2 + P·x/2 − T·s·min(x; a) for x ≤ L/2",
            "N_b = T·c; f_B = N_b/A + max|M|/S",
            "V_p = 2·T·s for one post; T·s for each of two posts",
        ),
        assumptions=(
            "Beam, tie and posts stay elastic. The posts do not shorten, and they are pinned to the beam and the tie.",
            "The tie is anchored on the axis of the beam above the supports. It is held at the foot of each post, so its flat part carries T·c.",
            "The later loads are symmetric about midspan.",
        ),
        limitations=(
            "Buckling of the beam under compression with bending is only covered by the allowable stress that you enter.",
            "The growth of the moments from the compression and the deflection is not counted.",
            "Wheel loads away from midspan, anchorages, posts, their bracing and fatigue of the threads need their own checks.",
            "Measure the tension while the rods are tightened, because a small error in the turns changes it a lot.",
            "The report dates from 1978 and gives only the concept. Take the strengths and load factors from the rules of your project.",
        ),
        sources=(
            Source(
                title="Force method for a beam with a posted tie: one redundant force, bending of the beam, shortening of the beam and stretch of the tie",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Unit force in the sloping tie: moment −s·x up to the post and −s·a between the posts, compression c in the beam, tension c in the flat part of the tie.",
            ),
            fhwa(
                "extending_life",
                "Steel structures, page 28, and Kingpost Truss, page 59",
                "Concept only. The report prints no formulas.",
            ),
        ),
        related=(
            "mechanical/G-7678",
            "mechanical/G-7681",
        ),
        formula=_formula,
    )
)
