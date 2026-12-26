"""mechanical/J-4601 — brick chimney: strength and cracking of a level section (GB 50051)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import CHIMNEY_SCOPE, gb50051, ring_section, wrong

CALC_ID = "mechanical/J-4601"


_ALPHA = {"M5_or_more": 0.0015, "M2.5": 0.0020}


def _formula(v, ctx):
    outer, wall = v["outer_diameter"], v["wall"] / 1000.0
    if 2.0 * wall >= outer:
        raise wrong(
            CALC_ID, "the wall is thicker than half the diameter.", "Give the wall in mm and the diameter in m."
        )
    area, gyration, core = ring_section(outer, wall)
    eccentricity, service = v["moment"] / v["load"], v["service_moment"] / v["load"]
    slenderness = v["height_above"] / outer
    factor = 1.0 / (1.0 + (eccentricity / gyration + slenderness * math.sqrt(_ALPHA[v["mortar"]])) ** 2)
    capacity = factor * v["strength"] * area * 1000.0
    met = True
    if v["upright_bars"] == "no":
        if service > core * (1.0 + 1e-9):
            ctx.warn(
                "cracks", "The load leaves the core of the ring under the characteristic wind, so joints open (6.2.2)."
            )
            met = False
        if eccentricity > 0.3 * outer * (1.0 + 1e-9):
            ctx.warn("too_eccentric", "The load is more than 0.6·a from the centre under the design wind (6.2.3).")
            met = False
    use = v["load"] / capacity
    if use > 1.0:
        ctx.warn("overloaded", "The load is larger than the strength of the section.")
    return {
        "utilization": use,
        "capacity": capacity,
        "factor": factor,
        "slenderness": slenderness,
        "eccentricity": eccentricity,
        "eccentricity_limit": 0.3 * outer,
        "service_eccentricity": service,
        "core": core,
        "area": area,
        "rules_met": float(met),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Brick chimney: strength and cracking of a level section (GB 50051)",
        version="1.0.0",
        summary="Compression strength of a level section of a round brick chimney under its weight and the wind, with the limits for the place of the load that keep the joints closed.",
        keywords=(
            "brick chimney",
            "chimney",
            "砖烟囱",
            "烟囱筒壁",
            "GB 50051",
            "wind on chimney",
            "eccentric compression",
            "ring section",
            "core distance",
            "水平截面承载力",
            "抗裂度",
            "偏心距",
            "核心距",
            "高径比",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "load",
                "Design weight of the chimney above the section, with everything that hangs on it.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("moment", "Design moment of the wind at the section.", unit="kN*m", symbol="M", hard_min=0.0),
            Param(
                "service_moment",
                "Characteristic moment of the wind at the section, for the check of cracks.",
                unit="kN*m",
                symbol="M_k",
                hard_min=0.0,
            ),
            Param(
                "outer_diameter",
                "Outer diameter of the brick wall at the section.",
                unit="m",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall",
                "Thickness of the brick wall at the section, without lining.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height_above",
                "From the section to the top of the chimney.",
                unit="m",
                symbol="h_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength",
                "Design compressive strength of the brickwork, for example from mechanical/J-1001.",
                unit="MPa",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mortar",
                "Grade of the mortar.",
                kind="choice",
                choices=("M5_or_more", "M2.5"),
                required=False,
                default="M5_or_more",
                default_reason="common for chimneys",
            ),
            Param(
                "upright_bars",
                "yes: the wall has upright bars, so the limits for the place of the load do not apply (6.2.4).",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="plain brickwork",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Compression strength of the section.", "kN", "N_u"),
            Output("factor", "Factor for the height and the eccentricity.", "1", "φ"),
            Output("slenderness", "Height above the section over the diameter.", "1", "β"),
            Output("eccentricity", "Eccentricity under the design wind.", "m", "e_0"),
            Output("eccentricity_limit", "Largest eccentricity under the design wind, 0.6·a.", "m", "e_max"),
            Output("service_eccentricity", "Eccentricity under the characteristic wind.", "m", "e_k"),
            Output("core", "Core distance of the ring.", "m", "r_com"),
            Output("area", "Area of the ring.", "m**2", "A"),
            Output(
                "rules_met",
                "1: both limits for the place of the load are met or do not apply. 0: at least one is not.",
                "1",
                "ok",
            ),
        ),
        formulas=(
            "N ≤ φ·f·A",
            "φ = 1/(1 + (e_0/i + β·√α)²), β = h_d/d",
            "e_k ≤ r_com = W/A, e_0 ≤ 0.6·a",
        ),
        assumptions=(
            "Full ring without openings. a, from the centre to the outer face, is half the outer diameter.",
            "The diameter in the slenderness is the outer one at the section.",
            "The wind moment contains the part from the lean of the chimney, if there is any.",
        ),
        limitations=(
            CHIMNEY_SCOPE,
            "A section with a flue opening is weaker. Use the area, the radius of gyration and the core distance of the real section.",
            "For places with earthquakes the upright bars follow from mechanical/J-4603.",
        ),
        sources=(
            gb50051("6.2.1 to 6.2.4", "Equations 6.2.1-1 to 6.2.1-3, 6.2.2-1, 6.2.2-2 and 6.2.3."),
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Ring",
                note="Area, radius of gyration and core distance of a ring.",
            ),
        ),
        related=(
            "mechanical/J-4602",
            "mechanical/J-4603",
            "mechanical/J-2001",
        ),
        formula=_formula,
    )
)
