"""mechanical/R-1307 — Fibre dosage and binder of fibre concrete (JGJ/T 221)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, positive
from ._mix import CUBE

CALC_ID = "mechanical/R-1307"
jgj221 = _read(
    "JGJ/T 221-2010, Technical specification for application of fiber reinforced concrete",
    _MOHURD,
    2010,
    _LIBRARY + "7899691d00.html",
)
# Tables 5.3.3 and 5.3.4: usual share of fibres in percent, None for no upper value
USES = {
    "steel": {
        "industrial_floor": (0.35, 1.00),
        "thin_roof_slab": (0.75, 1.50),
        "precast_pile": (0.50, None),
        "pile_cap": (0.50, 2.00),
        "bridge": (1.00, None),
        "road": (0.35, 1.00),
        "airfield": (1.00, 1.50),
        "port_yard": (0.50, 1.20),
        "hydraulic_high_stress": (1.00, None),
        "hydraulic_abrasion": (0.50, None),
        "sprayed": (0.35, 1.00),
    },
    "synthetic": {
        "slab_or_wall": (0.06, 0.20),
        "rigid_waterproof_roof": (0.10, 0.30),
        "pavement_cracks": (0.06, 0.20),
        "pavement_impact": (0.10, 0.30),
        "water_structure_cracks": (0.06, 0.20),
        "water_structure_abrasion": (0.10, 0.30),
        "sprayed": (0.06, 0.25),
    },
}


def _formula(v, ctx):
    kind, use = v["fibre_kind"], v["use"]
    if use not in USES[kind]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the code has no range for {kind} fibres in this use.",
            hint="Choose one of: " + ", ".join(USES[kind]) + ".",
        )
    low, high = USES[kind][use]
    share, grade = v["fibre_share"], v["cube_strength"]
    if grade < 60.0:
        scatter = v["scatter"]
        if scatter is None:
            scatter = 4.0 if grade <= 20.0 else (5.0 if grade < 50.0 else 6.0)
        target = grade + 1.645 * scatter
    else:
        target = 1.15 * grade
    if share < low * (1.0 - 1e-9) or (high is not None and share > high * (1.0 + 1e-9)):
        ctx.warn("share_outside", "The share of fibres is outside the usual range for this use.")
    result = {
        "target_strength": target,
        "fibre_mass": share / 100.0 * v["fibre_density"],
        "least_share": low,
        "least_fibre_mass": low / 100.0 * v["fibre_density"],
    }
    if high is not None:
        result["largest_share"] = high
    ratio = v["water_binder_ratio"]
    if ratio is not None:
        steel = kind == "steel"
        if ratio > (0.55 if steel else 0.60) * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the water-binder ratio is above those of Table 5.1.3.",
                hint="It ends at 0.55 for steel fibres and at 0.60 for synthetic fibres.",
            )
        if steel:
            least = 340.0 if ratio > 0.50 * (1.0 + 1e-9) else 360.0
        else:
            least = next(
                m for r, m in ((0.45, 340.0), (0.50, 320.0), (0.55, 300.0), (0.60, 280.0)) if ratio <= r * (1.0 + 1e-9)
            )
        if steel and use == "sprayed":
            least = 380.0
        result.update({"least_binder": least, "water_for_least_binder": ratio * least})
        if v["binder_mass"] is not None and v["binder_mass"] < least * (1.0 - 1e-9):
            ctx.warn("little_binder", "The binder is below the least mass of the code.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Fibre dosage and binder of fibre concrete (JGJ/T 221)",
        version="1.0.0",
        summary="Target strength, mass of steel or synthetic fibres, the usual range of the fibre share for the use, and the least binder for the water-binder ratio, to JGJ/T 221, chapter 5.",
        keywords=(
            "fibre concrete",
            "fiber dosage",
            "steel fibre",
            "synthetic fibre",
            "polypropylene fibre",
            "mix design",
            "volume fraction",
            "纤维混凝土",
            "纤维掺量",
            "体积率",
            "合成纤维",
            "聚丙烯纤维",
            "配制强度",
            "JGJ/T 221",
        ),
        inputs=(
            CUBE,
            Param("fibre_kind", "Kind of the fibres.", kind="choice", choices=("steel", "synthetic")),
            Param(
                "use",
                "Use of the concrete. The first eleven are for steel fibres, the rest for synthetic fibres; sprayed is for both.",
                kind="choice",
                choices=(
                    "industrial_floor",
                    "thin_roof_slab",
                    "precast_pile",
                    "pile_cap",
                    "bridge",
                    "road",
                    "airfield",
                    "port_yard",
                    "hydraulic_high_stress",
                    "hydraulic_abrasion",
                    "sprayed",
                    "slab_or_wall",
                    "rigid_waterproof_roof",
                    "pavement_cracks",
                    "pavement_impact",
                    "water_structure_cracks",
                    "water_structure_abrasion",
                ),
            ),
            Param(
                "fibre_share",
                "Fibres as a share of the volume.",
                unit="percent",
                symbol="ρ_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            positive(
                "fibre_density",
                "Density of the fibres: 7850 kg/m³ for steel, about 910 kg/m³ for polypropylene.",
                "kg/m**3",
                "γ_f",
            ),
            positive("water_binder_ratio", "Largest water-binder ratio of the mix.", "1", "k_w", False),
            positive("binder_mass", "Binder in a cubic metre, for the check.", "kg", "m_b", False),
            positive(
                "scatter",
                "Standard deviation of the strength. Left out: the value of Table 5.2.2.",
                "MPa",
                "σ_m",
                False,
            ),
        ),
        outputs=(
            Output("fibre_mass", "Fibres in a cubic metre.", "kg", "m_f"),
            Output("target_strength", "Smallest target strength of the mix.", "MPa", "f_cu0"),
            Output("least_share", "Lower end of the usual share.", "percent", "ρ_1"),
            Output(
                "largest_share", "Upper end of the usual share. Left out if the table gives none.", "percent", "ρ_2"
            ),
            Output("least_fibre_mass", "Fibres at the lower end.", "kg", "m_f1"),
            Output("least_binder", "Least binder. Only with water_binder_ratio.", "kg", "m_b1"),
            Output("water_for_least_binder", "Water that belongs to the least binder.", "kg", "m_w1"),
        ),
        formulas=(
            "m_f = ρ_f·γ_f·1 m³, m_f1 = ρ_1·γ_f·1 m³",
            "f_cu0 = f_cuk + 1.645·σ_m below C60, else 1.15·f_cuk",
            "σ_m = 4 MPa up to C20, 5 MPa from C25 to C45, 6 MPa for C50 and C55",
            "Steel fibres: m_b1 = 340 kg for k_w = 0.55, 360 kg for k_w ≤ 0.50, 380 kg if sprayed",
            "Synthetic fibres: m_b1 = 280, 300, 320, 340 kg for k_w = 0.60, 0.55, 0.50, 0.45",
            "m_w1 = k_w·m_b1",
        ),
        assumptions=(
            "All masses are for one cubic metre.",
            "Between two ratios of the table the larger binder is taken.",
        ),
        limitations=(
            "Follows JGJ/T 221-2010. No newer edition was found in December 2026; check before use.",
            "The mix without fibres follows JGJ 55 (mechanical/R-1301). Tests must confirm the final dosage (5.3.5).",
            "Steel fibres need a share of at least 0.35 %, or 0.25 % for shaped fibres of at least 1000 MPa.",
            "Coarse synthetic fibres for toughness may go above 0.5 %, up to 1.5 %.",
        ),
        sources=(
            jgj221("5.1.3", "Least binder."),
            jgj221("5.2.1 and 5.2.2", "Target strength."),
            jgj221("5.3.3 and 5.3.4", "Share of fibres."),
        ),
        related=(
            "mechanical/R-1012",
            "mechanical/R-1301",
        ),
        formula=_formula,
    )
)
