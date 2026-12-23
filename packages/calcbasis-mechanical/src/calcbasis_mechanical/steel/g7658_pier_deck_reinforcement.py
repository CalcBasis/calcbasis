"""mechanical/G-7658 — deck reinforcement over the piers of a composite girder bridge, AASHTO LRFD 6.10.1.7 in the FHWA superstructure manual."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7658"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KSI = 6.894757293168361  # MPa


def _formula(v, ctx):
    width, thickness = v["deck_width"] * 1000.0, v["deck_thickness"]
    concrete = width * thickness + v["extra_area"] * 100.0
    least = 0.01 * concrete
    per_width = least / width
    out = {
        "deck_area": concrete / 100.0,
        "least_area": least / 100.0,
        "least_area_per_metre": per_width * 1000.0,
        "top_layer_per_metre": per_width * 2000.0 / 3.0,
        "girder_area": per_width * v["effective_width"] / 100.0,
    }
    bar = v["bar_diameter"]
    one = 0.25 * pi * bar**2
    out["top_spacing"] = min(1.5 * one / per_width, 12.0 * 25.4)
    out["bottom_spacing"] = min(3.0 * one / per_width, 12.0 * 25.4)
    if bar > 19.1:
        ctx.warn("large_bars", "Bars above 19 mm (No. 6) give wider cracks. Use smaller bars at a closer spacing.")
    if v["bar_yield"] < 60.0 * _KSI * 0.999:
        ctx.warn("low_bar_yield", "The reinforcement needs a yield strength of at least 414 MPa (60 ksi).")
    given = v["area_per_metre"]
    share = 0.01
    if given is not None:
        share = given * width / 1000.0 / concrete
        out["reinforcement_share"] = share
        out["reinforcement_ratio"] = 0.01 / share
        if share < 0.01 * (1.0 - 1e-9):
            ctx.warn("too_little_reinforcement", "The reinforcement is below 1 % of the deck area.")
    if v["concrete_strength"] is not None:
        rupture = 0.24 * sqrt(v["concrete_strength"] / _KSI) * _KSI
        out["cracking_limit"] = 0.9 * rupture
        out["bar_stress_at_cracking"] = rupture / share
        if rupture / share > v["bar_yield"]:
            ctx.warn(
                "bars_yield_at_cracking", "The bars yield when the deck cracks, so the cracks are not held closed."
            )
        section = (v["moment"], v["deck_distance"], v["inertia"], v["modular_ratio"])
        if any(x is not None for x in section):
            if any(x is None for x in section):
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the deck stress needs four values. No result is returned.",
                    hint="Enter moment, deck_distance, inertia and modular_ratio together.",
                )
            moment, distance, inertia, ratio = section
            out["deck_stress"] = moment * 1e6 * distance / (inertia * 1e4) / ratio
            out["cracking_ratio"] = out["deck_stress"] / out["cracking_limit"]
            if out["cracking_ratio"] > 1.0:
                ctx.warn(
                    "reinforcement_needed_here",
                    "The deck may crack at this section, so the 1 % reinforcement must run past it.",
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deck reinforcement over the piers of a composite girder bridge (1 % rule)",
        version="1.0.0",
        summary="Least longitudinal reinforcement of the concrete deck in the negative moment region, bar spacing in both layers and the check that shows where the reinforcement may stop.",
        keywords=(
            "longitudinal deck reinforcement negative moment 1 percent",
            "composite bridge deck cracking over pier",
            "modulus of rupture deck tensile stress Service II",
            "where to stop deck reinforcement continuous girder",
            "桥面板 纵向钢筋 负弯矩区 1%",
            "连续组合梁 支点 桥面板 配筋",
            "桥面板 开裂 截断位置",
        ),
        inputs=(
            Param("deck_width", "Full width of the deck.", unit="m", symbol="W", **_POS),
            Param("deck_thickness", "Structural thickness of the deck.", unit="mm", symbol="t_s", **_POS),
            Param(
                "extra_area",
                "Concrete area beyond width times thickness, such as thicker overhangs.",
                unit="cm^2",
                symbol="A_x",
                default=0.0,
                default_reason="Deck of constant thickness.",
                hard_min=0.0,
            ),
            Param("effective_width", "Effective deck width of the girder.", unit="mm", symbol="b_e", **_POS),
            Param(
                "bar_diameter",
                "Diameter of the bars.",
                unit="mm",
                symbol="d_b",
                default=15.9,
                default_reason="No. 5 bar.",
                **_POS,
            ),
            Param(
                "bar_yield",
                "Yield strength of the bars.",
                unit="MPa",
                symbol="f_y",
                default=413.7,
                default_reason="Grade 60, the least grade allowed.",
                **_POS,
            ),
            Param(
                "area_per_metre",
                "Longitudinal reinforcement provided in both layers, per metre of deck width.",
                unit="mm^2/m",
                symbol="a_s",
                required=False,
                **_POS,
            ),
            Param(
                "concrete_strength",
                "Compressive strength of the deck concrete, for the cracking check.",
                unit="MPa",
                symbol="f_c",
                required=False,
                **_POS,
            ),
            Param(
                "moment",
                "Negative moment on the composite section, factored for Service II or for the construction stage.",
                unit="kN*m",
                symbol="M",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "deck_distance",
                "Distance from the neutral axis of the short-term composite section to the top of the deck.",
                unit="mm",
                symbol="y_t",
                required=False,
                **_POS,
            ),
            Param(
                "inertia",
                "Moment of inertia of the short-term composite section.",
                unit="cm^4",
                symbol="I",
                required=False,
                **_POS,
            ),
            Param("modular_ratio", "Short-term modular ratio.", unit="1", symbol="n", required=False, **_POS),
        ),
        outputs=(
            Output("least_area", "Least reinforcement in the full deck.", "cm^2", "A_s"),
            Output("least_area_per_metre", "Least reinforcement per metre of deck width.", "mm^2/m", "a_s,min"),
            Output("top_layer_per_metre", "Part of it in the top layer: two thirds.", "mm^2/m", "a_top"),
            Output("girder_area", "Least reinforcement in the effective width of the girder.", "cm^2", "A_rs"),
            Output("top_spacing", "Bar spacing in the top layer, at most 305 mm.", "mm", "s_t"),
            Output("bottom_spacing", "Bar spacing in the bottom layer, at most 305 mm.", "mm", "s_b"),
            Output("reinforcement_ratio", "Least over provided reinforcement.", "1", "η_s"),
            Output("cracking_ratio", "Deck stress over the cracking limit.", "1", "η_c"),
            Output("deck_area", "Area of the deck.", "cm^2", "A_d", intermediate=True),
            Output("reinforcement_share", "Provided reinforcement over the deck area.", "1", "ρ", intermediate=True),
            Output("deck_stress", "Tensile stress at the top of the deck.", "MPa", "f_deck", intermediate=True),
            Output("cracking_limit", "Factored modulus of rupture.", "MPa", "f_r,d", intermediate=True),
            Output(
                "bar_stress_at_cracking", "Stress in the bars when the deck cracks.", "MPa", "f_s", intermediate=True
            ),
        ),
        formulas=(
            "A_d = W·t_s + A_x; A_s = 0.01·A_d; a_s,min = A_s/W",
            "a_top = (2/3)·a_s,min; A_rs = a_s,min·b_e",
            "s_t = (π·d_b²/4)/a_top ≤ 305 mm; s_b = 2·s_t ≤ 305 mm",
            "f_deck = M·y_t/(n·I) ≤ 0.9·f_r",
            "f_r = 0.24·√f_c, in ksi",
            "f_s = f_r/ρ",
        ),
        assumptions=(
            "Two layers over the full deck width, two thirds in the top layer.",
            "Normal weight concrete.",
            "When the deck cracks, the bars take the force of the full deck area.",
        ),
        limitations=(
            "Anchorage of the bars beyond the last section is not included.",
            "Reinforcement for the strength of the section and for transverse bending is not included.",
            "The deck stress needs the moments of dead load after hardening and live load only.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "6.4.2.3.3.2, 6.5.3.3.4 and 6.5.4.4",
                "The 1 % rule, the cracking limit and the two examples.",
            ),
        ),
        related=(
            "mechanical/G-7641",
            "mechanical/G-7644",
            "mechanical/G-7189",
        ),
        formula=_formula,
    )
)
