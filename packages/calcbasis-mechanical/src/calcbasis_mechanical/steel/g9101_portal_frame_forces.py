"""mechanical/G-9101 — moments and reactions of a rectangular portal frame, pinned or fixed bases."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g9001_plane_truss_forces import _invert

CALC_ID = "mechanical/G-9101"

SLOPE_DEFLECTION = Source(
    title="Slope-deflection analysis of a single-bay rectangular portal frame; the results agree with the "
    "rigid frame formulas of Kleinlogel (Rahmenformeln)",
    license_status="public_domain",
    note="Unknowns: the rotations of the two eaves joints and the sway. Equations: moment equilibrium of each "
    "eaves joint and horizontal equilibrium of the frame. Axial and shear deformation are neglected.",
)


def analyse(
    span: float,
    height: float,
    ei_column: float,
    ei_beam: float,
    fixed: bool,
    beam_load: float,
    eaves_load: float,
    column_load: float,
) -> dict[str, float]:
    """Slope-deflection solution in consistent units; clockwise member end moments are positive."""
    kc = ei_column / height
    kb = ei_beam / span
    fem_bc = -beam_load * span**2 / 12.0
    fem_cb = beam_load * span**2 / 12.0
    if fixed:
        fem_ab = -column_load * height**2 / 12.0
        fem_ba = column_load * height**2 / 12.0
        # M_BA = kc(4θB − 6ψ) + fem_ba ; M_AB = kc(2θB − 6ψ) + fem_ab ; same for the right column without load
        near, sway_near, far, sway_far = 4.0 * kc, -6.0 * kc, 2.0 * kc, -6.0 * kc
    else:
        fem_ab = 0.0
        fem_ba = column_load * height**2 / 8.0
        near, sway_near, far, sway_far = 3.0 * kc, -3.0 * kc, 0.0, 0.0
    # unknowns: θB, θC, ψ
    rows = [
        [near + 4.0 * kb, 2.0 * kb, sway_near],
        [2.0 * kb, near + 4.0 * kb, sway_near],
        [(near + far) / height, (near + far) / height, 2.0 * (sway_near + sway_far) / height],
    ]
    rhs = [
        -(fem_ba + fem_bc),
        -fem_cb,
        -((fem_ab + fem_ba) / height - column_load * height / 2.0 + eaves_load + column_load * height),
    ]
    inverse = _invert(rows)
    tb, tc, psi = (sum(c * r for c, r in zip(row, rhs, strict=True)) for row in inverse)
    m_ba = near * tb + sway_near * psi + fem_ba
    m_ab = far * tb + sway_far * psi + fem_ab
    m_cd = near * tc + sway_near * psi
    m_dc = far * tc + sway_far * psi
    m_bc = kb * (4.0 * tb + 2.0 * tc) + fem_bc
    m_cb = kb * (4.0 * tc + 2.0 * tb) + fem_cb
    h_a = (m_ab + m_ba) / height - column_load * height / 2.0
    h_d = (m_cd + m_dc) / height
    v_d = (beam_load * span**2 / 2.0 + eaves_load * height + column_load * height**2 / 2.0 + m_ab + m_dc) / span
    v_a = beam_load * span - v_d
    hog_b, hog_c = -m_bc, m_cb
    shear_b = beam_load * span / 2.0 + (hog_b - hog_c) / span
    if beam_load > 0.0 and 0.0 < shear_b < beam_load * span:
        sagging = -hog_b + shear_b**2 / (2.0 * beam_load)
    else:
        sagging = max(-hog_b, -hog_c)
    return {
        "m_ab": m_ab,
        "m_ba": m_ba,
        "m_bc": m_bc,
        "m_cb": m_cb,
        "m_cd": m_cd,
        "m_dc": m_dc,
        "h_a": h_a,
        "h_d": h_d,
        "v_a": v_a,
        "v_d": v_d,
        "hog_b": hog_b,
        "hog_c": hog_c,
        "sagging": sagging,
        "sway": psi * height,
    }


def _formula(v, ctx):
    w, p, q = v["beam_load"], v["eaves_load"], v["column_load"]
    if w == 0.0 and p == 0.0 and q == 0.0:
        raise CalcError(
            "invalid_value",
            "No load is given.",
            hint="Give beam_load, eaves_load or column_load.",
        )
    span, height = v["span"] * 1e3, v["height"] * 1e3
    ei_c = v["elastic_modulus"] * v["column_inertia"]
    ei_b = v["elastic_modulus"] * v["beam_inertia"]
    # N and mm: line loads kN/m = N/mm, point load kN → N
    r = analyse(span, height, ei_c, ei_b, v["base"] == "fixed", w, p * 1e3, q)
    k = (v["beam_inertia"] / span) / (v["column_inertia"] / height)
    knm = 1e-6
    sway = r["sway"]
    if abs(sway) > height / 150.0:
        ctx.warn(
            "large_sway",
            f"The first-order sway is {abs(sway):.0f} mm, more than height/150. Second-order effects and "
            "serviceability need attention; see G-4302 and G-4306.",
        )
    return {
        "eaves_moment_left": r["hog_b"] * knm,
        "eaves_moment_right": r["hog_c"] * knm,
        "max_eaves_moment": max(abs(r["hog_b"]), abs(r["hog_c"])) * knm,
        "beam_sagging_moment": r["sagging"] * knm,
        "base_moment_left": r["m_ab"] * knm,
        "base_moment_right": r["m_dc"] * knm,
        "horizontal_reaction_left": r["h_a"] * 1e-3,
        "horizontal_reaction_right": r["h_d"] * 1e-3,
        "vertical_reaction_left": r["v_a"] * 1e-3,
        "vertical_reaction_right": r["v_d"] * 1e-3,
        "sway": sway,
        "stiffness_ratio": k,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rectangular portal frame moments and reactions",
        version="1.0.0",
        summary=(
            "Bending moments, reactions and sway of a single-bay rectangular portal frame with pinned or "
            "fixed bases, under a uniform load on the beam, a horizontal load at eaves level and a uniform "
            "horizontal load on the left column, alone or together. Solved by slope-deflection, so the "
            "results match the classical rigid frame formulas. Returns the eaves moments, the largest "
            "sagging moment in the beam, the base moments, the horizontal thrust and the vertical reactions."
        ),
        keywords=(
            "portal frame moments",
            "rigid frame formulas",
            "two-hinged frame thrust",
            "fixed base portal frame",
            "Kleinlogel",
            "eaves moment",
            "门式刚架内力",
            "刚架公式",
            "两铰刚架",
            "无铰刚架",
            "柱脚推力",
        ),
        inputs=(
            Param(
                "span", "Span between column centre lines.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "height",
                "Height from base to beam centre line.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "column_inertia",
                "Second moment of area of each column about the axis of frame bending.",
                unit="mm**4",
                symbol="I_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_inertia",
                "Second moment of area of the beam.",
                unit="mm**4",
                symbol="I_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. It affects only the sway. No default, because the value differs "
                "between standards.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("base", "Column base condition, the same at both bases.", kind="choice", choices=("pinned", "fixed")),
            Param(
                "beam_load",
                "Uniform vertical load on the beam, downward positive.",
                unit="kN/m",
                symbol="w",
                hard_min=0.0,
                default=0.0,
                default_reason="No vertical load on the beam unless one is given.",
            ),
            Param(
                "eaves_load",
                "Horizontal point load at the left eaves, positive to the right.",
                unit="kN",
                symbol="P",
                default=0.0,
                default_reason="No horizontal point load unless one is given.",
            ),
            Param(
                "column_load",
                "Uniform horizontal load on the left column, positive to the right (wind).",
                unit="kN/m",
                symbol="q",
                default=0.0,
                default_reason="No horizontal distributed load unless one is given.",
            ),
        ),
        outputs=(
            Output("max_eaves_moment", "Larger of the two eaves moments, as a magnitude.", "kN*m", "M_e"),
            Output(
                "eaves_moment_left",
                "Moment at the left eaves; positive puts tension on the outside of the frame (hogging in the beam).",
                "kN*m",
                "M_B",
            ),
            Output(
                "eaves_moment_right",
                "Moment at the right eaves; positive puts tension on the outside of the frame.",
                "kN*m",
                "M_C",
            ),
            Output("beam_sagging_moment", "Largest sagging moment in the beam.", "kN*m", "M_s"),
            Output(
                "base_moment_left",
                "Moment at the left base, clockwise on the column positive (0 if pinned).",
                "kN*m",
                "M_A",
            ),
            Output(
                "base_moment_right",
                "Moment at the right base, clockwise on the column positive (0 if pinned).",
                "kN*m",
                "M_D",
            ),
            Output(
                "horizontal_reaction_left", "Horizontal reaction at the left base, positive to the right.", "kN", "H_A"
            ),
            Output(
                "horizontal_reaction_right",
                "Horizontal reaction at the right base, positive to the right.",
                "kN",
                "H_D",
            ),
            Output("vertical_reaction_left", "Vertical reaction at the left base, upward positive.", "kN", "V_A"),
            Output("vertical_reaction_right", "Vertical reaction at the right base, upward positive.", "kN", "V_D"),
            Output("sway", "First-order horizontal displacement of the beam, positive to the right.", "mm", "Δ"),
            Output("stiffness_ratio", "Beam to column stiffness ratio (I_b/L)/(I_c/h).", "1", "k", intermediate=True),
        ),
        formulas=(
            "k = (I_b/L)/(I_c/h)",
            "H = w·L²/(4·h·(2·k + 3))",
            "H = w·L²/(4·h·(k + 2))",
            "M_A = P·h·(3·k + 1)/(2·(6·k + 1))",
            "M_s = w·L²/8 − (M_B + M_C)/2",
        ),
        assumptions=(
            "Both columns are alike and prismatic, the beam is horizontal and prismatic, and the joints at "
            "the eaves are rigid.",
            "First-order elastic analysis with bending deformation only.",
            "The closed-form lines are the familiar special cases: the thrust of a two-hinged frame and of a "
            "fixed-base frame under a uniform beam load, and the base moment of a fixed-base frame under an "
            "eaves load. The calculation solves the general case directly.",
            "The last formula gives the sagging moment at midspan; with sway the largest value is found where "
            "the beam shear is zero.",
        ),
        limitations=(
            "Pitched rafters, haunches, tapered members, crane loads and multi-bay frames are not covered.",
            "Second-order effects are not included.",
        ),
        sources=(SLOPE_DEFLECTION,),
        related=("mechanical/G-4502", "mechanical/G-4302", "mechanical/G-4306", "mechanical/G-9104"),
        formula=_formula,
    )
)
