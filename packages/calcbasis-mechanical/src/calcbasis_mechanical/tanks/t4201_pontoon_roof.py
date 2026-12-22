"""mechanical/T-4201 — buoyancy of a single-deck pontoon floating roof (API 650, C.3.4)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import OTHER_EDITIONS, WATER, api650, optional_zero, positive
from ._floating import (
    COMPARTMENTS,
    FLOODED,
    GRAVITY_INPUT,
    OWN_STATICS,
    RAIN,
    RIM,
    ROOF_DIAMETER,
    STEEL,
    TANK_DIAMETER,
    check_plan,
    fail,
    flooded_float,
    product_density,
)

CALC_ID = "mechanical/T-4201"


def _formula(v, ctx):
    ring = v["pontoon_width"]
    check_plan(CALC_ID, v, ring)
    if v["deck_mass"] >= v["roof_mass"]:
        fail(CALC_ID, "the deck is not lighter than the whole roof.", "roof_mass includes deck_mass.")
    density = product_density(v["specific_gravity"])
    outer = v["roof_diameter"] / 2.0
    inner = outer - ring
    pontoon, deck = math.pi * (outer**2 - inner**2), math.pi * inner**2
    level = v["deck_level"] / 1000.0

    def draft(load):
        only_pontoon = load / (density * pontoon)
        return only_pontoon if only_pontoon <= level else (load / density + deck * level) / (pontoon + deck)

    rain = WATER * math.pi / 4.0 * v["tank_diameter"] ** 2 * RAIN / 1000.0
    angle = 2.0 * math.pi / v["compartments"] * (2.0 if v["flooded_compartments"] == "two" else 1.0)
    load = v["roof_mass"] - v["deck_mass"] * density / STEEL
    hurt = flooded_float(load, density, outer, inner, False, angle)
    drafts = (draft(v["roof_mass"]), draft(v["roof_mass"] + rain), hurt["deepest"])
    if hurt["shallowest"] < 0.0:
        ctx.warn(
            "rim_out_of_liquid", "The far side would rise out of the liquid. The small-angle result is only a guide."
        )
    deepest = max(drafts)
    use = 100.0 * deepest * 1000.0 / v["rim_height"]
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("roof_sinks", "The liquid runs over the outer rim in at least one load case.")
    return {
        "normal_draft": drafts[0] * 1000.0,
        "rain_draft": drafts[1] * 1000.0,
        "flooded_draft": drafts[2] * 1000.0,
        "freeboard": v["rim_height"] - deepest * 1000.0,
        "utilization": use,
        "governing": float(drafts.index(deepest) + 1),
        "flooded_mean_draft": hurt["mean"] * 1000.0,
        "tilt": math.degrees(math.atan(hurt["slope"])),
        "rain_mass": rain,
        "liquid_density": density,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix C pontoon roof buoyancy",
        version="1.0.0",
        summary="How deep a single-deck pontoon floating roof sinks: in normal service, with 250 mm of rain on it, and with the deck and two neighbouring compartments flooded, by the load cases of API 650, C.3.4.1.",
        keywords=(
            "pontoon floating roof buoyancy",
            "API 650 C.3.4",
            "single-deck floating roof punctured compartments",
            "floating roof 250 mm rainfall",
            "单盘浮顶浮力",
            "浮顶吃水深度",
            "浮舱破损",
        ),
        inputs=(
            ROOF_DIAMETER,
            TANK_DIAMETER,
            positive("pontoon_width", "Width of the ring of pontoons, along the radius.", "m", "w"),
            COMPARTMENTS,
            RIM,
            optional_zero(
                "deck_level",
                "Height of the deck above the underside of the pontoons.",
                "mm",
                "h_d",
                "deck level with the underside of the pontoons",
            ),
            positive("roof_mass", "Mass of the whole roof with deck, seal, legs and ladder load.", "kg", "m_r"),
            positive("deck_mass", "Mass of the single deck in the middle.", "kg", "m_d"),
            GRAVITY_INPUT,
            FLOODED,
        ),
        outputs=(
            Output("utilization", "Deepest draft over height of the outer rim.", "percent", "η"),
            Output("governing", "1 = normal service, 2 = rain, 3 = flooded compartments.", "1", "i"),
            Output("freeboard", "Rim above the liquid in the worst case.", "mm", "f"),
            Output("normal_draft", "Draft in normal service.", "mm", "d_n"),
            Output("rain_draft", "Draft with the rainwater.", "mm", "d_w"),
            Output("flooded_draft", "Draft at the flooded side.", "mm", "d_f"),
            Output("flooded_mean_draft", "Mean draft with flooded compartments.", "mm", "d_m"),
            Output("tilt", "Tilt with flooded compartments.", "deg", "θ"),
            Output("rain_mass", "Mass of the rainwater.", "kg", "m_w"),
            Output("liquid_density", "Density used for the buoyancy.", "kg/m**3", "ρ"),
        ),
        formulas=(
            "ρ = min(G, 0.7)·1000 kg/m³, m_w = 1000·π/4·D²·0.25 m",
            "A_p = π·(R² − R_i²), A_d = π·R_i², R = D_r/2, R_i = R − w",
            "d = m/(ρ·A_p) ≤ h_d, otherwise (m/ρ + A_d·h_d)/(A_p + A_d); m = m_r or m_r + m_w",
            "Flooded: m = m_r − m_d·ρ/7850, sector φ = 2·2π/n lost from the ring",
            "A = A_p − φ/2·(R² − R_i²), e = 2/3·sin(φ/2)·(R³ − R_i³)/A",
            "I = π/4·(R⁴ − R_i⁴) − (R⁴ − R_i⁴)/4·(φ/2 + sin(φ)/2) − A·e²",
            "d_m = m/(ρ·A), tan θ = m·e/(ρ·I), d_f = d_m + tan θ·(R + e)",
            "η = max(d_n, d_w, d_f)/h_r, f = h_r − max(d_n, d_w, d_f)",
        ),
        assumptions=(
            OWN_STATICS,
            "The deck is flat and stiff in the rain case. A real deck sags and pushes more liquid away, so the pontoons sink a little less.",
            "The weight acts in the middle of the roof.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Strength and stability of the pontoons and of the deck under rainwater are not checked.",
            "Ladder, legs, seal friction, wind and trapped vapour are not included, unless they are part of the mass.",
        ),
        sources=(
            api650(
                "C.3.4.1",
                "Density limit of 0.7, 250 mm of rain over the full tank area, deck and two neighbouring compartments punctured.",
            ),
        ),
        related=("mechanical/T-4202", "mechanical/T-4206", "mechanical/T-4207", "mechanical/T-4210"),
        formula=_formula,
    )
)
