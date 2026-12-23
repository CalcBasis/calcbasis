"""mechanical/G-7713 — elevator guide rail and bracket under an earthquake force, after UFC 3-310-04."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7713"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

RAIL_LIMIT = 12.7  # mm, 1/2 in
BRACKET_LIMIT = 6.4  # mm, 1/4 in


def _formula(v, ctx):
    span, modulus = v["bracket_spacing"], v["elastic_modulus"]
    roller = 2.0 / 3.0 * v["lateral_force"] * v["rail_share"]
    moment = roller * span / 4.0
    stress = moment * 1e6 / v["rail_modulus"]
    sway = roller * 1e3 * (span * 1e3) ** 3 / (48.0 * modulus * v["rail_inertia"])
    out = {
        "stress_use": stress / v["allowable_stress"],
        "rail_use": sway / RAIL_LIMIT,
        "roller_force": roller,
        "rail_moment": moment,
        "rail_stress": stress,
        "rail_deflection": sway,
    }
    if v["bracket_inertia"] is not None or v["bracket_length"] is not None:
        if v["bracket_inertia"] is None or v["bracket_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the bracket needs its length and its second moment of area. No result is returned.",
                hint="Enter bracket_length and bracket_inertia, or leave both out.",
            )
        out["bracket_deflection"] = roller * 1e3 * v["bracket_length"] ** 3 / (3.0 * modulus * v["bracket_inertia"])
        out["bracket_use"] = out["bracket_deflection"] / BRACKET_LIMIT
    if v["moving_part"] == "counterweight":
        out["spreaders"] = 2.0 if span > 4.3 else 1.0 if span > 3.0 else 0.0
        if span > 4.9:
            ctx.warn(
                "brackets_too_far",
                "Tie brackets of a counterweight should not be more than 4.9 m apart in regions of strong earthquakes.",
            )
    if v["guide_distance"] is not None and v["guide_distance"] < span:
        ctx.warn(
            "two_rollers_in_one_span",
            "Both guides can stand in the same span between two brackets. The rail then bends more than shown here, so use a smaller bracket spacing or a full analysis.",
        )
    if max(out["stress_use"], out["rail_use"], out.get("bracket_use", 0.0)) > 1.0:
        ctx.warn(
            "rail_too_weak",
            "Rail or bracket is too weak or too flexible. Use a heavier rail, a stiffer bracket or a smaller bracket spacing.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elevator guide rail under an earthquake: bending, deflection and bracket, UFC 3-310-04",
        version="1.0.0",
        summary="Check of the steel guide rail of an elevator car or counterweight between its brackets for the sideways earthquake force, with the deflection limits of the rail and of the bracket and the spreader brackets of the counterweight.",
        keywords=(
            "elevator guide rail seismic",
            "counterweight rail tie bracket spacing",
            "guide rail deflection limit bracket",
            "lift guide rail bending earthquake",
            "电梯导轨 地震 弯曲",
            "电梯对重 导轨支架 间距",
            "导轨 侧移 支架 变形",
        ),
        inputs=(
            Param("moving_part", "Part that pushes on the rail.", kind="choice", choices=("car", "counterweight")),
            Param(
                "lateral_force",
                "Sideways earthquake force on the car with its load, or on the counterweight.",
                unit="kN",
                symbol="F_p",
                **_POS,
            ),
            Param(
                "rail_share",
                "Share of this force on one rail. 1 where the push goes toward one rail, 0.5 where both rails resist.",
                unit="1",
                symbol="c",
                default=1.0,
                default_reason="Push toward one rail.",
                hard_max=1.0,
                **_POS,
            ),
            Param("bracket_spacing", "Distance between the rail brackets.", unit="m", symbol="s", **_POS),
            Param(
                "rail_inertia",
                "Second moment of area of the rail for the direction of the force.",
                unit="mm^4",
                symbol="I_r",
                **_POS,
            ),
            Param(
                "rail_modulus", "Section modulus of the rail for the same direction.", unit="mm^3", symbol="S_r", **_POS
            ),
            Param(
                "allowable_stress",
                "Bending stress that the rail may carry, on the same design basis as the force.",
                unit="MPa",
                symbol="f_b",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
            Param(
                "bracket_length",
                "Free length of the bracket from the wall to the rail.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "bracket_inertia",
                "Second moment of area of the bracket for the direction of the force.",
                unit="mm^4",
                symbol="I_b",
                required=False,
                **_POS,
            ),
            Param(
                "guide_distance",
                "Vertical distance between the top and the bottom guides. Entered: the page warns if both fit into one span.",
                unit="m",
                symbol="h_g",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("stress_use", "Bending stress over the allowed one. At most 1.", "1", "η_f"),
            Output("rail_use", "Deflection of the rail over 12.7 mm. At most 1.", "1", "η_r"),
            Output("bracket_use", "Deflection of the bracket over 6.4 mm. At most 1.", "1", "η_b"),
            Output("roller_force", "Force of the bottom guides on one rail.", "kN", "P"),
            Output("rail_moment", "Bending moment of the rail.", "kN*m", "M", intermediate=True),
            Output("rail_stress", "Bending stress of the rail.", "MPa", "σ"),
            Output("rail_deflection", "Deflection of the rail between the brackets.", "mm", "δ_r"),
            Output("bracket_deflection", "Deflection of the bracket.", "mm", "δ_b"),
            Output("spreaders", "Spreader brackets needed between two tie brackets of a counterweight.", "1", "n_s"),
        ),
        formulas=(
            "P = 2/3·c·F_p",
            "M = P·s/4; σ = M/S_r",
            "δ_r = P·s³/(48·E·I_r) ≤ 12.7 mm",
            "δ_b = P·a³/(3·E·I_b) ≤ 6.4 mm",
            "η_f = σ/f_b; η_r = δ_r/12.7 mm; η_b = δ_b/6.4 mm",
            "counterweight: n_s = 0, 1, 2 for s ≤ 3.0 m, ≤ 4.3 m, > 4.3 m",
        ),
        assumptions=(
            "The car stands where its bottom guides push in the middle between two brackets.",
            "The rail counts as a beam on two supports. A rail that runs through is stiffer.",
            "The bracket is a cantilever from the wall.",
        ),
        limitations=(
            "The spacing rules for counterweights are meant for the higher seismic design categories, D to F.",
            "A slender rail can also twist or buckle sideways. This is not part of the check.",
            "The bolts of the brackets and the rail joints need their own check.",
            "The manual gives the shares of the force and the limits. The beam formulas are plain statics.",
            "The document is marked as cancelled, because a later edition replaced it. Compare the result with the elevator code of your project.",
        ),
        sources=(
            Source(
                title="UFC 3-310-04, Seismic Design for Buildings (22 June 2007)",
                publisher="US Department of Defense",
                url="https://www.wbdg.org/FFC/DOD/UFC/ARCHIVES/ufc_3_310_04_2007.pdf",
                license_status="public_domain",
                section="Appendix F, Sections F-3.3.2 to F-3.3.5, pages F-23 and F-24; Figure F-13, page F-25",
                note="Approved for public release; distribution unlimited. The document is marked as cancelled. Read on 2026-12-23.",
            ),
        ),
        related=("mechanical/G-8203",),
        formula=_formula,
    )
)
