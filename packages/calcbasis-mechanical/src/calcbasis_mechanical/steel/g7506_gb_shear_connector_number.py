"""mechanical/G-7506 — GB 50017 longitudinal shear and number of shear connectors in a shear span."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7506"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="14.3.4, expressions (14.3.4-1) and (14.3.4-2)",
    note="With flexible connectors the beam is divided into shear spans at the points of largest moment and "
    "at the supports. From the point of largest sagging moment to an end support V_s is the smaller of "
    "A·f and b_e·h_c1·f_c. From the point of largest sagging moment to an interior support (largest "
    "hogging moment) V_s = min(A·f, b_e·h_c1·f_c) + A_st·f_st. Full connection needs n_f = V_s/N_v "
    "connectors in the shear span, spread evenly; with partial connection not fewer than 50 % of n_f. "
    "Method cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 "
    "on 2026-12-19.",
)

SPANS = ("to_end_support", "to_interior_support")


def longitudinal_shear(steel_force: float, concrete_force: float, rebar_force: float) -> float:
    return min(steel_force, concrete_force) + rebar_force


def _formula(v, ctx):
    steel = v["steel_area"] * v["steel_strength"]
    concrete = v["effective_width"] * v["slab_thickness"] * v["concrete_strength"]
    rebar_given = [v[n] is not None for n in ("rebar_area", "rebar_strength")]
    rebar = 0.0
    if v["shear_span"] == "to_interior_support":
        if not all(rebar_given):
            raise CalcError(
                "invalid_value",
                "The slab reinforcement over the support is missing.",
                hint="Enter rebar_area and rebar_strength for a shear span that ends at an interior support.",
            )
        rebar = v["rebar_area"] * v["rebar_strength"]
    elif any(rebar_given):
        raise CalcError(
            "invalid_value",
            "Slab reinforcement counts only in a shear span that ends at an interior support.",
            hint="Leave rebar_area and rebar_strength out.",
        )
    shear = longitudinal_shear(steel, concrete, rebar)
    capacity = v["connector_strength"] * 1e3
    exact = shear / capacity
    full = math.ceil(exact - 1e-9)
    out = {
        "steel_force": steel * 1e-3,
        "concrete_force": concrete * 1e-3,
        "longitudinal_shear": shear * 1e-3,
        "exact_number": exact,
        "full_number": full,
        "least_number": math.ceil(0.5 * exact - 1e-9),
    }
    count = full
    if v["provided_number"] is not None:
        count = int(v["provided_number"])
        out["connection_degree"] = count / exact
        if out["connection_degree"] < 0.5 - 1e-9:
            ctx.warn("below_minimum_connection", "Fewer than 50 % of the connectors for full connection.")
        elif out["connection_degree"] < 1.0 - 1e-9:
            ctx.warn("partial_connection", "Partial shear connection: check the moment capacity by clause 14.2.2.")
    if v["span_length"] is not None:
        out["spacing"] = v["span_length"] / count
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Number of shear connectors in a shear span of a composite beam (GB 50017)",
        version="1.0.0",
        summary=(
            "Longitudinal shear between the steel beam and the concrete flange in one shear span and the "
            "number of connectors for full shear connection per GB 50017 clause 14.3.4, with the degree of "
            "connection of a given number and the even spacing."
        ),
        keywords=(
            "GB 50017 number of shear connectors",
            "composite beam longitudinal shear force shear span",
            "degree of shear connection minimum 50 percent",
            "stud spacing composite beam",
            "抗剪连接件数量",
            "组合梁 纵向剪力",
            "剪跨区段 栓钉个数",
            "部分抗剪连接 连接程度",
        ),
        inputs=(
            Param(
                "shear_span",
                "Shear span from the largest sagging moment to an end support, or to an interior support.",
                kind="choice",
                choices=SPANS,
            ),
            Param("steel_area", "Area of the steel beam.", unit="mm**2", symbol="A", **_POS),
            Param("steel_strength", "Design strength of the steel.", unit="MPa", symbol="f", **_POS),
            Param("effective_width", "Effective width of the concrete flange.", unit="mm", symbol="b_e", **_POS),
            Param("slab_thickness", "Thickness of the concrete flange.", unit="mm", symbol="h_c1", **_POS),
            Param(
                "concrete_strength",
                "Design compressive strength of the concrete.",
                unit="MPa",
                symbol="f_c",
                **_POS,
            ),
            Param("connector_strength", "Design shear strength of one connector.", unit="kN", symbol="N_v", **_POS),
            Param(
                "rebar_area",
                "Longitudinal slab reinforcement within the effective width over the interior support.",
                unit="mm**2",
                symbol="A_st",
                required=False,
                **_POS,
            ),
            Param(
                "rebar_strength",
                "Design tensile strength of the reinforcement.",
                unit="MPa",
                symbol="f_st",
                required=False,
                **_POS,
            ),
            Param(
                "provided_number",
                "Number of connectors provided in the shear span.",
                symbol="n_r",
                whole=True,
                required=False,
                hard_min=1,
            ),
            Param("span_length", "Length of the shear span.", unit="mm", symbol="l_s", required=False, **_POS),
        ),
        outputs=(
            Output("full_number", "Connectors for full shear connection, rounded up.", "1", "n_f"),
            Output("longitudinal_shear", "Longitudinal shear in the shear span.", "kN", "V_s"),
            Output("least_number", "Fewest connectors allowed (50 % of n_f), rounded up.", "1", "n_min"),
            Output("connection_degree", "Provided number divided by the exact number for full connection.", "1", "η"),
            Output("spacing", "Even spacing of the provided (or full) number over the shear span.", "mm", "p"),
            Output("steel_force", "A·f.", "kN", "A·f", intermediate=True),
            Output("concrete_force", "b_e·h_c1·f_c.", "kN", "N_cf", intermediate=True),
            Output("exact_number", "V_s/N_v before rounding.", "1", "V_s/N_v", intermediate=True),
        ),
        formulas=(
            "to an end support: V_s = min(A·f, b_e·h_c1·f_c)",
            "to an interior support: V_s = min(A·f, b_e·h_c1·f_c) + A_st·f_st",
            "n_f = V_s/N_v; partial connection: n_r ≥ 0.5·n_f",
        ),
        assumptions=(
            "Flexible connectors (headed studs or channels) spread evenly over the shear span.",
            "The spacing is the shear span length divided by the number of connectors.",
        ),
        limitations=(
            "Where a large point load acts within the shear span the connectors are shared in proportion to "
            "the areas of the shear diagram; that split is not done here.",
            "The largest and smallest spacings of clause 14.7 are not checked.",
            "Take N_v in a hogging region with its 0.9 factor (G-7507).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-7507", "mechanical/G-7501"),
        formula=_formula,
    )
)
