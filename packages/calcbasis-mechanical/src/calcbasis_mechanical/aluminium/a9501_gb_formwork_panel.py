"""mechanical/A-9501 — aluminium formwork panels (JGJ 386-2016)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import load, need, passes, positive
from ._jgj import J386_NOTE, jgj386

CALC_ID = "mechanical/A-9501"


def _formula(v, ctx):
    span, width = v["span"], v["width"]
    line, line_k = v["design_pressure"] * width / 1.0e3, v["characteristic_pressure"] * width / 1.0e3
    limit = min(1.5, span / 400.0)
    out = {
        "moment": line * span**2 / 8.0e6,
        "stress": line * span**2 / 8.0 / v["section_modulus"],
        "deflection": 5.0 * line_k * span**4 / (384.0 * v["youngs_modulus"] * v["inertia"]),
        "deflection_limit": limit,
    }
    uses = [out["stress"] / v["design_strength"], out["deflection"] / limit]
    if v["face_thickness"] is not None:
        side, face = need(v, "rib_spacing", "The face plate"), v["face_thickness"]
        stiff = v["youngs_modulus"] * face**3 / (12.0 * (1.0 - v["poisson_ratio"] ** 2))
        out["face_stress"] = 6.0 * v["moment_factor"] * v["design_pressure"] / 1.0e3 * (side / face) ** 2
        out["face_deflection"] = v["deflection_factor"] * v["characteristic_pressure"] / 1.0e3 * side**4 / stiff
        out["face_deflection_limit"] = min(1.5, side / 400.0)
        strength = v["face_strength"] or v["design_strength"]
        uses += [out["face_stress"] / strength, out["face_deflection"] / out["face_deflection_limit"]]
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The panel")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium formwork panel: strength and deflection (JGJ 386)",
        version="1.0.0",
        summary=(
            "Bending stress and deflection of an aluminium formwork panel between its supports, and of the "
            "face plate between its ribs, by JGJ 386."
        ),
        keywords=(
            "aluminium formwork panel deflection",
            "aluform slab panel bending check",
            "aluminum formwork face plate rib spacing",
            "铝合金模板 面板 受弯 挠度",
            "JGJ 386 铝模板 平面模板 验算",
        ),
        inputs=(
            positive("span", "Span of the panel between supports.", "mm", "L"),
            positive("width", "Width of the panel that carries load to the section.", "mm", "b"),
            load("design_pressure", "Pressure for the strength, design value.", "kPa", "q_d"),
            load("characteristic_pressure", "Pressure for the deflection, characteristic value.", "kPa", "q_k"),
            positive("section_modulus", "Section modulus of the panel.", "mm**3", "W_a"),
            positive("inertia", "Second moment of area of the panel.", "mm**4", "I_a"),
            positive(
                "design_strength", "Design bending strength; in the soft zone of a weld the lower value.", "MPa", "f_a"
            ),
            positive("face_thickness", "Thickness of the face plate, for its check.", "mm", "t", required=False),
            positive(
                "rib_spacing", "Shorter side of a field of the face plate between ribs.", "mm", "l", required=False
            ),
            positive("face_strength", "Strength of the face plate, if it differs.", "MPa", "f_f", required=False),
            positive(
                "moment_factor",
                "Moment factor of the field.",
                "1",
                "m",
                hard_max=0.5,
                default=0.0513,
                default_reason=(
                    "Square field fixed on four sides, from the worked example of the code; longer fields have more."
                ),
            ),
            positive(
                "deflection_factor",
                "Deflection factor of the field.",
                "1",
                "k",
                hard_max=0.2,
                default=0.00127,
                default_reason=(
                    "Square field fixed on four sides, from the worked example of the code; longer fields have more."
                ),
            ),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
            positive(
                "poisson_ratio",
                "Poisson ratio.",
                "1",
                "ν",
                hard_max=0.49,
                default=0.3,
                default_reason="Value of the worked example of the code.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("moment", "Moment at midspan.", "kN*m", "M"),
            Output("stress", "Bending stress of the panel.", "MPa", "σ"),
            Output("deflection", "Deflection of the panel.", "mm", "v"),
            Output("deflection_limit", "Its limit.", "mm", "v_lim"),
            Output("face_stress", "Bending stress of the face plate.", "MPa", "σ_f"),
            Output("face_deflection", "Deflection of the face plate.", "mm", "v_f"),
            Output("face_deflection_limit", "Its limit.", "mm", "v_f,lim"),
        ),
        formulas=(
            "M = q_d·b·L²/8, σ = M/W_a ≤ f_a",
            "v = 5·q_k·b·L⁴/(384·E·I_a)",
            "v_lim = min(L/400, 1.5 mm), v_f,lim = min(l/400, 1.5 mm)",
            "σ_f = 6·m·q_d·l²/t²",
            "v_f = k·q_k·l⁴/B, B = E·t³/(12·(1 − ν²))",
            "U = max(σ/f_a, v/v_lim, σ_f/f_f, v_f/v_f,lim)",
        ),
        assumptions=(
            "The panel spans as a beam on two supports.",
            "The ribs are stiff enough to hold the face plate.",
        ),
        limitations=(
            J386_NOTE,
            "The ribs bend too, and their deflection adds to that of the face plate.",
            "Welds of the ribs: check them with A-6402.",
            "The pressure of fresh concrete is in L-9202.",
        ),
        sources=(
            jgj386(
                "4.2.1 and 4.3.1 with commentary",
                "Panel as a beam on two supports, deflection limits, face plate as a fixed plate.",
            ),
        ),
        related=(
            "mechanical/L-9202",
            "mechanical/A-9503",
            "mechanical/A-9507",
        ),
        formula=_formula,
    )
)
