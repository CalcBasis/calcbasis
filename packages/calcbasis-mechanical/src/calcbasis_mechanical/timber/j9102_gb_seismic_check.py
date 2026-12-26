"""mechanical/J-9102 — earthquake check of a timber member or joint (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005

CALC_ID = "mechanical/J-9102"


_SEISMIC = {"column_beam": 0.80, "tension_shear": 0.85, "shear_wall": 0.85, "joint": 0.90}  # Table 4.2.10
_INCREASE = {"none": 1.0, "transfer": 1.15, "weak_storey": 1.15, "roof_joint": 1.2}


def _formula(v, ctx):
    factor = 1.0 if v["vertical_only"] == "yes" else _SEISMIC[v["part"]]
    raised = _INCREASE[v["increase"]] if v["increase_factor"] is None else v["increase_factor"]
    if raised < _INCREASE[v["increase"]] - 1e-9:
        ctx.warn("small_increase", "The factor on the effect is below the least one of the standard.")
    effect, resistance = raised * v["effect"], v["resistance"] / factor
    if effect > resistance * (1.0 + 1e-9):
        ctx.warn("overloaded", "The part is not strong enough in an earthquake.")
    return {
        "utilization": effect / resistance,
        "seismic_factor": factor,
        "effect_factor": raised,
        "design_effect": effect,
        "seismic_resistance": resistance,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Earthquake check of a timber member or joint (GB 50005)",
        version="1.0.0",
        summary="Resistance of a timber member, shear wall or joint in an earthquake with the seismic factor, and the increases for discontinuous walls, weak storeys and roof joints.",
        keywords=(
            "seismic adjustment factor",
            "earthquake",
            "seismic check",
            "木构件抗震调整系数",
            "γRE",
            "抗震验算",
            "增大系数",
            "GB 50005",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "part",
                "column_beam: column or beam. tension_shear: member in eccentric tension or in shear. shear_wall: wall with wood-based panels. joint: fastener or connector.",
                kind="choice",
                choices=("column_beam", "tension_shear", "shear_wall", "joint"),
            ),
            Param(
                "effect",
                "Design effect of the combination with earthquake, a force or a moment in any unit.",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "resistance",
                "Design resistance without earthquake, in the same unit.",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vertical_only",
                "yes: only the vertical earthquake acts, so the factor is 1.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="horizontal earthquake",
            ),
            Param(
                "increase",
                "transfer: beam, column or floor below a wall that stops. weak_storey: shear of a weak storey. roof_joint: joint between roof and wall of a light frame.",
                kind="choice",
                choices=("none", "transfer", "weak_storey", "roof_joint"),
                required=False,
                default="none",
                default_reason="a regular building",
            ),
            Param(
                "increase_factor",
                "Factor on the effect. Without it the least one of the standard.",
                symbol="k_a",
                required=False,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("seismic_factor", "Seismic adjustment factor.", "1", "γ_RE"),
            Output("effect_factor", "Factor on the effect.", "1", "k_a"),
            Output("design_effect", "Effect with its factor, in your unit.", "1", "S_d"),
            Output("seismic_resistance", "Resistance in an earthquake, in your unit.", "1", "R_E"),
        ),
        formulas=(
            "k_a·S ≤ R/γ_RE",
            "γ_RE = 0.80 (column, beam), 0.85 (tension, shear, wall), 0.90 (joint)",
            "γ_RE = 1 for the vertical earthquake alone",
            "k_a ≥ 1.15 (transfer, weak storey), 1.2 (roof joint)",
        ),
        assumptions=("The effect already holds the partial factors of the seismic combination.",),
        limitations=(
            GB_SCOPE,
            "A light frame that is irregular in plan needs the forces from twist as well (4.2.11).",
        ),
        sources=(
            gb50005("4.1.8, 4.2.10, 4.2.13, Table 4.2.10", "Equation 4.1.8, the seismic factors and the increases."),
        ),
        related=(
            "mechanical/J-9101",
            "mechanical/J-8004",
            "mechanical/J-6202",
            "mechanical/J-7004",
        ),
        formula=_formula,
    )
)
