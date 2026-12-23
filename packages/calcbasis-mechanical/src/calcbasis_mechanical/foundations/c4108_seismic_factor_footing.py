"""mechanical/C-4108 — Seismic factor on the resistance of a footing (γ_RE)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import gb50010
from ._gb import gb50011, not_negative, positive

CALC_ID = "mechanical/C-4108"
SCOPE = "Follows GB/T 50010-2010 (2024) and GB 55002-2021."
_FACTORS = {"bending": 0.75, "shear": 0.85, "punching": 0.85, "local_pressure": 1.0}


def _formula(v, ctx):
    factor = 1.0 if v["vertical_only"] == "yes" else _FACTORS[v["check"]]
    still, quake, strength = v["static_effect"], v["seismic_effect"], v["resistance"]
    if still <= 0.0 and quake <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: at least one of the two effects must be above zero.",
            hint="Enter design values with their load factors.",
        )
    raised = strength / factor
    uses = 100.0 * still / strength, 100.0 * quake / raised
    use = max(uses)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The effect is {use:.4g} % of the resistance.")
    return {
        "utilization": use,
        "static_use": uses[0],
        "seismic_use": uses[1],
        "factor": factor,
        "seismic_resistance": raised,
        "needed_resistance": max(still, factor * quake),
        "earthquake_governs": 1.0 if uses[1] > uses[0] else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic factor on the resistance of a footing (γ_RE)",
        version="1.0.0",
        summary="Compares the case without and with earthquake for one check of a concrete footing and shows which governs, with the factor γ_RE of GB/T 50010.",
        keywords=(
            "基础设计是不是地震工况控制",
            "地震工况控制基础设计",
            "does the earthquake case govern",
            "seismic adjustment factor",
            "gamma RE",
            "footing design",
            "governing load case",
            "punching",
            "承载力抗震调整系数",
            "γRE",
            "基础抗震验算",
            "冲切",
            "受弯",
            "局部受压",
            "GB/T 50010",
        ),
        inputs=(
            Param(
                "check",
                "Check of the footing.",
                kind="choice",
                choices=("bending", "shear", "punching", "local_pressure"),
            ),
            not_negative(
                "static_effect",
                "Design effect without earthquake: moment or force. All three values share one unit.",
                "1",
                "S_d",
            ),
            not_negative("seismic_effect", "Design effect with the earthquake.", "1", "S_E"),
            positive("resistance", "Design resistance without earthquake, as from the usual formula.", "1", "R_d"),
            Param(
                "vertical_only",
                "yes when only the vertical earthquake is counted; the factor is then 1.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the horizontal earthquake is the usual case",
            ),
        ),
        outputs=(
            Output("utilization", "Highest use of the resistance.", "percent", "η"),
            Output("static_use", "Use without earthquake.", "percent", "η_1"),
            Output("seismic_use", "Use with earthquake.", "percent", "η_2"),
            Output("factor", "Seismic factor on the resistance.", "1", "γ_RE"),
            Output("seismic_resistance", "Resistance with earthquake.", "1", "R_E"),
            Output("needed_resistance", "Resistance that both cases need.", "1", "R_n"),
            Output("earthquake_governs", "1 when the earthquake governs, else 0.", "1", "G_e"),
        ),
        formulas=(
            "without earthquake: S_d ≤ R_d",
            "with earthquake: S_E ≤ R_d/γ_RE",
            "γ_RE = 0.75 bending, 0.85 shear and punching, 1.0 local pressure",
            "R_n = max(S_d, γ_RE·S_E)",
        ),
        assumptions=(
            "Bending uses the factor of beams, since a footing slab carries no axial force.",
            "The resistance does not change with the direction of the load.",
        ),
        limitations=(
            SCOPE,
            "Clause 5.4.2 of GB 50011 was replaced by GB 55002-2021, which keeps the rule.",
            "The soil has its own factor (C-2501). The factors for steel parts are in G-8511.",
        ),
        sources=(
            gb50010("11.1.6, Table 11.1.6", "Factors for bending, shear, punching and local pressure."),
            gb50011("5.4.2", "Check of members in an earthquake."),
        ),
        related=(
            "mechanical/C-2501",
            "mechanical/C-7007",
            "mechanical/C-4102",
            "mechanical/C-4104",
        ),
        formula=_formula,
    )
)
