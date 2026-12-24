"""mechanical/R-2802 — Shear strength of a frame beam in an earthquake (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    LOAD_KIND,
    SCOPE,
    STIRRUP_STEEL,
    crushing,
    gb50010,
    shear_share,
    stirrup_strength,
)

CALC_ID = "mechanical/R-2802"


def _formula(v, ctx):
    if v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    grade, b, h, h0 = v["concrete"], v["width"], v["height"], v["effective_depth"]
    fc, ft, _ = CONCRETE[grade]
    fyv = stirrup_strength(v["stirrup_steel"])
    ratio = v["clear_span"] * 1000.0 / h
    most = 0.20 if ratio > 2.5 else 0.15
    limit = most * crushing(grade) * fc * b * h0 / 0.85
    share, slope = shear_share(v["load_kind"], v["shear_span"], h0, CALC_ID)
    plain = 0.6 * share * ft * b * h0 / 0.85
    force = v["shear"] * 1000.0
    area = v["legs"] * math.pi * v["stirrup_diameter"] ** 2 / 4.0
    needed = max(force - plain, 0.0) * 0.85 / (fyv * h0)
    result = {
        "concrete_share": plain / 1000.0,
        "section_limit": limit / 1000.0,
        "needed_steel": 1000.0 * needed,
        "span_ratio": ratio,
        "section_factor": most,
    }
    if needed > 0.0:
        result["largest_spacing"] = area / needed
    spacing = v["spacing"] if v["spacing"] is not None else result.get("largest_spacing")
    if spacing is not None:
        steel = fyv * area / spacing * h0 / 0.85
        capacity = min(plain + steel, limit)
        result.update(
            {"stirrup_share": steel / 1000.0, "capacity": capacity / 1000.0, "utilization": 100.0 * force / capacity}
        )
        if limit >= force > capacity * (1.0 + 1e-9):
            ctx.warn("too_few_stirrups", "The stirrups are not enough for this shear force.")
    if force > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The web crushes before the stirrups yield. Make the beam wider or deeper or use stronger concrete.",
        )
    if slope > 0.0:
        result["shear_span_ratio"] = slope
    if b < 200.0 or h / b > 4.0 or ratio < 4.0:
        ctx.warn(
            "shape",
            "The code advises a width of at least 200 mm, a height of at most four times the width and a clear span of at least four times the height (11.3.5).",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a frame beam in an earthquake (GB/T 50010)",
        version="1.0.0",
        summary="Least section, shear strength and largest stirrup spacing of a concrete frame beam under a load combination with an earthquake, to GB/T 50010, 11.3.3 to 11.3.5.",
        keywords=(
            "seismic shear",
            "frame beam",
            "stirrups",
            "section limit",
            "earthquake",
            "抗震受剪承载力",
            "框架梁箍筋",
            "剪压比",
            "承载力抗震调整系数",
            "跨高比",
            "斜截面抗震",
            "GB 50010",
        ),
        inputs=(
            positive("shear", "Design shear force with the earthquake, from R-2801.", "kN", "V"),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            positive("clear_span", "Clear span between the columns.", "m", "l_n"),
            CONCRETE_GRADE,
            STIRRUP_STEEL,
            positive("stirrup_diameter", "Diameter of the stirrups.", "mm", "d_v"),
            Param(
                "legs",
                "Number of legs of one set of stirrups across the width.",
                unit="1",
                symbol="n",
                default=2.0,
                default_reason="one closed stirrup",
                hard_min=1.0,
                hard_max=12.0,
            ),
            positive("spacing", "Spacing of the stirrups, if it is known.", "mm", "s", False),
            *LOAD_KIND,
        ),
        outputs=(
            Output("capacity", "Shear strength in an earthquake, not above the limit of the section.", "kN", "V_u"),
            Output("utilization", "Shear force over this strength.", "percent", "η"),
            Output("largest_spacing", "Largest spacing that is strong enough. R-2803 may ask for less.", "mm", "s_max"),
            Output("concrete_share", "Part of the concrete.", "kN", "V_c"),
            Output("stirrup_share", "Part of the stirrups.", "kN", "V_s"),
            Output("section_limit", "Largest shear force for this section.", "kN", "V_max"),
            Output("needed_steel", "Stirrup steel that is needed per length.", "mm**2/m", "a_n"),
            Output("shear_span_ratio", "Shear span ratio that counts, for concentrated loads.", "1", "λ"),
            Output("span_ratio", "Clear span over height.", "1", "r_l"),
            Output("section_factor", "Factor of the section limit.", "1", "k_s"),
        ),
        formulas=(
            "V_u = min(V_c + V_s, V_max), η = V/V_u",
            "V_c = 0.6·α_cv·f_t·b·h_0/γ_RE, α_cv = 0.7; concentrated loads: 1.75/(λ + 1), λ = a/h_0, 1.5 ≤ λ ≤ 3",
            "V_s = f_yv·A_sv/s·h_0/γ_RE, A_sv = n·π·d_v²/4",
            "V_max = k_s·β_c·f_c·b·h_0/γ_RE, k_s = 0.20 for r_l > 2.5, else 0.15, r_l = l_n/h",
            "a_n = (γ_RE·V − 0.6·α_cv·f_t·b·h_0)/(f_yv·h_0), s_max = A_sv/a_n",
            "γ_RE = 0.85",
        ),
        assumptions=(
            "Repeated bending to both sides opens cracks both ways, so the concrete keeps only 60 % of its share.",
        ),
        limitations=(
            SCOPE,
            "The shear force has to be raised first so that the beam bends before it shears (R-2801).",
            "Spacing, diameter and length of the dense stirrups at the ends follow R-2803.",
            "The factor γ_RE is 1.0 when only the upright earthquake counts (11.1.6).",
            "Link beams between walls have their own rules (11.7).",
        ),
        sources=(
            gb50010("11.3.3 to 11.3.5", "Section limit, shear strength and shape of the beam."),
            gb50010("Table 11.1.6", "Factor for the strength in shear in an earthquake."),
        ),
        related=(
            "mechanical/R-2801",
            "mechanical/R-2803",
            "mechanical/R-2102",
        ),
        formula=_formula,
    )
)
