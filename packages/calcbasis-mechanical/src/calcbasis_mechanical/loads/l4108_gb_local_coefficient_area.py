"""mechanical/L-4108 — area reduction of the local shape coefficient μ_s1, GB 50009-2012 clauses 8.3.3 and 8.3.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-4108"

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.3.3, items 2 and 3; 8.3.4, expression (8.3.4)",
    note="Members not loaded directly by the wind may reduce μ_s1 by tributary area: factor 1.0 up to 1 m²; "
    "from 25 m² 0.8 for walls, 0.6 for roof zones with |μ_s1| > 1.0 and 1.0 for other roof zones; between, "
    "μ_s1(A) = μ_s1(1) + [μ_s1(25) − μ_s1(1)] log A/1.4. Projecting parts (eaves, canopies, sunshades, edge "
    "trims) take −2.0; other buildings 1.25 times the shape coefficient of 8.3.1. Read from a public "
    "full-text copy of the 2012 edition (yuanlin8.com building code library). The zone coefficients of "
    "Table 8.3.3 are not reproduced.",
)


def _formula(v, ctx):
    surface, area = v["surface"], v["tributary_area"]
    if surface == "projecting_part":
        base = -2.0
    elif surface == "other_building":
        mu_s = v["shape_coefficient"]
        if mu_s is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: other_building needs shape_coefficient, the μ_s of 8.3.1.",
                hint="μ_s1 is then 1.25 μ_s (8.3.3 item 3).",
            )
        base = 1.25 * mu_s
    else:
        base = v["local_coefficient"]
        if base is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give local_coefficient, the μ_s1 of the zone from Table 8.3.3 (area 1 m² or less).",
                hint="For eaves and canopies use surface projecting_part, for other buildings other_building.",
            )
    if v["member"] == "direct":
        factor = 1.0
    elif surface == "wall":
        factor = 0.8
    elif surface == "roof" and abs(base) > 1.0:
        factor = 0.6
    elif surface == "roof":
        factor = 1.0
    else:
        factor = 1.0
        ctx.warn(
            "no_area_reduction",
            "8.3.4 gives the area reduction for walls and roofs of enclosed rectangular buildings; it was not "
            "applied to this surface.",
        )
    if area >= 25.0:
        reduced = factor * base
    else:
        reduced = base + (factor * base - base) * math.log10(max(area, 1.0)) / 1.4
    return {"local_coefficient": reduced, "unreduced_coefficient": base, "reduction_factor": reduced / base}


register(
    Calculation(
        id=CALC_ID,
        name="Local shape coefficient μ_s1 with area reduction (GB 50009)",
        version="1.0.0",
        summary=(
            "Local shape coefficient μ_s1 for cladding and its supports by GB 50009-2012 8.3.3 and 8.3.4: "
            "−2.0 for projecting parts, 1.25 μ_s for buildings outside Table 8.3.3, or the zone value given, "
            "and for members not loaded directly by the wind (purlins, girts, curtain wall frames) the "
            "reduction by tributary area: none up to 1 m², 0.8 for walls and 0.6 for roof zones with "
            "|μ_s1| > 1 from 25 m², logarithmic in between."
        ),
        keywords=(
            "GB 50009",
            "local shape coefficient",
            "tributary area",
            "area reduction",
            "cladding wind load",
            "purlin wind load",
            "Chinese wind load",
            "局部体型系数",
            "从属面积",
            "从属面积折减",
            "μs1",
            "围护结构风荷载",
            "国标风荷载",
        ),
        inputs=(
            Param(
                "surface",
                "wall or roof of an enclosed rectangular building (zone value from Table 8.3.3), "
                "projecting_part (eaves, canopy, sunshade, edge trim: −2.0), other_building (1.25 μ_s).",
                kind="choice",
                choices=("wall", "roof", "projecting_part", "other_building"),
            ),
            Param(
                "local_coefficient",
                "μ_s1 of the zone for an area of 1 m² or less (Table 8.3.3), for wall and roof.",
                symbol="μ_s1(1)",
                required=False,
                hard_min=-5.0,
                hard_max=5.0,
            ),
            Param(
                "shape_coefficient",
                "Shape coefficient μ_s of 8.3.1, for other_building.",
                symbol="μ_s",
                required=False,
                hard_min=-5.0,
                hard_max=5.0,
            ),
            Param(
                "member",
                "direct: the element takes the wind directly (panel, glass, its fixings), no reduction; "
                "supporting: member not loaded directly (purlin, girt, frame), area reduction applies.",
                kind="choice",
                choices=("direct", "supporting"),
            ),
            Param(
                "tributary_area",
                "Tributary area A of the member.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("local_coefficient", "Local shape coefficient for the area.", "1", "μ_s1"),
            Output("unreduced_coefficient", "Coefficient before the area reduction.", "1", "μ_s1(1)"),
            Output("reduction_factor", "Ratio of the reduced to the unreduced coefficient.", "1", intermediate=True),
        ),
        formulas=(
            "μ_s1(A) = μ_s1(1) + [μ_s1(25) − μ_s1(1)]·log A/1.4",
            "μ_s1(25) = 0.8 μ_s1(1) wall, 0.6 μ_s1(1) roof with |μ_s1| > 1, μ_s1(1) other roof",
            "no reduction up to 1 m²; the 25 m² factor from 25 m² on (log 25 ≈ 1.4)",
        ),
        assumptions=("The zone coefficient already corresponds to the zone the member is in.",),
        limitations=(
            "The zone coefficients of Table 8.3.3 are inputs.",
            "Internal pressure is separate (mechanical/L-4109).",
        ),
        sources=(GB_50009,),
        related=("mechanical/L-4006", "mechanical/L-4109"),
        formula=_formula,
    )
)
