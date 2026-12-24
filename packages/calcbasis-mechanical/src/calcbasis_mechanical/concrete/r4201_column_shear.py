"""mechanical/R-4201 — Shear strength of a column with an axial force (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STIRRUP_STEEL,
    crushing,
    gb50010,
    web_factor,
)
from ._column import (
    DEPTH_0,
    TIES,
    check_section,
    column_shear,
    slope_ratio,
)

CALC_ID = "mechanical/R-4201"


def _formula(v, ctx):
    check_section(v["effective_depth"], v["height"], CALC_ID)
    b, h0 = v["width"], v["effective_depth"]
    if v["member"] == "column":
        slope = min(max(slope_ratio(v, h0, CALC_ID), 1.0), 3.0)
    elif v["member"] == "even_load":
        slope = 1.5
    else:
        if v["shear_span"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: member point_load needs shear_span.",
                hint="Distance from the point load to the support.",
            )
        slope = min(max(v["shear_span"] / h0, 1.5), 3.0)
    fc, ft, _ = CONCRETE[v["concrete"]]
    limit = web_factor(h0 / b) * crushing(v["concrete"]) * fc * b * h0
    result, weak = column_shear(v, slope, limit, False)
    if v["shear"] * 1000.0 > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small", "The section crushes before the ties yield. Make it larger or use stronger concrete."
        )
    elif weak:
        ctx.warn("too_few_ties", "The ties are not enough for this shear force.")
    if result["needed_steel"] == 0.0:
        ctx.warn("no_ties_by_strength", "The concrete alone is strong enough. The ties follow the rules of R-4005.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a column with an axial force (GB/T 50010)",
        version="1.0.0",
        summary="Shear strength and ties of a rectangular concrete column or tie with axial compression or tension, without an earthquake, to GB/T 50010, 6.3.11 to 6.3.14.",
        keywords=(
            "column shear",
            "ties",
            "axial compression",
            "axial tension",
            "shear span ratio",
            "偏心受压构件受剪",
            "柱斜截面承载力",
            "柱箍筋计算",
            "剪跨比",
            "偏心受拉受剪",
            "GB 50010",
        ),
        inputs=(
            positive("shear", "Design shear force.", "kN", "V"),
            not_negative("force", "Design axial force that acts with this shear force, without sign.", "kN", "N"),
            Param(
                "axial_kind",
                "compression or tension.",
                kind="choice",
                choices=("compression", "tension"),
                default="compression",
                default_reason="the usual column",
            ),
            positive("width", "Side of the section across the shear force.", "mm", "b"),
            positive("height", "Side of the section along the shear force.", "mm", "h"),
            DEPTH_0,
            CONCRETE_GRADE,
            Param(
                "member",
                "column: column of a frame. even_load: another member under an even load across it. point_load: another member under point loads.",
                kind="choice",
                choices=("column", "even_load", "point_load"),
                default="column",
                default_reason="the usual case",
            ),
            positive(
                "clear_height",
                "Clear height of the column. Gives λ if the moment changes its sign within the storey.",
                "m",
                "H_n",
                False,
            ),
            positive(
                "moment",
                "Moment that acts with this shear force. Gives λ in place of the clear height.",
                "kN*m",
                "M",
                False,
            ),
            positive(
                "shear_span", "Distance from the point load to the support, for member point_load.", "mm", "a", False
            ),
            STIRRUP_STEEL,
            *TIES,
        ),
        outputs=(
            Output("capacity", "Shear strength with the given ties, or with the largest spacing.", "kN", "V_u"),
            Output("utilization", "Shear force over strength.", "percent", "η"),
            Output(
                "largest_spacing",
                "Largest spacing that is strong enough. The rules for ties may ask for less.",
                "mm",
                "s_max",
            ),
            Output("needed_steel", "Ties that are needed per length.", "mm**2/m", "a_n"),
            Output("concrete_share", "Part of the concrete.", "kN", "V_c"),
            Output("tie_share", "Part of the ties.", "kN", "V_s"),
            Output("axial_share", "Part of the axial force, negative for tension.", "kN", "V_N"),
            Output("section_limit", "Largest shear force for this section.", "kN", "V_max"),
            Output("shear_span_ratio", "Shear span ratio that counts.", "1", "λ"),
            Output("axial_ratio", "Axial force ratio.", "1", "μ_N"),
        ),
        formulas=(
            "V_u = min(V_c + V_s + V_N, V_max), η = V/V_u",
            "V_c = 1.75/(λ + 1)·f_t·b·h_0, V_s = f_yv·A_sv/s·h_0, A_sv = n·π·d_v²/4",
            "compression: V_N = 0.07·N, N ≤ 0.3·f_c·b·h",
            "tension: V_N = −0.2·N, but V_u ≥ V_s and V_s ≥ 0.36·f_t·b·h_0",
            "column: λ = H_n/(2·h_0) or M/(V·h_0), 1 ≤ λ ≤ 3; even load: λ = 1.5; point loads: λ = a/h_0, 1.5 ≤ λ ≤ 3",
            "V_max = 0.25·β_c·f_c·b·h_0 for h_0/b ≤ 4, 0.20·β_c·f_c·b·h_0 for h_0/b ≥ 6, linear between",
            "s_max = A_sv/a_n, a_n = (V − V_c − V_N)/(f_yv·h_0)",
        ),
        assumptions=("Compression closes sloping cracks and helps, tension opens them.",),
        limitations=(
            SCOPE,
            "One direction only. Shear in two directions at once follows 6.3.16 to 6.3.19.",
            "Spacing and diameter of the ties also follow R-4005.",
            "With an earthquake use R-4303. Round columns are in C-6804.",
        ),
        sources=(gb50010("6.3.11 to 6.3.14, 6.3.1", "Section limit and shear strength with an axial force."),),
        related=(
            "mechanical/R-4303",
            "mechanical/R-4005",
            "mechanical/R-2102",
            "mechanical/C-6804",
        ),
        formula=_formula,
    )
)
