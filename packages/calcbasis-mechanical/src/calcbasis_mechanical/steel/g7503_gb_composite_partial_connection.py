"""mechanical/G-7503 — GB 50017 sagging moment capacity of a composite beam with partial shear connection."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g7502_gb_composite_sagging_moment import DERIVED, SECTION_INPUTS, SLAB_INPUTS, plates, sagging_capacity, total

CALC_ID = "mechanical/G-7503"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="14.2.2, expressions (14.2.2-1) to (14.2.2-3); 14.3.4",
    note="Sagging moment with partial shear connection: x = n_r·N_v/(b_e·f_c), A_c = (A·f − n_r·N_v)/(2f), "
    "M_u,r = n_r·N_v·y_1 + 0.5·(A·f − n_r·N_v)·y_2. n_r is the number of connectors between the section of "
    "largest sagging moment and the nearest point of zero moment, N_v the design shear strength of one "
    "connector; y_1 runs from the centroid of the steel in tension to the centroid of the slab in "
    "compression, y_2 from the centroid of the steel in tension to that of the steel in compression. The "
    "connectors provided are not fewer than 50 % of those for full connection. Method cited; text not "
    "reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)


def _formula(v, ctx):
    parts = plates(v)
    f, be, hc1, fc = v["steel_strength"], v["effective_width"], v["slab_thickness"], v["concrete_strength"]
    area, _ = total(parts)
    full = min(area * f, be * hc1 * fc)
    force = int(v["connector_number"]) * v["connector_strength"] * 1e3
    if force >= full * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            "The connectors carry the whole longitudinal shear: this is full shear connection.",
            hint="Use G-7502 for full connection.",
        )
    r = sagging_capacity(parts, f, be, hc1, v["haunch_depth"], fc, slab_force=force)
    out = {k: r[k] for k in r if k != "moment"}
    out["connector_force"] = force * 1e-3
    out["full_force"] = full * 1e-3
    out["connection_degree"] = force / full
    out["moment_capacity"] = r["moment"] * 1e-6
    if out["connection_degree"] < 0.5 - 1e-9:
        ctx.warn("below_minimum_connection", "Fewer than 50 % of the connectors for full connection.")
    if v["moment"] is not None:
        out["utilisation"] = v["moment"] / out["moment_capacity"]
        if out["utilisation"] > 1.0:
            ctx.warn("check_fails", "The moment exceeds the capacity with partial shear connection.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Composite beam sagging moment capacity with partial shear connection (GB 50017)",
        version="1.0.0",
        summary=(
            "Sagging moment capacity of a steel I-beam with a concrete flange when the connectors carry only "
            "part of the longitudinal shear, per GB 50017 clause 14.2.2, with the degree of connection."
        ),
        keywords=(
            "GB 50017 partial shear connection moment capacity",
            "composite beam partial interaction bending resistance",
            "reduced number of studs composite beam strength",
            "degree of shear connection moment",
            "部分抗剪连接组合梁",
            "部分抗剪连接 受弯承载力",
            "组合梁 连接件不足 抗弯",
            "抗剪连接程度",
        ),
        inputs=(
            *SECTION_INPUTS,
            *SLAB_INPUTS,
            Param(
                "connector_number",
                "Connectors between the section of largest moment and the nearest point of zero moment.",
                symbol="n_r",
                whole=True,
                hard_min=1,
            ),
            Param("connector_strength", "Design shear strength of one connector.", unit="kN", symbol="N_v", **_POS),
            Param("moment", "Design sagging moment.", unit="kN*m", symbol="M", required=False, **_POS),
        ),
        outputs=(
            Output("moment_capacity", "Sagging moment capacity with partial connection.", "kN*m", "M_u,r"),
            Output("utilisation", "M divided by the capacity.", "1", "M/M_u,r"),
            Output("connection_degree", "n_r·N_v divided by the force for full connection.", "1", "η"),
            Output("compression_depth", "Depth of the slab in compression.", "mm", "x"),
            Output("steel_compression_area", "Area of the steel beam in compression.", "mm**2", "A_c"),
            Output(
                "neutral_axis_depth", "Depth of the neutral axis of the steel beam below the slab top.", "mm", "y_p"
            ),
            Output("connector_force", "n_r·N_v.", "kN", "n_r·N_v", intermediate=True),
            Output("full_force", "min(A·f, b_e·h_c1·f_c).", "kN", "V_s", intermediate=True),
            Output("lever_arm_1", "y_1.", "mm", "y_1", intermediate=True),
            Output("lever_arm_2", "y_2.", "mm", "y_2", intermediate=True),
            Output("steel_area", "Area of the steel beam.", "mm**2", "A", intermediate=True),
        ),
        formulas=(
            "x = n_r·N_v/(b_e·f_c)",
            "A_c = (A·f − n_r·N_v)/(2f)",
            "M_u,r = n_r·N_v·y_1 + 0.5·(A·f − n_r·N_v)·y_2",
        ),
        assumptions=(
            "Flexible connectors that can redistribute the shear (headed studs or channels).",
            "Steel I-section of three plates; fillets are ignored.",
        ),
        limitations=(
            "The plates of the steel beam must meet the width-to-thickness limits for plastic design; they "
            "are not checked here.",
            "Below 50 % connection the standard does not count on composite action.",
            "Deflection with partial connection is larger; see clause 14.4.",
        ),
        sources=(GB_50017, DERIVED),
        related=("mechanical/G-7502", "mechanical/G-7506", "mechanical/G-7507"),
        formula=_formula,
    )
)
