"""mechanical/G-8211 — GB 50017 fatigue of crane girders with the underload equivalence factor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..welds.w606_gb50017_fatigue_parameters import CATEGORIES

CALC_ID = "mechanical/G-8211"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="16.2.4, expressions (16.2.4-1) and (16.2.4-2), Table 16.2.4; 16.2.1 item 3",
    note="Variable-amplitude fatigue of heavy-duty crane girders and of heavy- and medium-duty crane trusses "
    "may be checked with the largest stress range of the cycle: α_f·Δσ ≤ γ_t·[Δσ] at 2·10^6 cycles for "
    "normal stress and α_f·Δτ ≤ [Δτ] at 2·10^6 cycles for shear. Underload factor α_f: 1.0 for hard-hook "
    "cranes of classes A6 to A8, 0.8 for soft-hook cranes of classes A6 and A7, 0.5 for cranes of classes "
    "A4 and A5. Thickness factor γ_t: (25/t)^0.25 for transverse fillet and butt welds with t > 25 mm, "
    "(30/d)^0.25 for bolts in tension with d > 30 mm, otherwise 1.0. Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19. The category "
    "values at 2·10^6 cycles are those of mechanical/W-606.",
)

FACTORS = {"heavy_hard_hook": 1.0, "heavy_soft_hook": 0.8, "medium": 0.5}


def thickness_factor(plate_thickness: float | None, bolt_diameter: float | None) -> float:
    if plate_thickness is not None and plate_thickness > 25.0:
        return (25.0 / plate_thickness) ** 0.25
    if bolt_diameter is not None and bolt_diameter > 30.0:
        return (30.0 / bolt_diameter) ** 0.25
    return 1.0


def _formula(v, ctx):
    category = v["category"]
    shear = CATEGORIES[category][3] is None
    t, d = v["plate_thickness"], v["bolt_diameter"]
    if t is not None and d is not None:
        raise CalcError(
            "invalid_value",
            "Both a plate thickness and a bolt diameter were given.",
            hint="Enter plate_thickness for a transverse weld or bolt_diameter for a bolt in tension, not both.",
        )
    if shear and (t is not None or d is not None):
        raise CalcError(
            "out_of_scope",
            f"The thickness factor does not apply to the shear category {category}.",
            hint="Leave plate_thickness and bolt_diameter out for categories J1 to J3.",
        )
    gamma = thickness_factor(t, d)
    factor = FACTORS[v["crane"]]
    allowable = gamma * CATEGORIES[category][2]
    equivalent = factor * v["stress_range"]
    out = {
        "underload_factor": factor,
        "thickness_factor": gamma,
        "equivalent_range": equivalent,
        "allowable_range": allowable,
        "utilisation": equivalent / allowable,
    }
    if out["utilisation"] > 1.0:
        ctx.warn("check_fails", "The equivalent stress range exceeds the allowable range at 2·10^6 cycles.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane girder fatigue with the underload factor (GB 50017)",
        version="1.0.0",
        summary=(
            "Fatigue check of a crane girder or crane truss per GB 50017 clause 16.2.4: the largest stress "
            "range of the cycle times the underload equivalence factor α_f against the allowable range of "
            "the detail category at 2·10^6 cycles, with the thickness factor for normal stress."
        ),
        keywords=(
            "GB 50017 crane girder fatigue",
            "underload equivalence factor alpha f",
            "crane runway beam fatigue stress range 2 million cycles",
            "heavy duty crane girder fatigue check",
            "吊车梁疲劳",
            "欠载效应等效系数 αf",
            "重级工作制吊车梁 疲劳验算",
            "吊车桁架 变幅疲劳",
        ),
        inputs=(
            Param(
                "crane",
                "Crane: heavy duty hard hook (A6 to A8), heavy duty soft hook (A6, A7), or medium duty (A4, A5).",
                kind="choice",
                choices=tuple(FACTORS),
            ),
            Param(
                "category",
                "Detail category of Annex K: Z1 to Z14 for normal stress, J1 to J3 for shear.",
                kind="choice",
                choices=tuple(CATEGORIES),
            ),
            Param(
                "stress_range",
                "Largest stress range of the cycle at the detail, from characteristic crane loads.",
                unit="MPa",
                symbol="Δσ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_thickness",
                "Plate thickness at a transverse fillet or butt weld.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_diameter",
                "Nominal diameter of a bolt in tension.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
        ),
        outputs=(
            Output("utilisation", "Equivalent range divided by the allowable range.", "1", "η"),
            Output("equivalent_range", "α_f times the largest stress range.", "MPa", "α_f·Δσ"),
            Output("allowable_range", "γ_t times the allowable range at 2·10^6 cycles.", "MPa", "γ_t·[Δσ]"),
            Output("underload_factor", "Underload equivalence factor.", "1", "α_f"),
            Output("thickness_factor", "Thickness or diameter factor.", "1", "γ_t"),
        ),
        formulas=(
            "α_f·Δσ ≤ γ_t·[Δσ] at 2·10^6 cycles",
            "α_f·Δτ ≤ [Δτ] at 2·10^6 cycles",
            "α_f = 1.0 (heavy, hard hook), 0.8 (heavy, soft hook), 0.5 (medium)",
            "γ_t = (25/t)^0.25 for t > 25 mm; (30/d)^0.25 for d > 30 mm; otherwise 1.0",
        ),
        assumptions=(
            "The stress range is the largest of the cycle, worked out elastically with characteristic loads "
            "and without the dynamic factor.",
            "For a welded detail the range is σ_max − σ_min; for a non-welded one σ_max − 0.7·σ_min.",
        ),
        limitations=(
            "The stress range itself is an input; it is not derived from wheel loads here.",
            "Medium-duty cranes are covered for crane trusses; the standard does not ask for this check on "
            "medium-duty crane girders.",
            "Not for surfaces above 150 °C, sea water corrosion, stress-relieved welds or low-cycle fatigue.",
        ),
        sources=(GB_50017,),
        related=("mechanical/W-606", "mechanical/W-602", "mechanical/G-8205"),
        formula=_formula,
    )
)
