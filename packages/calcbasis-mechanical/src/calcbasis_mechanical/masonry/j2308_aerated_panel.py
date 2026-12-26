"""mechanical/J-2308 — reinforced aerated concrete panel in bending, shear and deflection (JGJ/T 17)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import AERATED, AERATED_PRODUCT, jgj17, wrong

CALC_ID = "mechanical/J-2308"


def _formula(v, ctx):
    width, depth, area = v["width"], v["depth"], v["steel_area"]
    effective = depth - v["bar_distance"]
    if effective <= 0.5 * depth:
        raise wrong(CALC_ID, "the bars are not in the tension half of the panel.", "Check bar_distance and depth.")
    if v["lasting_moment"] > v["service_moment"] * (1.0 + 1e-9):
        raise wrong(
            CALC_ID,
            "the lasting loads are part of the characteristic loads.",
            "lasting_moment is at most service_moment.",
        )
    _, modulus, (crushing, splitting, _, tension) = AERATED[v["grade"]]
    elastic = modulus[v["product"]]
    zone = v["steel_strength"] * area / (crushing * width)
    if zone > 0.5 * effective * (1.0 + 1e-9):
        ctx.warn(
            "too_much_steel", "More steel than 0.5·f_c/f_y. The resistance counts only the steel up to that limit."
        )
        zone = 0.5 * effective
    bending = 0.75 * crushing * width * zone * (effective - zone / 2.0) / 1e6
    shear = 0.45 * splitting * width * effective / 1e3
    if area < 0.0015 * width * depth * (1.0 - 1e-9):
        ctx.warn(
            "little_steel",
            "Less than 0.15 percent of steel. The notes to 5.4.1 ask for 0.20 percent of plain hot-rolled bars or 0.15 percent of ductile cold-rolled ribbed bars.",
        )
    extra = (200000.0 / elastic - 1.0) * area
    axis = (width * depth**2 / 2.0 + extra * effective) / (width * depth + extra)  # from the compression face
    inertia = width * depth**3 / 12.0 + width * depth * (axis - depth / 2.0) ** 2 + extra * (effective - axis) ** 2
    service, lasting = v["service_moment"], v["lasting_moment"]
    stiffness = 0.85 * elastic * inertia / 1e9 * service / (lasting + service)  # θ = 2
    deflection = 5.0 * service * v["span"] ** 2 / (48.0 * stiffness) * 1000.0
    sag = deflection / (5.0 * v["span"])
    edge = service * 1e6 * (depth - axis) / inertia / tension
    ratio = max(v["moment"] / bending, v["shear"] / shear)
    if ratio > 1.0 + 1e-9:
        ctx.warn("overloaded", "The moment or the shear force is larger than the resistance.")
    if sag > 1.0 + 1e-9:
        ctx.warn("deflection", "The deflection is larger than l_0/200.")
    if edge > 1.0 + 1e-9:
        ctx.warn(
            "cracks", "The tension at the edge is above f_tk: the panel cracks under the characteristic loads (5.4.3)."
        )
    return {
        "utilization": ratio,
        "moment_resistance": bending,
        "shear_resistance": shear,
        "deflection": deflection,
        "deflection_utilization": sag,
        "edge_tension_utilization": edge,
        "compression_depth": zone,
        "stiffness": stiffness,
        "inertia": inertia,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced aerated concrete panel in bending, shear and deflection (JGJ/T 17)",
        version="1.0.0",
        summary="Moment and shear resistance of a reinforced panel of autoclaved aerated concrete for walls, floors and roofs, its stiffness with long-term loads, its deflection and the tension at its edge.",
        keywords=(
            "reinforced autoclaved aerated concrete",
            "RAAC panel",
            "AAC slab",
            "ALC panel",
            "加气混凝土板",
            "ALC板",
            "配筋板材",
            "屋面板",
            "外墙板",
            "挠度",
            "masonry",
            "砌体结构",
            "JGJ/T 17",
        ),
        inputs=(
            Param("grade", "Strength grade of the panel.", kind="choice", choices=("A3.5", "A5.0", "A7.5")),
            AERATED_PRODUCT,
            Param(
                "width",
                "Width of the panel.",
                unit="mm",
                symbol="b",
                required=False,
                default=600.0,
                default_reason="common width",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("depth", "Thickness of the panel.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bar_distance",
                "Distance from the middle of the tension bars to the face.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_area",
                "Area of the tension bars in the width.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_strength",
                "Design strength of the bars.",
                unit="MPa",
                symbol="f_y",
                required=False,
                default=270.0,
                default_reason="plain bars HPB300",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span",
                "Span of the panel, simply supported.",
                unit="m",
                symbol="l_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("moment", "Design moment.", unit="kN*m", symbol="M", hard_min=0.0, hard_min_exclusive=True),
            Param("shear", "Design shear force.", unit="kN", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "service_moment",
                "Moment of the characteristic loads at midspan.",
                unit="kN*m",
                symbol="M_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lasting_moment",
                "Moment of the quasi-permanent loads at midspan.",
                unit="kN*m",
                symbol="M_q",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("moment_resistance", "Moment resistance.", "kN*m", "M_u"),
            Output("shear_resistance", "Shear resistance.", "kN", "V_u"),
            Output("deflection", "Deflection with long-term loads.", "mm", "f_d"),
            Output("deflection_utilization", "Deflection over l_0/200.", "1", "u_d"),
            Output(
                "edge_tension_utilization",
                "Tension at the edge under the characteristic loads over the strength f_tk.",
                "1",
                "u_t",
            ),
            Output("compression_depth", "Depth of the compression zone.", "mm", "x"),
            Output("stiffness", "Stiffness with long-term loads.", "kN*m**2", "B"),
            Output("inertia", "Second moment of area of the uncracked section with the bars.", "mm**4", "I_0"),
        ),
        formulas=(
            "f_c·b·x = f_y·A_s, x ≤ 0.5·h_0",
            "M_u = 0.75·f_c·b·x·(h_0 - x/2)",
            "V_u = 0.45·f_t·b·h_0",
            "B_s = 0.85·E_c·I_0, B = B_s·M_k/(M_q·(θ - 1) + M_k), θ = 2",
            "f_d = 5·M_k·l_0²/(48·B) ≤ l_0/200",
        ),
        assumptions=(
            "Uniform load on a simply supported panel, for the factor 5/48 of the deflection.",
            "Bars with a modulus of 200000 MPa in the transformed section, compression bars left out.",
            "Strengths of Table 3.2.2 for reinforced panels, made with a coefficient of variation of 0.10.",
        ),
        limitations=(
            "Not for concrete slabs. The factor 0.75 covers the brittle failure and the bond of the bars in aerated concrete.",
            "The bond of smooth bars comes from welded cross bars. Their number follows the product standard and is not checked.",
            "Bearing length, fixings and the earthquake check of outer walls are separate (5.4.6 to 5.4.8).",
            "Old panels can have lost strength through damp and corrosion. This is a check of new panels.",
        ),
        sources=(
            jgj17(
                "5.4.1 to 5.4.5, 3.2.2, 3.2.3", "Resistance, stiffness and limits; Tables 3.2.2-1, 3.2.2-2 and 3.2.3."
            ),
        ),
        related=(
            "mechanical/J-1009",
            "mechanical/J-2303",
        ),
        formula=_formula,
    )
)
