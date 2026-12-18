"""mechanical/G-5401 — preliminary proportions of a welded plate girder."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5401"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
STEEL_DENSITY = 7850.0  # kg/m3

DERIVATION = Source(
    title="Least-weight depth of a doubly symmetric plate girder for a given section modulus and web "
    "slenderness, and least depth for a deflection limit (derived from beam theory; the same reasoning is "
    "given in steel design texts such as Salmon, Johnson & Malhas, Steel Structures, and Bresler, Lin & Scalzi)",
    license_status="public_domain",
    note="With W ≈ A_f·h + t_w·h²/6 and t_w = h/λ, the area A = 2·W/h + 2·h²/(3·λ) is least when "
    "h³ = 1.5·W·λ; the web and the two flanges then have the same area. For a simply supported girder "
    "under uniform load, δ = 5·σ·L²/(24·E·h), which gives the least depth for a deflection limit L/n. "
    "No coefficients from a design standard are used.",
)


def proportions(modulus: float, depth: float, slenderness: float) -> tuple[float, float, float]:
    """Web thickness, area of one flange and total area for a depth and a web slenderness h/t_w."""
    web = depth / slenderness
    flange = modulus / depth - web * depth / 6.0
    return web, flange, 2.0 * flange + web * depth


def _formula(v, ctx):
    modulus = v["design_moment"] * 1.0e6 / v["design_stress"]
    lam = v["web_slenderness"]
    span = v["span"] * 1.0e3
    optimum = (1.5 * modulus * lam) ** (1.0 / 3.0)
    stiffness_depth = 5.0 * v["service_stress"] * span * v["limit_ratio"] / (24.0 * v["elastic_modulus"])
    depth = max(optimum, stiffness_depth)
    if stiffness_depth > optimum:
        ctx.warn(
            "deflection_governs_depth",
            f"The deflection limit needs a depth of {stiffness_depth:.0f} mm, more than the least-weight "
            f"depth of {optimum:.0f} mm, so the proportions are given for the deeper girder.",
        )
    web, flange, area = proportions(modulus, depth, lam)
    if flange <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"At the depth of {depth:.0f} mm needed for the deflection limit, a web of slenderness {lam:g} alone "
            "provides more section modulus than the moment needs, so no flange area can be derived.",
            hint="The girder is governed by stiffness, not strength. Use a higher web slenderness (a thinner "
            "web), or size the girder from the second moment of area needed for deflection.",
        )
    _, _, least_area = proportions(modulus, optimum, lam)
    if span / depth > 25.0 or span / depth < 6.0:
        ctx.warn(
            "span_to_depth_unusual",
            f"The span is {span / depth:.1f} times the depth. Plate girders are usually between about 8 and "
            "20; check the inputs or expect another criterion to govern.",
        )
    return {
        "required_modulus": modulus,
        "optimum_depth": optimum,
        "deflection_depth": stiffness_depth,
        "depth": depth,
        "web_thickness": web,
        "flange_area": flange,
        "total_area": area,
        "mass_per_length": area * STEEL_DENSITY / 1.0e6,
        "span_to_depth": span / depth,
        "area_over_least": area / least_area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Plate girder: preliminary depth, web and flange sizes",
        version="1.0.0",
        summary=(
            "First proportions of a doubly symmetric welded plate girder: the section modulus needed for the "
            "design moment, the depth that gives the least steel for a chosen web slenderness, the least "
            "depth that meets a deflection limit, and for the governing depth the web thickness, the area of "
            "each flange and the mass per metre."
        ),
        keywords=(
            "plate girder sizing",
            "economic depth",
            "optimum girder depth",
            "welded I girder",
            "preliminary girder design",
            "flange area",
            "板梁截面初选",
            "经济梁高",
            "最小梁高",
            "焊接工字梁",
            "腹板厚度",
            "翼缘面积",
        ),
        inputs=(
            Param("design_moment", "Design bending moment.", unit="kN*m", symbol="M", **_POS),
            Param(
                "design_stress",
                "Bending stress to design for under the design moment: the design strength of the steel, "
                "reduced if buckling is expected to govern.",
                unit="MPa",
                symbol="f",
                **_POS,
            ),
            Param(
                "web_slenderness",
                "Target ratio of web depth to web thickness. Its limit depends on the design standard and "
                "on the stiffeners intended.",
                unit="1",
                symbol="λ",
                hard_min=20.0,
                hard_max=400.0,
            ),
            Param("span", "Span of the simply supported girder.", unit="m", symbol="L", **_POS),
            Param(
                "service_stress",
                "Bending stress at midspan under the unfactored loads that the deflection limit applies to.",
                unit="MPa",
                symbol="σ_s",
                **_POS,
            ),
            Param(
                "limit_ratio",
                "The n of the deflection limit span/n.",
                unit="1",
                symbol="n",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
        ),
        outputs=(
            Output("depth", "Depth to start from: the larger of the two depths below.", "mm", "h"),
            Output("web_thickness", "Web thickness at the target slenderness.", "mm", "t_w"),
            Output("flange_area", "Area of each flange.", "mm**2", "A_f"),
            Output("mass_per_length", "Mass per metre of the three plates, steel at 7850 kg/m³.", "kg/m", "m"),
            Output("required_modulus", "Section modulus needed, M/f.", "mm**3", "W"),
            Output("optimum_depth", "Depth for the least steel area.", "mm", "h_opt"),
            Output("deflection_depth", "Least depth that meets the deflection limit.", "mm", "h_min"),
            Output("total_area", "Area of the cross-section.", "mm**2", "A", intermediate=True),
            Output("span_to_depth", "Span divided by depth.", "1", "L/h", intermediate=True),
            Output(
                "area_over_least",
                "Area relative to the least-weight girder (1 when the least-weight depth governs).",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "W = M/f",
            "h_opt = (1.5·W·λ)^(1/3)",
            "h_min = 5·σ_s·L·n/(24·E)",
            "t_w = h/λ",
            "A_f = W/h − t_w·h/6",
            "A = 2·A_f + t_w·h",
        ),
        assumptions=(
            "Doubly symmetric I-section; the depth is taken as both the web depth and the distance between "
            "flange centroids, which is accurate enough for first proportions.",
            "The deflection depth is for a simply supported girder under uniform load with constant section.",
            "The steel area changes little near the optimum: a depth 10 % either side costs under 2 %.",
        ),
        limitations=(
            "These are starting proportions. Round the plates to available thicknesses and then check "
            "bending, shear, web buckling, flange slenderness, lateral-torsional buckling and deflection "
            "to the design standard.",
            "Web slenderness limits, minimum web thickness and stiffener rules are not built in.",
            "Hybrid girders, unequal flanges and tapered girders are not covered.",
        ),
        sources=(DERIVATION,),
        related=("mechanical/G-5002", "mechanical/G-1201", "mechanical/G-8006"),
        formula=_formula,
    )
)
