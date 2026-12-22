"""mechanical/L-5107 — drift against a taller construction work, EN 1991-1-3 5.3.6."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_snow import SNOW_DENSITY_DRIFT, en1991_1_3, mu1

CALC_ID = "mechanical/L-5107"


def _formula(v, ctx):
    h, b1, b2, sk = v["height_step"], v["upper_width"], v["lower_width"], v["ground_snow_load"]
    mw_raw = (b1 + b2) / (2.0 * h)
    mw = min(mw_raw, SNOW_DENSITY_DRIFT * h / sk)
    mw = min(max(mw, v["mu_w_min"]), v["mu_w_max"])
    ls = min(max(2.0 * h, 5.0), 15.0)
    alpha = v["upper_slope"]
    if alpha <= 15.0:
        ms = 0.0
    else:
        # 50 % of the largest snow load on the adjacent upper slope, spread as the triangle of Figure 5.7
        ms = 2.0 * 0.5 * mu1(alpha) * v["upper_slope_width"] / ls
        ctx.warn("sliding", "μs from 50 % of the upper slope load spread as a triangle over ls (Figure 5.7).")
    m2 = ms + mw
    out = {"mu_w": mw, "mu_s": ms, "mu2": m2, "mu1": 0.8, "drift_length": ls}
    if b2 < ls:
        out["mu_end"] = m2 - (m2 - 0.8) * b2 / ls
        ctx.warn("short_lower_roof", "b2 < ls: coefficient at the far end interpolated between μ2 and μ1.")
    out["peak_load"] = m2 * v["exposure_coefficient"] * v["thermal_coefficient"] * sk
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Snow drift at a taller adjacent roof (EN 1991-1-3)",
        version="1.0.0",
        summary=(
            "Drift on a lower flat roof against a taller one: μw = (b1 + b2)/2h ≤ γh/sk within 0.8 to 4, sliding "
            "μs (0 for α ≤ 15°, else 50 % of the upper slope load), μ2 = μs + μw over ls = 2h (5 to 15 m), and "
            "the end value when the lower roof is shorter than ls (EN 1991-1-3 5.3.6)."
        ),
        keywords=(
            "EN 1991-1-3",
            "snow drift",
            "abutting roof",
            "mu_w",
            "欧标高低屋面积雪",
            "堆雪",
            "雪漂移",
            "高低跨",
        ),  # fmt: skip
        inputs=(
            Param(
                "height_step",
                "Height of the taller part above the lower roof.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param("upper_width", "Width of the upper building, b1.", unit="m", symbol="b_1", hard_min=0.0),
            Param(
                "lower_width",
                "Width of the lower roof, b2.",
                unit="m",
                symbol="b_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "ground_snow_load",
                "Ground snow load.",
                unit="kN/m^2",
                symbol="s_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "upper_slope",
                "Pitch of the upper roof slope next to the step.",
                unit="deg",
                symbol="α",
                default=0.0,
                default_reason="Flat upper roof: no sliding.",
                hard_min=0.0,
                hard_max=90.0,
            ),  # fmt: skip
            Param(
                "upper_slope_width",
                "Plan width of that upper slope (for sliding).",
                unit="m",
                symbol="b_α",
                default=0.0,
                default_reason="Only used for α > 15°.",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "mu_w_min",
                "Lower value of μw.",
                unit="1",
                default=0.8,
                default_reason="5.3.6 note 1: recommended 0.8 ≤ μw ≤ 4.",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "mu_w_max",
                "Upper value of μw.",
                unit="1",
                default=4.0,
                default_reason="5.3.6 note 1: recommended 0.8 ≤ μw ≤ 4.",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "exposure_coefficient",
                "Ce.",
                unit="1",
                symbol="C_e",
                default=1.0,
                default_reason="5.2(7): Ce = 1.0 (normal topography).",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "thermal_coefficient",
                "Ct.",
                unit="1",
                symbol="C_t",
                default=1.0,
                default_reason="5.2(8): Ct = 1.0.",
                hard_min=0.0,
                hard_max=1.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("mu2", "Peak drift coefficient at the step.", "1", "μ_2"),
            Output("peak_load", "Peak drift load at the step.", "kN/m^2", "s_2"),
            Output("drift_length", "Drift length.", "m", "l_s"),
            Output("mu_w", "Wind drift coefficient.", "1", "μ_w"),
            Output("mu_s", "Sliding coefficient.", "1", "μ_s"),
            Output("mu_end", "Coefficient at the far end when b2 < ls.", "1", "μ_end"),
            Output("mu1", "Undrifted coefficient of the lower roof.", "1", "μ_1", intermediate=True),
        ),
        formulas=(
            "μ_w = (b_1 + b_2)/(2h) ≤ γh/s_k, 0.8 ≤ μ_w ≤ 4, γ = 2 kN/m³; l_s = 2h, 5 ≤ l_s ≤ 15 m",
            "μ_s = 0 (α ≤ 15°), μ_s = μ_1(α) b_α / l_s (α > 15°); μ_2 = μ_s + μ_w",
        ),
        assumptions=("Lower roof flat (μ1 = 0.8); sliding load shaped as the triangle of Figure 5.7.",),
        limitations=("Annex B exceptional drifts are separate.",),
        sources=(
            en1991_1_3(
                "5.3.6, expressions (5.6) to (5.9), Figure 5.7",
                "μ1 = 0.8; μ2 = μs + μw; μs = 0 for α ≤ 15°, otherwise from an additional load of 50 % of "
                "the largest total snow load on the adjacent upper slope; μw = (b1 + b2)/2h ≤ γh/sk, γ = 2 "
                "kN/m³, recommended 0.8 ≤ μw ≤ 4; ls = 2h, recommended 5 ≤ ls ≤ 15 m; if b2 < ls, "
                "interpolate between μ1 and μ2 at the end.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-5108", "mechanical/L-5102"),
        formula=_formula,
    )
)
