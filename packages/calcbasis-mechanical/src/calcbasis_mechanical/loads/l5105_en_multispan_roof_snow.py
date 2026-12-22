"""mechanical/L-5105 — snow shape coefficients for multi-span roofs, EN 1991-1-3 5.3.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_snow import en1991_1_3, mu1, mu2

CALC_ID = "mechanical/L-5105"


def _formula(v, ctx):
    a1, a2 = v["slope_1"], v["slope_2"]
    if a1 > 60.0 or a2 > 60.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: a valley side steeper than 60° needs special consideration.",
                        hint="5.3.4(4): guidance may be in the National Annex.")  # fmt: skip
    mean = (a1 + a2) / 2.0
    out = {"mu1_slope_1": mu1(a1), "mu1_slope_2": mu1(a2), "mean_slope": mean, "mu2_valley": mu2(mean)}
    if v["ground_snow_load"] is not None:
        out["valley_load"] = (
            out["mu2_valley"] * v["exposure_coefficient"] * v["thermal_coefficient"] * v["ground_snow_load"]
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Snow shape coefficients, multi-span roofs (EN 1991-1-3)",
        version="1.0.0",
        summary=(
            "Multi-span roof valley coefficient μ2 at the mean slope ᾱ = (α1 + α2)/2 (0.8 + 0.8ᾱ/30 up to 30°, "
            "1.6 to 60°) for the drifted case (ii) of Figure 5.4, with μ1 of the outer slopes for case (i)."
        ),
        keywords=(
            "EN 1991-1-3",
            "multi-span roof",
            "valley",
            "mu2",
            "欧标多跨屋面积雪",
            "天沟积雪",
            "形状系数",
        ),  # fmt: skip
        inputs=(
            Param(
                "slope_1",
                "Pitch of the slope on one side of the valley.",
                unit="deg",
                symbol="α_1",
                hard_min=0.0,
                hard_max=90.0,
            ),  # fmt: skip
            Param(
                "slope_2",
                "Pitch of the slope on the other side of the valley.",
                unit="deg",
                symbol="α_2",
                hard_min=0.0,
                hard_max=90.0,
            ),  # fmt: skip
            Param(
                "ground_snow_load",
                "Ground snow load, to give the valley load.",
                unit="kN/m^2",
                symbol="s_k",
                required=False,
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
            Output("mu2_valley", "Valley coefficient in drifted case (ii).", "1", "μ_2(ᾱ)"),
            Output("mu1_slope_1", "Undrifted coefficient of slope 1.", "1", "μ_1(α_1)"),
            Output("mu1_slope_2", "Undrifted coefficient of slope 2.", "1", "μ_1(α_2)"),
            Output("valley_load", "Drifted load at the valley.", "kN/m^2", "s_2"),
            Output("mean_slope", "Mean valley slope.", "deg", "ᾱ", intermediate=True),
        ),
        formulas=(
            "ᾱ = (α_1 + α_2)/2; μ_2 = 0.8 + 0.8ᾱ/30 (ᾱ ≤ 30°), 1.6 (30° < ᾱ ≤ 60°)",
            "s_2 = μ_2 C_e C_t s_k",
        ),  # fmt: skip
        assumptions=("Case (ii) rises linearly from μ1 at the ridges to μ2 at the valley (Figure 5.4).",),
        limitations=("Annex B exceptional drifts are separate.",),
        sources=(
            en1991_1_3(
                "5.3.4, Table 5.2, Figure 5.4",
                "μ2 = 0.8 + 0.8α/30 for 0 ≤ α ≤ 30°, 1.6 for 30° < α < 60°, with α = (α1 + α2)/2 for "
                "the valley; sides steeper than 60° need special consideration.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-5104", "mechanical/L-5102"),
        formula=_formula,
    )
)
