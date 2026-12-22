"""mechanical/L-8103 — minimum seismic shear coefficient λ, GB 55002-2021 4.2.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .l8003_gb_seismic_alpha_max import ACCELERATIONS

CALC_ID = "mechanical/L-8103"

BASE = dict(zip(ACCELERATIONS, (0.008, 0.016, 0.024, 0.032, 0.048, 0.064), strict=True))
WEAK_STOREY = 1.15

GB_55002 = Source(
    title="GB 55002-2021, General code for seismic precaution of buildings and municipal engineering",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="4.2.3, expressions (4.2.3-1) and (4.2.3-2), Table 4.2.3",
    note="V_Eki ≥ λ ΣG_j; λ0 = 0.008, 0.016, 0.024, 0.032, 0.048, 0.064 for intensity 6, 7, 7 (0.15g), 8, "
    "8 (0.30g), 9; λ = λ0 for torsionally irregular structures or T1 < 3.5 s, 0.75λ0 for T1 > 5 s and "
    "(9.5 − T1)/6 λ0 between; ×1.15 for the weak storey of a vertically irregular structure. Read from a "
    "public full-text copy with commentary (yuanlin8.com building code library).",
)


def _formula(v, ctx):
    t1 = v["fundamental_period"]
    lam0 = BASE[v["design_acceleration"]]
    if v["torsionally_irregular"] == "yes" or t1 < 3.5:
        factor = 1.0
    elif t1 > 5.0:
        factor = 0.75
    else:
        factor = (9.5 - t1) / 6.0
    lam = lam0 * factor
    if v["weak_storey"] == "yes":
        lam *= WEAK_STOREY
    out = {"minimum_shear_coefficient": lam, "base_coefficient": lam0, "period_factor": factor}
    if v["gravity_above"] is not None:
        required = lam * v["gravity_above"]
        out["minimum_storey_shear"] = required
        if v["storey_shear"] is not None:
            ratio = v["storey_shear"] / v["gravity_above"]
            out["shear_coefficient"] = ratio
            out["shear_adjustment_factor"] = max(1.0, required / v["storey_shear"]) if v["storey_shear"] > 0 else 0.0
            if v["storey_shear"] < required:
                ctx.warn(
                    "below_minimum_shear",
                    f"The storey shear coefficient {ratio:.4g} is below λ = {lam:.4g}; GB 55002 4.2.3 requires "
                    "the shears of all storeys to be raised (and the layout reviewed if the gap is large).",
                )
    elif v["storey_shear"] is not None:
        ctx.warn("gravity_needed", "Give gravity_above as well to check the storey shear.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Minimum seismic shear coefficient λ (GB 55002)",
        version="1.0.0",
        summary=(
            "Minimum seismic shear coefficient λ (shear-to-weight ratio) for the frequent earthquake by "
            "GB 55002-2021 4.2.3: the base value λ0 of the intensity, reduced for fundamental periods above "
            "3.5 s unless the structure is torsionally irregular, ×1.15 for a weak storey. With the storey "
            "shear and the gravity load above it, the shear is checked and the factor needed to raise it is "
            "returned."
        ),
        keywords=(
            "GB 55002",
            "GB 50011",
            "minimum seismic shear",
            "shear weight ratio",
            "minimum shear coefficient",
            "base shear check",
            "剪重比",
            "最小地震剪力系数",
            "楼层最小地震剪力",
            "地震剪力调整",
            "抗震",
        ),
        inputs=(
            Param(
                "design_acceleration",
                "Design basic seismic acceleration: 0.05g (6), 0.10g (7), 0.15g (7), 0.20g (8), 0.30g (8), 0.40g (9).",
                kind="choice",
                choices=ACCELERATIONS,
            ),
            Param(
                "fundamental_period",
                "Fundamental period in the direction considered.",
                unit="s",
                symbol="T_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "torsionally_irregular",
                "Whether the structure is torsionally irregular (then λ0 applies at any period).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a regular structure is the ordinary case",
            ),
            Param(
                "weak_storey",
                "Whether the storey is the weak storey of a vertically irregular structure (×1.15).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an ordinary storey",
            ),
            Param(
                "gravity_above",
                "Gravity load representative value of the storey and all above (total for the base).",
                unit="kN",
                symbol="ΣG_j",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "storey_shear",
                "Horizontal seismic shear of the storey from the analysis.",
                unit="kN",
                symbol="V_Ek",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("minimum_shear_coefficient", "Minimum seismic shear coefficient.", "1", "λ"),
            Output("minimum_storey_shear", "Least storey shear λ ΣG_j.", "kN", "V_min"),
            Output("shear_coefficient", "Storey shear over the gravity load above.", "1", "V_Ek/ΣG_j"),
            Output(
                "shear_adjustment_factor", "Factor to raise the storey shear to the minimum (1 if met).", "1", "k_V"
            ),  # fmt: skip
            Output("base_coefficient", "Base value λ0 of Table 4.2.3.", "1", "λ_0", intermediate=True),
            Output("period_factor", "Period factor on λ0.", "1", "k_T", intermediate=True),
        ),
        formulas=(
            "V_Ek,i ≥ λ Σ G_j",
            "λ_0 = 0.008, 0.016, 0.024, 0.032, 0.048, 0.064 (0.05g to 0.40g)",
            "λ = λ_0 (T_1 < 3.5 s or torsionally irregular); (9.5 − T_1)/6 · λ_0 (3.5 to 5 s); 0.75 λ_0 (T_1 > 5 s)",
            "λ × 1.15 for the weak storey of a vertically irregular structure",
        ),
        assumptions=("Frequent (minor) earthquake, building structure.",),
        limitations=(
            "Municipal works check the base shear only (4.2.3-2) with the same λ.",
            "When the base shear falls well short, the code asks for the layout to be reviewed rather than for "
            "scaling alone; that judgement is the designer's.",
        ),
        sources=(GB_55002,),
        related=("mechanical/L-8101", "mechanical/L-8006", "mechanical/L-8003"),
        formula=_formula,
    )
)
