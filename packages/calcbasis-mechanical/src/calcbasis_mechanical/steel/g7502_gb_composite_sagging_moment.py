"""mechanical/G-7502 — GB 50017 plastic sagging moment capacity of a composite beam, full shear connection."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7502"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="14.2.1 item 1, expressions (14.2.1-1) to (14.2.1-4)",
    note="Sagging moment with full shear connection. Plastic neutral axis in the slab, A·f ≤ b_e·h_c1·f_c: "
    "x = A·f/(b_e·f_c) and M ≤ b_e·x·f_c·y, y being the distance between the resultant of the steel "
    "stresses and that of the concrete compression. Neutral axis in the steel beam, A·f > b_e·h_c1·f_c: "
    "A_c = 0.5·(A − b_e·h_c1·f_c/f) and M ≤ b_e·h_c1·f_c·y_1 + A_c·f·y_2, with y_1 from the centroid of the "
    "steel in tension to the centroid of the slab in compression and y_2 from the centroid of the steel "
    "in tension to that of the steel in compression. Concrete in tension and the haunch are neglected. "
    "Method cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 "
    "on 2026-12-19.",
)
DERIVED = Source(
    title="Section geometry of a three-plate I-section",
    publisher="CalcBasis",
    license_status="public_domain",
    note="The areas and centroids of the parts of the steel beam above and below a cut are worked out here "
    "from the plate dimensions; they are plain geometry, not taken from the standard.",
)


def plates(v) -> list[tuple[float, float]]:
    """(width, height) of the plates from the top of the steel beam down."""
    return [
        (v["top_flange_width"], v["top_flange_thickness"]),
        (v["web_thickness"], v["web_depth"]),
        (v["bottom_flange_width"], v["bottom_flange_thickness"]),
    ]


def total(parts) -> tuple[float, float]:
    """(area, first moment about the top edge) of the whole stack."""
    area = moment = top = 0.0
    for width, height in parts:
        area += width * height
        moment += width * height * (top + height / 2.0)
        top += height
    return area, moment


def cut(parts, target: float) -> tuple[float, float]:
    """(depth, first moment about the top edge) of the top region of the stack whose area is `target`."""
    moment = top = 0.0
    remaining = target
    for width, height in parts:
        if remaining <= width * height * (1.0 + 1e-12):
            depth = remaining / width
            return top + depth, moment + remaining * (top + depth / 2.0)
        moment += width * height * (top + height / 2.0)
        remaining -= width * height
        top += height
    return top, moment


def split(parts, compression_area: float) -> tuple[float, float, float]:
    """(depth of the cut, centroid depth of the top part, centroid depth of the rest), from the top edge."""
    area, moment = total(parts)
    depth, top_moment = cut(parts, compression_area)
    top_centroid = top_moment / compression_area if compression_area > 0.0 else 0.0
    return depth, top_centroid, (moment - top_moment) / (area - compression_area)


SECTION_INPUTS = (
    Param("top_flange_width", "Width of the top flange of the steel beam.", unit="mm", symbol="b_1", **_POS),
    Param("top_flange_thickness", "Thickness of the top flange.", unit="mm", symbol="t_1", **_POS),
    Param("web_depth", "Clear depth of the web between the flanges.", unit="mm", symbol="h_w", **_POS),
    Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
    Param("bottom_flange_width", "Width of the bottom flange.", unit="mm", symbol="b_2", **_POS),
    Param("bottom_flange_thickness", "Thickness of the bottom flange.", unit="mm", symbol="t_2", **_POS),
    Param("steel_strength", "Design strength of the steel.", unit="MPa", symbol="f", **_POS),
)
SLAB_INPUTS = (
    Param("effective_width", "Effective width of the concrete flange.", unit="mm", symbol="b_e", **_POS),
    Param("slab_thickness", "Thickness of the concrete flange.", unit="mm", symbol="h_c1", **_POS),
    Param(
        "haunch_depth",
        "Depth of the haunch or sheeting ribs between the slab and the steel beam.",
        unit="mm",
        symbol="h_c2",
        default=0.0,
        default_reason="A flat slab bears directly on the top flange.",
        hard_min=0.0,
    ),
    Param("concrete_strength", "Design compressive strength of the concrete.", unit="MPa", symbol="f_c", **_POS),
)


def sagging_capacity(parts, f: float, be: float, hc1: float, hc2: float, fc: float, slab_force: float | None = None):
    """Plastic sagging capacity in N·mm and its parts. `slab_force` below the full value gives partial connection."""
    area, moment = total(parts)
    steel_force = area * f
    full = min(steel_force, be * hc1 * fc)
    force = full if slab_force is None else slab_force
    x = force / (be * fc)
    compression_area = (steel_force - force) / (2.0 * f)
    out = {"steel_area": area, "compression_depth": x, "steel_compression_area": compression_area}
    offset = hc1 + hc2
    if compression_area <= area * 1e-12:
        y = offset + moment / area - x / 2.0
        out["lever_arm_1"] = y
        out["neutral_axis_depth"] = x
        out["moment"] = force * y
        return out
    depth, top_centroid, rest_centroid = split(parts, compression_area)
    y1 = offset + rest_centroid - x / 2.0
    y2 = rest_centroid - top_centroid
    out["lever_arm_1"] = y1
    out["lever_arm_2"] = y2
    out["neutral_axis_depth"] = offset + depth
    out["moment"] = force * y1 + compression_area * f * y2
    return out


def _formula(v, ctx):
    r = sagging_capacity(
        plates(v),
        v["steel_strength"],
        v["effective_width"],
        v["slab_thickness"],
        v["haunch_depth"],
        v["concrete_strength"],
    )
    out = {k: r[k] for k in r if k != "moment"}
    out["moment_capacity"] = r["moment"] * 1e-6
    if v["moment"] is not None:
        out["utilisation"] = v["moment"] / out["moment_capacity"]
        if out["utilisation"] > 1.0:
            ctx.warn("check_fails", "The moment exceeds the plastic capacity of the composite section.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Composite beam plastic sagging moment capacity, full shear connection (GB 50017)",
        version="1.0.0",
        summary=(
            "Plastic sagging moment capacity of a steel I-beam acting with a concrete flange per GB 50017 "
            "clause 14.2.1, with the plastic neutral axis in the slab, in the top flange or in the web, for "
            "full shear connection."
        ),
        keywords=(
            "GB 50017 composite beam moment capacity",
            "composite beam plastic neutral axis slab flange web",
            "steel concrete composite sagging bending resistance",
            "full shear connection plastic moment",
            "组合梁 正弯矩 受弯承载力",
            "完全抗剪连接组合梁",
            "塑性中和轴 混凝土翼板",
            "钢-混凝土组合梁 抗弯",
        ),
        inputs=(
            *SECTION_INPUTS,
            *SLAB_INPUTS,
            Param("moment", "Design sagging moment.", unit="kN*m", symbol="M", required=False, **_POS),
        ),
        outputs=(
            Output("moment_capacity", "Plastic sagging moment capacity.", "kN*m", "M_u"),
            Output("utilisation", "M divided by the capacity.", "1", "M/M_u"),
            Output("neutral_axis_depth", "Depth of the plastic neutral axis below the top of the slab.", "mm", "y_p"),
            Output("compression_depth", "Depth of the slab in compression.", "mm", "x"),
            Output("steel_compression_area", "Area of the steel beam in compression.", "mm**2", "A_c"),
            Output("lever_arm_1", "y, or y_1 when the neutral axis is in the steel.", "mm", "y_1", intermediate=True),
            Output("lever_arm_2", "y_2, when the neutral axis is in the steel.", "mm", "y_2", intermediate=True),
            Output("steel_area", "Area of the steel beam.", "mm**2", "A", intermediate=True),
        ),
        formulas=(
            "A·f ≤ b_e·h_c1·f_c: x = A·f/(b_e·f_c), M ≤ b_e·x·f_c·y",
            "A·f > b_e·h_c1·f_c: A_c = 0.5·(A − b_e·h_c1·f_c/f)",
            "M ≤ b_e·h_c1·f_c·y_1 + A_c·f·y_2",
        ),
        assumptions=(
            "Steel I-section of three plates; fillets are ignored.",
            "The steel beam and the slab reach their design strengths over their whole stressed areas.",
        ),
        limitations=(
            "The plates of the steel beam must meet the width-to-thickness limits for plastic design "
            "(clause 14.1.6 and chapter 10); they are not checked here.",
            "Full shear connection. Partial connection is G-7503 and hogging moment is G-7504.",
            "Vertical shear and its interaction with moment are separate checks (clause 14.2.3, 14.2.4).",
        ),
        sources=(GB_50017, DERIVED),
        related=("mechanical/G-7501", "mechanical/G-7503", "mechanical/G-7504", "mechanical/G-7506"),
        formula=_formula,
    )
)
