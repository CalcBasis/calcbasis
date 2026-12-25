"""mechanical/G-7505 — shear strength of a steel headed stud anchor in a composite beam, AISC 360 section I8.2a."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g7602_aisc_encased_composite_column import check_materials, concrete_modulus

CALC_ID = "mechanical/G-7505"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_I8 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter I, sections I1.3, I3.2c, "
    "I8.1, I8.2 and I8.2a",
    publisher="AISC",
    license_status="method_cited",
    section="I8.2a, equation I8-1 and the definitions of R_g and R_p; I8.1; I8.2; I3.2c.1; I1.3",
    note="Q_n = 0.5·A_sa·√(f'c·E_c) ≤ R_g·R_p·A_sa·F_u, E_c = 0.043·w_c^1.5·√f'c (MPa). R_g = 1.0 for one "
    "stud per rib with the deck perpendicular, any number in a row welded directly to the steel shape, "
    "or any number in a row through deck parallel to the beam with w_r/h_r ≥ 1.5; 0.85 for two studs "
    "per rib with the deck perpendicular, or one stud through parallel deck with w_r/h_r < 1.5; 0.7 for "
    "three or more per rib with the deck perpendicular. R_p = 0.75 for studs welded directly to the "
    "steel shape, through deck parallel to the beam, or with the deck perpendicular and e_mid-ht ≥ 50 "
    "mm; 0.6 with the deck perpendicular and e_mid-ht < 50 mm. I8.1: d_sa ≤ 19 mm, except 22 and 25 mm "
    "for shear transfer in solid slabs; d_sa ≤ 2.5·t of the base metal unless welded over the web. "
    "I8.2: installed length ≥ 4·d_sa. I3.2c.1: rib height ≤ 75 mm, w_r ≥ 50 mm, studs at least 38 mm "
    "above the deck. Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 "
    "(August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def reduction_factors(v) -> tuple[float, float]:
    """(R_g, R_p) for the deck arrangement in v."""
    deck = v["deck"]
    if deck == "none":
        return 1.0, 0.75
    if deck == "parallel":
        if v["rib_width"] is None or v["rib_height"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: deck parallel to the beam needs rib_width (w_r) and rib_height (h_r). No result is "
                "returned.",
                hint="Give the average rib or haunch width and the nominal rib height.",
            )
        if v["rib_width"] / v["rib_height"] >= 1.5:
            return 1.0, 0.75
        if v["studs_per_rib"] > 1:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: with the deck parallel to the beam and w_r/h_r < 1.5, I8.2a gives R_g only for a "
                "single stud. No result is returned.",
                hint="Use one stud per row, or widen the haunch so that w_r/h_r ≥ 1.5.",
            )
        return 0.85, 0.75
    n = v["studs_per_rib"]
    rg = 1.0 if n == 1 else 0.85 if n == 2 else 0.7
    if v["edge_distance"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: deck perpendicular to the beam needs edge_distance (e_mid-ht) to choose R_p. No result is "
            "returned.",
            hint="Give the distance from the stud shank to the deck web at mid-height of the rib, in the "
            "load-bearing direction; if unknown, give a value below 50 mm to take R_p = 0.6.",
        )
    return rg, (0.75 if v["edge_distance"] >= 50.0 else 0.6)


def _formula(v, ctx):
    check_materials(CALC_ID, v)
    d, deck = v["stud_diameter"], v["deck"]
    limit = 25.0 if deck == "none" else 19.0
    if d > limit + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: d_sa = {d:g} mm is above {limit:g} mm, the I8.1 limit "
            + ("for solid slabs." if deck == "none" else "where formed steel deck is used.")
            + " No result is returned.",
            hint="Use a smaller stud.",
        )
    rg, rp = reduction_factors(v)
    a_sa = math.pi * d**2 / 4.0
    fc = v["concrete_strength"]
    ec = concrete_modulus(v["concrete_density"], fc)
    concrete = 0.5 * a_sa * math.sqrt(fc * ec) / 1000.0
    steel = rg * rp * a_sa * v["tensile_strength"] / 1000.0
    out = {
        "stud_area": a_sa,
        "concrete_modulus": ec,
        "group_factor": rg,
        "position_factor": rp,
        "concrete_limit": concrete,
        "steel_limit": steel,
        "stud_strength": min(concrete, steel),
        "governing": 1.0 if concrete <= steel else 2.0,
    }
    if v["base_thickness"] is not None and v["over_web"] == "no" and d > 2.5 * v["base_thickness"] + 1e-9:
        ctx.warn(
            "base_metal_thin",
            f"d_sa = {d:g} mm is more than 2.5 times the base metal thickness {v['base_thickness']:g} mm; I8.1 "
            "allows this only for studs welded to a flange directly over a web.",
        )
    if v["stud_length"] is not None:
        if v["stud_length"] < 4.0 * d - 1e-9:
            ctx.warn(
                "stud_short", f"Installed length {v['stud_length']:g} mm is less than 4·d_sa = {4 * d:g} mm (I8.2)."
            )
        if deck != "none" and v["rib_height"] is not None and v["stud_length"] < v["rib_height"] + 38.0 - 1e-9:
            ctx.warn(
                "stud_below_deck_limit",
                f"The stud should extend at least 38 mm above the deck: length ≥ h_r + 38 = "
                f"{v['rib_height'] + 38:g} mm (I3.2c.1(b)).",
            )
    if deck != "none" and v["rib_height"] is not None and v["rib_height"] > 75.0 + 1e-9:
        ctx.warn("rib_too_deep", f"h_r = {v['rib_height']:g} mm is above 75 mm, the I3.2c.1(a) limit.")
    if deck != "none" and v["rib_width"] is not None and v["rib_width"] < 50.0 - 1e-9:
        ctx.warn("rib_too_narrow", f"w_r = {v['rib_width']:g} mm is below 50 mm, the I3.2c.1(a) minimum.")
    return out


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **_POS, **k)


register(
    Calculation(
        id=CALC_ID,
        name="Headed stud anchor shear strength in a composite beam (AISC 360 I8.2a)",
        version="1.1.0",
        summary=(
            "Nominal shear strength Q_n of one steel headed stud anchor in a solid slab or a slab on formed steel "
            "deck, by AISC 360 section I8.2a: the concrete limit 0.5·A_sa·√(f'c·E_c) and the stud limit "
            "R_g·R_p·A_sa·F_u, with R_g and R_p chosen from the deck orientation, studs per rib and stud position. "
            "Also checks the I8.1 diameter limits, the 4·d_sa length and the I3.2c.1 deck limits."
        ),
        keywords=(
            "AISC 360",
            "I8.2a",
            "headed stud anchor",
            "shear stud strength",
            "Qn",
            "Rg Rp",
            "formed steel deck",
            "composite beam",
            "美标",
            "栓钉抗剪承载力",
            "压型钢板 栓钉折减",
            "组合梁 抗剪连接件",
        ),
        inputs=(
            _p(
                "stud_diameter",
                "Shank diameter of the stud. I8.1: at most 19 mm, or 22 and 25 mm in solid slabs.",
                "mm",
                "d_sa",
            ),
            _p("tensile_strength", "Specified minimum tensile strength of the stud. No default.", "MPa", "F_u"),
            Param(
                "concrete_strength",
                "Specified compressive strength of the concrete. I1.3(a): 21 to 69 MPa (normal weight), 21 to 41 "
                "MPa (lightweight).",
                unit="MPa",
                symbol="f'_c",
                hard_min=21.0,
                hard_max=69.0,
            ),
            Param(
                "concrete_type",
                "normal: normal weight concrete. lightweight: lightweight concrete (f'c ≤ 41 MPa).",
                kind="choice",
                choices=("normal", "lightweight"),
                default="normal",
                default_reason="normal weight concrete is the usual case; choose lightweight when it applies",
            ),
            Param(
                "concrete_density",
                "Unit weight of the concrete, used for E_c. The Specification limits it to 1500 to 2500 kg/m³.",
                unit="kg/m**3",
                symbol="w_c",
                hard_min=1500.0,
                hard_max=2500.0,
                default=2320.0,
                default_reason="about 145 lb/ft³, a common normal weight concrete; give the actual value if known",
            ),
            Param(
                "deck",
                "none: solid slab, studs welded directly to the steel shape. parallel: formed steel deck with ribs "
                "parallel to the beam. perpendicular: ribs perpendicular to the beam.",
                kind="choice",
                choices=("none", "parallel", "perpendicular"),
            ),
            Param(
                "studs_per_rib",
                "Studs in one deck rib (perpendicular deck) or across one row (parallel deck). 3 means three or more.",
                unit="1",
                symbol="n_r",
                hard_min=1.0,
                default=1.0,
                default_reason="one stud per rib is the most common layout",
                whole=True,
            ),
            _p(
                "edge_distance",
                "e_mid-ht: distance from the stud shank to the deck web at mid-height of the rib, "
                "in the load-bearing direction (perpendicular deck).",
                "mm",
                "e_mid-ht",
                required=False,
            ),
            _p(
                "rib_width",
                "Average width of the concrete rib or haunch w_r (needed for parallel deck).",
                "mm",
                "w_r",
                required=False,
            ),
            _p("rib_height", "Nominal rib height h_r (needed for parallel deck).", "mm", "h_r", required=False),
            _p(
                "stud_length",
                "Installed length of the stud, base to top of head. Optional.",
                "mm",
                "h_s",
                required=False,
            ),
            _p(
                "base_thickness",
                "Thickness of the flange the stud is welded to. Optional.",
                "mm",
                "t_f",
                required=False,
            ),
            Param(
                "over_web",
                "yes: the stud is welded to the flange directly over the web, so the 2.5·t limit does not apply.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="studs are often staggered off the web line; choose yes when they are over the web",
            ),
        ),
        outputs=(
            Output("stud_strength", "Nominal shear strength of one stud.", "kN", "Q_n"),
            Output("governing", "1: concrete limit governs. 2: stud tensile limit governs.", "1"),
            Output("concrete_limit", "0.5·A_sa·√(f'c·E_c).", "kN", "Q_n,c", intermediate=True),
            Output("steel_limit", "R_g·R_p·A_sa·F_u.", "kN", "Q_n,s", intermediate=True),
            Output("group_factor", "R_g.", "1", "R_g", intermediate=True),
            Output("position_factor", "R_p.", "1", "R_p", intermediate=True),
            Output("stud_area", "A_sa = π·d_sa²/4.", "mm**2", "A_sa", intermediate=True),
            Output("concrete_modulus", "E_c = 0.043·w_c^1.5·√f'c.", "MPa", "E_c", intermediate=True),
        ),
        formulas=(
            "A_sa = π·d_sa²/4, E_c = 0.043·w_c^1.5·√f'_c (MPa)",
            "Q_n = 0.5·A_sa·√(f'_c·E_c) ≤ R_g·R_p·A_sa·F_u",
            "no deck: R_g = 1.0, R_p = 0.75",
            "parallel deck, w_r/h_r ≥ 1.5: R_g = 1.0, R_p = 0.75",
            "parallel deck, w_r/h_r < 1.5, one stud: R_g = 0.85, R_p = 0.75",
            "perpendicular deck: R_g = 1.0, 0.85, 0.7 (1, 2, ≥ 3 studs per rib)",
            "perpendicular deck: R_p = 0.75 if e_mid-ht ≥ 50 mm, else 0.6",
            "d_sa ≤ 19 mm (22 or 25 mm in solid slabs)",
            "d_sa ≤ 2.5·t_f unless over the web",
            "h_s ≥ 4·d_sa; with deck: h_r ≤ 75 mm, w_r ≥ 50 mm, h_s ≥ h_r + 38 mm",
        ),
        assumptions=(
            "Q_n is a nominal strength: AISC uses it inside the composite beam flexural strength, with no separate "
            "resistance factor.",
            "The stud is in a composite beam (I8.2); anchors in other composite components (I8.3) are not covered.",
        ),
        limitations=(
            "Channel anchors (I8.2b) are not covered.",
            "Spacing, edge distance and cover (I8.2d) are checked in G-7506, not here.",
            "With parallel deck and w_r/h_r < 1.5, I8.2a gives R_g only for one stud; more studs are refused.",
            "The performance-based alternative of I8.4 for other anchors and configurations is not covered.",
        ),
        sources=(AISC_I8,),
        related=("mechanical/G-7506", "mechanical/G-7507"),
        formula=_formula,
    )
)
