"""mechanical/T-4202 — buoyancy of a double-deck floating roof (API 650, C.3.4)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import OTHER_EDITIONS, WATER, api650, positive
from ._floating import (
    COMPARTMENTS,
    FLOODED,
    GRAVITY_INPUT,
    OWN_STATICS,
    RAIN,
    RIM,
    ROOF_DIAMETER,
    TANK_DIAMETER,
    check_plan,
    flooded_float,
    product_density,
)

CALC_ID = "mechanical/T-4202"


def _formula(v, ctx):
    ring = v["ring_width"]
    check_plan(CALC_ID, v, ring)
    density = product_density(v["specific_gravity"])
    outer = v["roof_diameter"] / 2.0
    if v["rain_depth"] < RAIN:
        ctx.warn("emergency_drains", "Less than 250 mm of rainwater needs emergency drains that hold this depth.")
    rain = WATER * math.pi / 4.0 * v["tank_diameter"] ** 2 * v["rain_depth"] / 1000.0
    angle = 2.0 * math.pi / v["compartments"] * (2.0 if v["flooded_compartments"] == "two" else 1.0)
    hurt = flooded_float(v["roof_mass"], density, outer, outer - ring, True, angle)
    area = math.pi * outer**2
    drafts = (v["roof_mass"] / (density * area), (v["roof_mass"] + rain) / (density * area), hurt["deepest"])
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
        name="API 650 Appendix C double-deck roof buoyancy",
        version="1.0.0",
        summary="How deep a double-deck floating roof sinks: in normal service, with rainwater on it, and with two neighbouring outer compartments flooded, by the load cases of API 650, C.3.4.1.",
        keywords=(
            "double-deck floating roof buoyancy",
            "API 650 double deck roof",
            "floating roof two compartments flooded",
            "double deck roof draft",
            "双盘浮顶浮力",
            "双盘式浮顶吃水",
            "浮顶隔舱进水",
        ),
        inputs=(
            ROOF_DIAMETER,
            TANK_DIAMETER,
            positive("ring_width", "Width of the outer ring of compartments, along the radius.", "m", "w"),
            COMPARTMENTS,
            RIM,
            positive("roof_mass", "Mass of the whole roof with seal, legs and ladder load.", "kg", "m_r"),
            GRAVITY_INPUT,
            Param(
                "rain_depth",
                "Rainwater on the roof, as a depth over the full tank area.",
                unit="mm",
                symbol="h_w",
                default=RAIN,
                default_reason="API 650, C.3.4.1 a, for roofs without emergency drains",
                hard_min=0.0,
                hard_max=2000.0,
            ),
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
            "ρ = min(G, 0.7)·1000 kg/m³, m_w = 1000·π/4·D²·h_w",
            "d_n = m_r/(ρ·π·R²), d_w = (m_r + m_w)/(ρ·π·R²), R = D_r/2, R_i = R − w",
            "Flooded: sector φ = 2·2π/n lost from the outer ring",
            "A = π·R² − φ/2·(R² − R_i²), e = 2/3·sin(φ/2)·(R³ − R_i³)/A",
            "I = π/4·R⁴ − (R⁴ − R_i⁴)/4·(φ/2 + sin(φ)/2) − A·e²",
            "d_m = m_r/(ρ·A), tan θ = m_r·e/(ρ·I), d_f = d_m + tan θ·(R + e)",
            "η = max(d_n, d_w, d_f)/h_r, f = h_r − max(d_n, d_w, d_f)",
        ),
        assumptions=(
            OWN_STATICS,
            "The roof is stiff and its underside is flat. The weight acts in the middle of the roof.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Compartments nearer to the middle tilt the roof less but can be larger; check them too if they are.",
            "Strength of the roof, ladder, legs, seal friction and wind are not included, unless they are part of the mass.",
        ),
        sources=(
            api650(
                "C.3.4.1",
                "Density limit of 0.7, 250 mm of rain unless emergency drains keep less, two neighbouring compartments punctured.",
            ),
        ),
        related=("mechanical/T-4201", "mechanical/T-4206", "mechanical/T-4207", "mechanical/T-4210"),
        formula=_formula,
    )
)
