"""mechanical/L-5104 — snow shape coefficients for monopitch and pitched roofs, EN 1991-1-3 5.3.2 and 5.3.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_snow import en1991_1_3, mu1

CALC_ID = "mechanical/L-5104"


def _formula(v, ctx):
    a1 = v["slope_1"]
    m1 = mu1(a1)
    if v["sliding_prevented"] == "yes":
        m1 = max(m1, 0.8)
        ctx.warn("not_below_0_8", "Snow fences, obstructions or a parapet: μ1 not below 0.8 (5.3.2(2)).")
    out = {"mu1_slope_1": m1}
    if v["roof"] == "pitched":
        a2 = v["slope_2"] if v["slope_2"] is not None else a1
        m2 = mu1(a2)
        if v["sliding_prevented"] == "yes":
            m2 = max(m2, 0.8)
        out.update({"mu1_slope_2": m2, "case_ii_slope_1": 0.5 * m1, "case_iii_slope_2": 0.5 * m2})
    sk = v["ground_snow_load"]
    if sk is not None:
        f = v["exposure_coefficient"] * v["thermal_coefficient"] * sk
        out["roof_load_slope_1"] = m1 * f
        if "mu1_slope_2" in out:
            out["roof_load_slope_2"] = out["mu1_slope_2"] * f
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Snow shape coefficients, monopitch and pitched roofs (EN 1991-1-3)",
        version="1.0.0",
        summary=(
            "Shape coefficient μ1 of EN 1991-1-3 Table 5.2 (0.8 up to 30°, 0.8(60 − α)/30 to 60°, 0 beyond; not "
            "below 0.8 where sliding is prevented) for monopitch roofs and for each slope of a pitched roof, with "
            "the drifted cases (ii) and (iii) of Figure 5.3 at 0.5 μ1 on one side."
        ),
        keywords=(
            "EN 1991-1-3",
            "snow shape coefficient",
            "mu1",
            "pitched roof",
            "欧标积雪形状系数",
            "单坡屋面",
            "双坡屋面",
        ),  # fmt: skip
        inputs=(
            Param("roof", "monopitch or pitched.", kind="choice", choices=("monopitch", "pitched")),
            Param("slope_1", "Pitch of the (first) slope.", unit="deg", symbol="α_1", hard_min=0.0, hard_max=90.0),
            Param(
                "slope_2",
                "Pitch of the second slope (pitched roofs; same as α1 if omitted).",
                unit="deg",
                symbol="α_2",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),  # fmt: skip
            Param(
                "sliding_prevented",
                "Snow fences, obstructions or an edge parapet stop sliding.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Snow free to slide off.",
            ),  # fmt: skip
            Param(
                "ground_snow_load",
                "Ground snow load, to give roof loads.",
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
            Output("mu1_slope_1", "μ1 for slope 1 (case (i)).", "1", "μ_1(α_1)"),
            Output("mu1_slope_2", "μ1 for slope 2 (case (i)).", "1", "μ_1(α_2)"),
            Output("case_ii_slope_1", "Slope 1 in drifted case (ii).", "1", "0.5 μ_1(α_1)"),
            Output("case_iii_slope_2", "Slope 2 in drifted case (iii).", "1", "0.5 μ_1(α_2)"),
            Output("roof_load_slope_1", "Undrifted load on slope 1.", "kN/m^2", "s_1"),
            Output("roof_load_slope_2", "Undrifted load on slope 2.", "kN/m^2", "s_2"),
        ),
        formulas=(
            "μ_1 = 0.8 (α ≤ 30°), 0.8(60 − α)/30 (30° < α < 60°), 0 (α ≥ 60°)",
            "case (ii): 0.5μ_1(α_1) | μ_1(α_2); case (iii): μ_1(α_1) | 0.5μ_1(α_2); s = μ_1 C_e C_t s_k",
        ),  # fmt: skip
        assumptions=("Monopitch roofs use one uniform μ1 for undrifted and drifted cases (5.3.2(3)).",),
        limitations=("Alternative National Annex drift arrangements are not covered.",),
        sources=(
            en1991_1_3(
                "5.3.2, 5.3.3, Table 5.2, Figures 5.1 to 5.3",
                "μ1 0.8 for 0 ≤ α ≤ 30°, 0.8(60 − α)/30 for 30° < α < 60°, 0 for α ≥ 60°; not below 0.8 "
                "with snow fences, obstructions or a parapet; pitched roof cases (i) μ1|μ1, (ii) 0.5μ1|μ1, "
                "(iii) μ1|0.5μ1.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-5102", "mechanical/L-5105"),
        formula=_formula,
    )
)
