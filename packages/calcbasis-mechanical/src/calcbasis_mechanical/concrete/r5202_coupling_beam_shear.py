"""mechanical/R-5202 — Shear strength of a coupling beam (JGJ 3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STIRRUP_STEEL,
    crushing,
    gb50010,
    jgj3,
    stirrup_strength,
    weak_concrete,
)
from ._wall import (
    GAMMA,
    QUAKE,
    SCOPE_WALL,
    coupling_limit,
)

CALC_ID = "mechanical/R-5202"


def _formula(v, ctx):
    b, h, h0, span = v["width"], v["height"], v["effective_depth"], v["clear_span"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    slender = span / h
    quake = v["earthquake"] == "yes"
    gamma = GAMMA if quake else 1.0
    fc, ft, _ = CONCRETE[v["concrete"]]
    share, ties = ((0.42, 1.0) if slender > 2.5 else (0.38, 0.9)) if quake else (0.7, 1.0)
    fyv = stirrup_strength(v["stirrup_steel"])
    limit = coupling_limit(slender, quake) * crushing(v["concrete"]) * fc * b * h0
    plain = share * ft * b * h0
    demand = gamma * v["shear"] * 1000.0
    needed = max(demand - plain, 0.0)
    area = v["legs"] * math.pi * v["stirrup_diameter"] ** 2 / 4.0
    result = {
        "concrete_share": plain / gamma / 1000.0,
        "section_limit": limit / gamma / 1000.0,
        "needed_steel": 1000.0 * needed / (ties * fyv * h0),
        "span_ratio": slender,
    }
    if needed > 0.0:
        result["largest_spacing"] = area * ties * fyv * h0 / needed
    most = 100.0 if quake else 150.0
    spacing = v["spacing"] if v["spacing"] is not None else min(result.get("largest_spacing", most), most)
    steel = ties * fyv * area / spacing * h0
    strength = min(plain + steel, limit)
    result.update(
        {
            "spacing_used": spacing,
            "steel_share": steel / gamma / 1000.0,
            "capacity": strength / gamma / 1000.0,
            "utilization": 100.0 * demand / strength,
        }
    )
    if demand > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The shear force is above the limit of the section (7.2.22). More stirrups do not help.",
        )
    if steel < needed * (1.0 - 1e-9):
        ctx.warn("too_few_stirrups", "The stirrups are too few for this shear force.")
    if slender >= 5.0:
        ctx.warn("frame_beam", "From a span of five times the height, 7.1.3 asks for the rules of a frame beam.")
    weak_concrete(v["concrete"], v["stirrup_steel"], ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a coupling beam (JGJ 3)",
        version="1.0.0",
        summary="Shear strength and stirrups of a concrete coupling beam between shear walls, with and without an earthquake, to JGJ 3, 7.2.22 and 7.2.23.",
        keywords=(
            "coupling beam",
            "link beam",
            "stirrups",
            "shear strength",
            "连梁",
            "连梁受剪承载力",
            "连梁箍筋",
            "跨高比",
            "JGJ 3",
        ),
        inputs=(
            positive("shear", "Design shear force (mechanical/R-5201).", "kN", "V"),
            positive("width", "Width of the beam, mostly the thickness of the wall.", "mm", "b_b"),
            positive("height", "Height of the beam.", "mm", "h_b"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_b0"
            ),
            positive("clear_span", "Clear span between the walls.", "mm", "l_n"),
            CONCRETE_GRADE,
            positive("stirrup_diameter", "Diameter of the stirrups.", "mm", "d_v"),
            Param(
                "legs",
                "Number of stirrup legs.",
                unit="1",
                symbol="n",
                default=2.0,
                default_reason="one closed stirrup",
                hard_min=1.0,
                hard_max=16.0,
            ),
            positive(
                "spacing",
                "Spacing of the stirrups. Left out: the largest by strength, at most 100 mm with an earthquake and 150 mm without.",
                "mm",
                "s",
                False,
            ),
            STIRRUP_STEEL,
            QUAKE,
        ),
        outputs=(
            Output("capacity", "Shear strength.", "kN", "V_u"),
            Output("utilization", "Shear force over strength.", "percent", "η"),
            Output("needed_steel", "Stirrups for each metre of the beam, by strength alone.", "mm**2/m", "a_n"),
            Output("largest_spacing", "Largest spacing by strength. Left out if no stirrups are needed.", "mm", "s_n"),
            Output("spacing_used", "Spacing that the strength is for.", "mm", "s_u"),
            Output("concrete_share", "Share of the concrete.", "kN", "V_c"),
            Output("steel_share", "Share of the stirrups.", "kN", "V_s"),
            Output("section_limit", "Largest shear force for this section.", "kN", "V_max"),
            Output("span_ratio", "Clear span over height.", "1", "r_b"),
        ),
        formulas=(
            "V_u = min(V_c + V_s, V_max), η = V/V_u",
            "V_c = 0.7·f_t·b_b·h_b0, V_s = f_yv·A_sv·h_b0/s_u, A_sv = n·π·d_v²/4",
            "earthquake, r_b > 2.5: V_c = 0.42·f_t·b_b·h_b0/γ_RE, V_s = f_yv·A_sv·h_b0/(s_u·γ_RE)",
            "earthquake, r_b ≤ 2.5: V_c = 0.38·f_t·b_b·h_b0/γ_RE, V_s = 0.9·f_yv·A_sv·h_b0/(s_u·γ_RE)",
            "V_max = 0.25·β_c·f_c·b_b·h_b0; earthquake 0.20 for r_b > 2.5, else 0.15, over γ_RE = 0.85",
            "r_b = l_n/h_b",
            "a_n = (V − V_c)/(f_yv·h_b0), with the factors above; s_n = A_sv/a_n",
        ),
        assumptions=("The stirrups stand at the same spacing over the whole beam.",),
        limitations=(
            SCOPE_WALL,
            "The rules for the stirrups are in mechanical/R-5203.",
            "Crossed bars are not covered.",
        ),
        sources=(
            jgj3("7.2.22, 7.2.23, 7.1.3", "Shear strength of coupling beams."),
            gb50010("4.2.3, 6.3.1", "Strength of the stirrups and factor for high strength concrete."),
        ),
        related=(
            "mechanical/R-5201",
            "mechanical/R-5203",
            "mechanical/R-2102",
        ),
        formula=_formula,
    )
)
