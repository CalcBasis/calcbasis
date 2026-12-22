"""mechanical/L-6211 — out-of-plane anchorage of concrete and masonry walls, ASCE 7-02 9.5.2.6."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6211"


def _formula(v, ctx):
    warn_edition(ctx)
    sds, i, category = v["s_ds"], v["importance_factor"], v["design_category"]
    w = v["wall_weight"] * v["tributary_height"]  # kN per m of wall
    line = max(max(0.133 * sds, 0.05) * w, 4.09)
    out = {"wall_line_weight": w}
    if category != "A":
        line = max(line, 0.4 * sds * i * w, 0.1 * w, 5.84 * sds * i)
        out["wall_pressure"] = max(0.4 * sds * i, 0.1) * v["wall_weight"]
    if category in ("C", "D", "E", "F"):
        if v["diaphragm"] == "flexible":
            line = max(line, 0.8 * sds * i * w)
        else:
            ip = v["component_importance"]
            raw = 0.4 * sds * w / (2.5 / ip) * (1.0 + 2.0 * v["height_ratio"])
            line = max(line, min(max(raw, 0.3 * sds * ip * w), 1.6 * sds * ip * w))
    out["force_per_length"] = line
    out["anchor_force"] = line * v["anchor_spacing"] / 1000.0
    if category in ("C", "D", "E", "F"):
        out["steel_element_force"] = 1.4 * out["anchor_force"]
    if v["anchor_spacing"] > 1219.0 * (1.0 + 1e-9):
        ctx.warn("wall_bending", "Anchor spacing above 1219 mm: design the wall for bending between the anchors.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic anchorage of concrete and masonry walls to floors (ASCE 7-02)",
        version="1.0.0",
        summary="Out-of-plane anchorage force of a concrete or masonry wall to a floor or roof to ASCE 7-02, per metre and per anchor, by design category and for rigid or flexible diaphragms.",
        keywords=(
            "ASCE 7-02",
            "wall anchorage force",
            "out-of-plane wall anchorage",
            "concrete wall anchorage",
            "masonry wall anchorage",
            "flexible diaphragm",
            "0.8 SDS I Wp",
            "280 lb/ft",
            "美标地震",
            "墙体锚固力",
            "平面外地震力",
        ),
        inputs=(
            Param(
                "wall_weight",
                "Weight of the wall per area.",
                unit="kPa",
                symbol="g_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tributary_height",
                "Height of wall that hangs on the anchor line.",
                unit="m",
                symbol="h_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "anchor_spacing",
                "Spacing of the anchors.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "s_ds",
                "Design spectral acceleration at short periods, in g (mechanical/L-6004).",
                symbol="S_DS",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "design_category",
                "Seismic design category (mechanical/L-6008).",
                kind="choice",
                choices=("A", "B", "C", "D", "E", "F"),
            ),
            Param(
                "importance_factor",
                "Occupancy importance factor (mechanical/L-6008).",
                symbol="I",
                default=1.0,
                default_reason="Seismic Use Group I.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "diaphragm",
                "Diaphragm that supports the wall; counts from category C.",
                kind="choice",
                choices=("rigid", "flexible"),
            ),
            Param(
                "height_ratio",
                "Height of the anchor over the roof height, for rigid diaphragms.",
                symbol="z/h",
                default=1.0,
                default_reason="Roof level, on the safe side.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "component_importance",
                "Component importance factor: 1.5 for life safety, hazardous content or continued operation of essential facilities, otherwise 1.0.",
                symbol="I_p",
                default=1.0,
                default_reason="Ordinary component.",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("anchor_force", "Design force of one anchor.", "kN", "F_a"),
            Output("force_per_length", "Anchorage force per metre of wall.", "kN/m", "f_a"),
            Output(
                "steel_element_force",
                "Force for steel parts of the anchorage other than anchor bolts and reinforcement.",
                "kN",
                "F_st",
            ),
            Output("wall_pressure", "Out-of-plane load on the wall itself.", "kPa", "q_w"),
            Output("wall_line_weight", "Tributary weight per metre of wall.", "kN/m", "w_w"),
        ),
        formulas=(
            "w_w = g_w h_t",
            "all: f_a ≥ max(0.133 S_DS, 0.05) w_w and ≥ 4.09 kN/m",
            "B and higher: f_a ≥ 0.4 S_DS I w_w, ≥ 0.1 w_w and ≥ 5.84 S_DS I kN/m",
            "C and higher: flexible diaphragm f_a ≥ 0.8 S_DS I w_w; rigid diaphragm f_a ≥ F_p with a_p = 1.0, R_p = 2.5",
            "F_a = f_a s, F_st = 1.4 F_a",
        ),
        assumptions=("The anchorage force is normal to the wall; the wall is loaded by its own weight only.",),
        limitations=(
            "Pilasters draw more force; the anchors, ties across the diaphragm and subdiaphragms need their own checks.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.5.2.6.1.1, 9.5.2.6.1.2, 9.5.2.6.2.8, 9.5.2.6.3.2, 9.6.1.3",
                "Anchorage of concrete and masonry walls by design category.",
            ),
        ),
        related=(
            "mechanical/L-6301",
            "mechanical/L-6208",
        ),
        formula=_formula,
    )
)
