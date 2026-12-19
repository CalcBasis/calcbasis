"""mechanical/G-7504 — GB 50017 hogging moment capacity of a composite beam."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g7502_gb_composite_sagging_moment import DERIVED, SECTION_INPUTS, cut, plates, total

CALC_ID = "mechanical/G-7504"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="14.2.1 item 2, expressions (14.2.1-5) to (14.2.1-7); 14.2.2",
    note="Hogging moment: M' ≤ M_s + A_st·f_st·(y_3 + y_4/2) with M_s = (S_1 + S_2)·f the plastic moment of "
    "the steel beam, S_1 and S_2 the first moments of the parts above and below its equal-area axis. The "
    "steel area in compression follows from f_st·A_st + f·(A − A_c) = f·A_c, and the boundary between "
    "tension and compression in the steel is the plastic neutral axis of the composite section. y_3 is the "
    "distance from the centroid of the bars to that axis; y_4 the distance between that axis and the "
    "equal-area axis of the steel beam: A_st·f_st/(2·t_w·f) when the composite axis is in the web, and the "
    "distance from the equal-area axis to the top of the web when it is in the flange. With partial "
    "connection A_st·f_st is replaced by the smaller of n_r·N_v and A_st·f_st. Method cited; text not "
    "reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)


STRESS_BLOCKS = Source(
    title="Plastic stress block equilibrium of the hogging section",
    publisher="CalcBasis",
    license_status="public_domain",
    note="The capacity is evaluated as the couple of the rectangular stress blocks of the standard's own "
    "model (bars and steel above the neutral axis in tension, steel below in compression). This is statics "
    "worked out here. It equals expression (14.2.1-5) when the composite neutral axis is in the web and is "
    "lower when that axis is in the top flange.",
)


def hogging_capacity(parts, f: float, bar_force: float, bar_height: float):
    """Hogging capacity in N·mm; `bar_height` is the height of the bar centroid above the top of the steel beam."""
    area, moment = total(parts)
    height = sum(h for _, h in parts)
    upward = parts[::-1]
    # equal-area axis of the steel beam, measured up from the bottom
    axis, lower = cut(upward, area / 2.0)
    _, bottom_moment = total(upward)
    plastic = (bottom_moment - 2.0 * lower) * f
    compression_area = (area * f + bar_force) / (2.0 * f)
    composite, compressed = cut(upward, compression_area)
    web_bottom = parts[2][1]
    web_top = web_bottom + parts[1][1]
    return {
        "steel_area": area,
        "depth": height,
        "equal_area_axis": axis,
        "plastic_moment": plastic,
        "compression_area": compression_area,
        "composite_axis": composite,
        "axis_in_web": web_bottom <= axis <= web_top,
        "composite_in_web": composite <= web_top * (1.0 + 1e-12),
        "y3": height - composite + bar_height,
        "y4": composite - axis,
        "simplified_y4": bar_force / (2.0 * parts[1][0] * f)
        if composite <= web_top * (1.0 + 1e-12)
        else web_top - axis,
        # couple of the stress blocks about the soffit: steel and bars in tension less steel in compression
        "moment": f * (bottom_moment - 2.0 * compressed) + bar_force * (height + bar_height),
    }


def _formula(v, ctx):
    parts = plates(v)
    f = v["steel_strength"]
    bar_force = v["rebar_area"] * v["rebar_strength"]
    given = [v[n] is not None for n in ("connector_number", "connector_strength")]
    out = {}
    if any(given):
        if not all(given):
            raise CalcError(
                "invalid_value",
                "Partial connection needs both the number and the strength of the connectors.",
                hint="Enter connector_number and connector_strength together, or neither.",
            )
        connector_force = int(v["connector_number"]) * v["connector_strength"] * 1e3
        out["connector_force"] = connector_force * 1e-3
        bar_force = min(bar_force, connector_force)
    area, _ = total(parts)
    if bar_force >= area * f:
        raise CalcError(
            "out_of_scope",
            "The bar force is not less than the strength of the whole steel beam.",
            hint="The expressions need the neutral axis inside the steel beam; reduce the reinforcement counted.",
        )
    r = hogging_capacity(parts, f, bar_force, v["rebar_height"])
    if not r["axis_in_web"]:
        raise CalcError(
            "out_of_scope",
            "The equal-area axis of the steel beam is not in its web.",
            hint="The expressions for y_4 assume the plastic neutral axis of the steel beam lies in the web.",
        )
    out.update(
        bar_force=bar_force * 1e-3,
        steel_plastic_moment=r["plastic_moment"] * 1e-6,
        steel_compression_area=r["compression_area"],
        neutral_axis_height=r["composite_axis"],
        bar_lever=r["y3"],
        axis_shift=r["y4"],
        moment_capacity=r["moment"] * 1e-6,
    )
    if not r["composite_in_web"]:
        out["simplified_capacity"] = (r["plastic_moment"] + bar_force * (r["y3"] + r["simplified_y4"] / 2.0)) * 1e-6
        ctx.warn(
            "neutral_axis_in_flange",
            "The composite neutral axis is in the top flange. The capacity is taken from the stress blocks; "
            "expression (14.2.1-5) with y_4 measured to the top of the web gives the higher simplified_capacity.",
        )
    if v["moment"] is not None:
        out["utilisation"] = v["moment"] / out["moment_capacity"]
        if out["utilisation"] > 1.0:
            ctx.warn("check_fails", "The moment exceeds the hogging capacity of the composite section.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Composite beam hogging moment capacity (GB 50017)",
        version="1.0.0",
        summary=(
            "Plastic hogging moment capacity of a steel I-beam with the longitudinal slab reinforcement in "
            "tension per GB 50017 clause 14.2.1, with the reduced bar force of partial shear connection "
            "(clause 14.2.2)."
        ),
        keywords=(
            "GB 50017 composite beam hogging moment capacity",
            "negative moment composite section reinforcement",
            "continuous composite beam support moment resistance",
            "plastic neutral axis steel web hogging",
            "组合梁 负弯矩 受弯承载力",
            "负弯矩区 纵向钢筋 组合梁",
            "连续组合梁 支座截面",
            "钢梁塑性中和轴",
        ),
        inputs=(
            *SECTION_INPUTS,
            Param(
                "rebar_area",
                "Longitudinal slab reinforcement within the effective width.",
                unit="mm**2",
                symbol="A_st",
                **_POS,
            ),
            Param("rebar_strength", "Design tensile strength of the reinforcement.", unit="MPa", symbol="f_st", **_POS),
            Param(
                "rebar_height",
                "Height of the centroid of the reinforcement above the top of the steel beam.",
                unit="mm",
                symbol="a_st",
                hard_min=0.0,
            ),
            Param(
                "connector_number",
                "Partial connection: connectors between the section of largest hogging moment and the "
                "nearest point of zero moment.",
                symbol="n_r",
                whole=True,
                required=False,
                hard_min=1,
            ),
            Param(
                "connector_strength",
                "Partial connection: design shear strength of one connector in the hogging region.",
                unit="kN",
                symbol="N_v",
                required=False,
                **_POS,
            ),
            Param("moment", "Design hogging moment.", unit="kN*m", symbol="M'", required=False, **_POS),
        ),
        outputs=(
            Output("moment_capacity", "Hogging moment capacity.", "kN*m", "M'_u"),
            Output("utilisation", "M' divided by the capacity.", "1", "M'/M'_u"),
            Output("steel_plastic_moment", "Plastic moment of the steel beam alone.", "kN*m", "M_s"),
            Output(
                "neutral_axis_height",
                "Height of the composite plastic neutral axis above the beam soffit.",
                "mm",
                "h_p",
            ),
            Output("steel_compression_area", "Area of the steel beam in compression.", "mm**2", "A_c"),
            Output("bar_force", "Force counted in the reinforcement.", "kN", "F_st", intermediate=True),
            Output("connector_force", "n_r·N_v.", "kN", "n_r·N_v", intermediate=True),
            Output("bar_lever", "y_3.", "mm", "y_3", intermediate=True),
            Output("axis_shift", "y_4, the distance between the two neutral axes.", "mm", "y_4", intermediate=True),
            Output(
                "simplified_capacity",
                "Neutral axis in the flange: value of (14.2.1-5) with y_4 taken to the top of the web.",
                "kN*m",
                "M'_s",
                intermediate=True,
            ),
        ),
        formulas=(
            "M' ≤ M_s + A_st·f_st·(y_3 + y_4/2)",
            "M_s = (S_1 + S_2)·f",
            "f_st·A_st + f·(A − A_c) = f·A_c",
            "y_4 = A_st·f_st/(2·t_w·f) with the composite axis in the web",
            "partial connection: A_st·f_st replaced by min(n_r·N_v, A_st·f_st)",
        ),
        assumptions=(
            "Steel I-section of three plates; fillets are ignored. Concrete in tension is neglected.",
            "The equal-area axis of the steel beam lies in its web.",
            "With the composite neutral axis in the web the stress blocks give exactly expression (14.2.1-5). "
            "With it in the top flange the stress block value is reported; it is lower than the expression "
            "with the simplified y_4.",
        ),
        limitations=(
            "The plates of the steel beam must meet the width-to-thickness limits for plastic design, and the "
            "compression flange near the support must be restrained; neither is checked here.",
            "Vertical shear and its interaction with moment are separate checks (clause 14.2.3, 14.2.4).",
        ),
        sources=(GB_50017, DERIVED, STRESS_BLOCKS),
        related=("mechanical/G-7502", "mechanical/G-7503", "mechanical/G-7501"),
        formula=_formula,
    )
)
