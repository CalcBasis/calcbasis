"""mechanical/R-4303 — Shear strength of a frame column in an earthquake (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STIRRUP_STEEL,
    crushing,
    gb50010,
)
from ._column import (
    DEPTH_0,
    TIES,
    check_section,
    column_shear,
    slope_ratio,
)

CALC_ID = "mechanical/R-4303"


def _formula(v, ctx):
    check_section(v["effective_depth"], v["height"], CALC_ID)
    b, h0 = v["width"], v["effective_depth"]
    real = slope_ratio(v, h0, CALC_ID)
    slope = min(max(real, 1.0), 3.0)
    fc = CONCRETE[v["concrete"]][0]
    most = 0.20 if real > 2.0 and v["transfer"] == "no" else 0.15
    limit = most * crushing(v["concrete"]) * fc * b * h0
    result, weak = column_shear(v, slope, limit, True)
    result["section_factor"] = most
    if 0.85 * v["shear"] * 1000.0 > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small", "The section crushes before the ties yield. Make it larger or use stronger concrete."
        )
    elif weak:
        ctx.warn("too_few_ties", "The ties are not enough for this shear force.")
    if real <= 2.0:
        ctx.warn(
            "short_column", "A short column fails suddenly. Its ties must be dense over the whole height (R-4305)."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a frame column in an earthquake (GB/T 50010)",
        version="1.0.0",
        summary="Least section, shear strength and ties of a rectangular concrete frame column under a load combination with an earthquake, to GB/T 50010, 11.4.6 to 11.4.8.",
        keywords=(
            "seismic column shear",
            "short column",
            "ties",
            "shear compression ratio",
            "框架柱抗震受剪",
            "柱抗震受剪承载力",
            "剪压比",
            "短柱",
            "剪跨比",
            "柱箍筋",
            "GB 50010",
        ),
        inputs=(
            positive("shear", "Design shear force with the earthquake, from R-4302.", "kN", "V"),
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
            Param(
                "transfer",
                "yes: a column that carries a wall above (transfer column).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an ordinary frame column",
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
            Output("section_factor", "Factor of the section limit.", "1", "k_s"),
        ),
        formulas=(
            "V_u = min(V_c + V_s + V_N, V_max), η = V/V_u, γ_RE = 0.85",
            "V_c = 1.05/(λ + 1)·f_t·b·h_0/γ_RE, V_s = f_yv·A_sv/s·h_0/γ_RE, A_sv = n·π·d_v²/4",
            "compression: V_N = 0.056·N/γ_RE, N ≤ 0.3·f_c·b·h",
            "tension: V_N = −0.2·N/γ_RE, but V_u ≥ V_s and V_s ≥ 0.36·f_t·b·h_0/γ_RE",
            "λ = H_n/(2·h_0) or M/(V·h_0), 1 ≤ λ ≤ 3",
            "V_max = k_s·β_c·f_c·b·h_0/γ_RE, k_s = 0.20 for λ > 2, else 0.15; transfer columns 0.15",
            "s_max = A_sv/a_n, a_n = γ_RE·(V − V_c − V_N)/(f_yv·h_0)",
        ),
        assumptions=(
            "Repeated bending to both sides opens cracks both ways, so the concrete keeps only 60 % of its share.",
        ),
        limitations=(
            SCOPE,
            "One direction only. Shear in two directions at once follows 11.4.9 and 11.4.10.",
            "The shear force has to be raised first (R-4302).",
            "The dense ties at the ends follow R-4305 and R-4306.",
        ),
        sources=(
            gb50010("11.4.6 to 11.4.8", "Section limit and shear strength of columns in an earthquake."),
            gb50010("Table 11.1.6", "Factor for the strength in shear in an earthquake."),
        ),
        related=(
            "mechanical/R-4302",
            "mechanical/R-4305",
            "mechanical/R-4201",
        ),
        formula=_formula,
    )
)
