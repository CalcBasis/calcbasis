"""mechanical/L-5108 — drift at projections and obstructions, EN 1991-1-3 6.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_snow import SNOW_DENSITY_DRIFT, en1991_1_3

CALC_ID = "mechanical/L-5108"


def _formula(v, ctx):
    h, sk = v["obstruction_height"], v["ground_snow_load"]
    raw = SNOW_DENSITY_DRIFT * h / sk
    m2 = min(max(raw, 0.8), 2.0)
    ls = min(max(2.0 * h, 5.0), 15.0)
    if raw != m2:
        ctx.warn("limited", f"γh/sk = {raw:.3f} limited to 0.8 ≤ μ2 ≤ 2.0 (6.2).")
    load = m2 * v["exposure_coefficient"] * v["thermal_coefficient"] * sk
    return {"mu2": m2, "mu1": 0.8, "drift_length": ls, "peak_load": load}


register(
    Calculation(
        id=CALC_ID,
        name="Snow drift at roof projections and obstructions (EN 1991-1-3)",
        version="1.0.0",
        summary=(
            "Drift against parapets, plant and other obstructions on quasi-horizontal roofs: μ1 = 0.8, μ2 = γh/sk "
            "within 0.8 to 2.0 (γ = 2 kN/m³) and drift length ls = 2h within 5 to 15 m (EN 1991-1-3 6.2)."
        ),
        keywords=(
            "EN 1991-1-3",
            "parapet drift",
            "obstruction",
            "projection",
            "欧标女儿墙积雪",
            "突出物",
            "障碍物堆雪",
        ),  # fmt: skip
        inputs=(
            Param(
                "obstruction_height",
                "Height of the obstruction above the roof.",
                unit="m",
                symbol="h",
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
            Output("mu2", "Peak drift coefficient against the obstruction.", "1", "μ_2"),
            Output("peak_load", "Peak drift load.", "kN/m^2", "s_2"),
            Output("drift_length", "Drift length on each side.", "m", "l_s"),
            Output("mu1", "Coefficient away from the drift.", "1", "μ_1", intermediate=True),
        ),
        formulas=("μ_1 = 0.8, μ_2 = γh/s_k, 0.8 ≤ μ_2 ≤ 2.0, γ = 2 kN/m³", "l_s = 2h, 5 ≤ l_s ≤ 15 m"),
        assumptions=("Quasi-horizontal roof; drift falls linearly from μ2 to μ1 over ls (Figure 6.1).",),
        limitations=("Annex B exceptional drifts are separate.",),
        sources=(
            en1991_1_3(
                "6.2(2), expressions (6.1) to (6.3), Figure 6.1",
                "μ1 = 0.8, μ2 = γh/sk with 0.8 ≤ μ2 ≤ 2.0, γ = 2 kN/m³; ls = 2h with 5 ≤ ls ≤ 15 m.",
            ),
        ),
        related=("mechanical/L-5107",),
        formula=_formula,
    )
)
