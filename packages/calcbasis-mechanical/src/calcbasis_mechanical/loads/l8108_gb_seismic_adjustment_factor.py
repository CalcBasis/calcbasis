"""mechanical/L-8108 — seismic adjustment factor for resistance γRE, GB 55002-2021 Table 4.3.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_seismic_sources import gb55002

CALC_ID = "mechanical/L-8108"

GAMMA_RE = {
    "steel_strength": 0.75,
    "steel_column_brace_stability": 0.80,
    "masonry_wall_confined_shear": 0.90,
    "masonry_wall_other_shear": 1.00,
    "masonry_composite_wall": 0.90,
    "masonry_reinforced_block_wall": 0.85,
    "masonry_self_bearing_wall_shear": 0.75,
    "concrete_beam_bending": 0.75,
    "concrete_column_low_axial": 0.75,
    "concrete_column_high_axial": 0.80,
    "concrete_wall_eccentric_compression": 0.85,
    "concrete_member_shear_tension": 0.85,
    "timber_bending_tension_shear": 0.90,
    "timber_compression": 0.90,
    "timber_shear_wall": 0.80,
    "timber_connection": 0.85,
}
VERTICAL_DOMINANT = 1.0

SOURCE = gb55002(
    "4.3.1, expression (4.3.1), Table 4.3.1",
    "S ≤ R/γRE; γRE: steel members, bolts and welds in strength 0.75, columns and braces in stability 0.80; "
    "masonry walls in shear 0.90 (confined at both ends), 1.00 (others), composite walls 0.90, reinforced block "
    "walls 0.85, self-bearing walls 0.75; concrete and composite beams in bending 0.75, columns with axial "
    "load ratio below 0.15 0.75, otherwise 0.80, walls in eccentric compression 0.85, all members in shear and "
    "eccentric tension 0.85; timber 0.90, 0.90, 0.80 (shear walls), 0.85 (connections); 1.0 where vertical "
    "seismic action dominates.",
)


def _formula(v, ctx):
    member = v["member"]
    if v["vertical_dominant"] == "yes":
        g = VERTICAL_DOMINANT
    else:
        g = GAMMA_RE[member]
    if member.startswith("concrete_column") and v["axial_load_ratio"] is not None:
        expected = "concrete_column_low_axial" if v["axial_load_ratio"] < 0.15 else "concrete_column_high_axial"
        if expected != member:
            raise CalcError("invalid_value", f"{CALC_ID}: an axial load ratio of {v['axial_load_ratio']:g} belongs "
                            f"to {expected}.", hint="Columns with axial load ratio below 0.15 take 0.75, others 0.80.")  # fmt: skip
    out = {"adjustment_factor": g}
    if v["resistance"] is not None:
        out["seismic_resistance"] = v["resistance"] / g
        if v["design_effect"] is not None:
            out["utilisation"] = v["design_effect"] / out["seismic_resistance"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic adjustment factor for resistance γRE (GB 55002)",
        version="1.0.0",
        summary=(
            "Seismic adjustment factor γRE for the resistance of steel, masonry, concrete, composite and timber "
            "members by GB 55002-2021 Table 4.3.1 (1.0 where vertical seismic action dominates), with the check "
            "S ≤ R/γRE when the resistance and the combined effect are given."
        ),
        keywords=(
            "GB 55002",
            "GB 50011",
            "seismic adjustment factor",
            "gamma RE",
            "seismic resistance factor",
            "承载力抗震调整系数",
            "γRE",
            "抗震承载力",
            "截面抗震验算",
            "抗震",
        ),
        inputs=(
            Param(
                "member",
                "Material, member and action: " + ", ".join(GAMMA_RE) + ".",
                kind="choice",
                choices=tuple(GAMMA_RE),
            ),  # fmt: skip
            Param(
                "vertical_dominant",
                "Whether the seismic combination with dominant vertical action governs (γRE = 1.0).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="horizontal action usually governs",
            ),  # fmt: skip
            Param(
                "axial_load_ratio",
                "Axial load ratio of a concrete column, to check the column choice.",
                symbol="μ_N",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "resistance",
                "Design resistance R from the material code.",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "design_effect",
                "Combined design effect S (mechanical/L-8107), same unit as R.",
                symbol="S",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("adjustment_factor", "Seismic adjustment factor for resistance.", "1", "γ_RE"),
            Output("seismic_resistance", "Resistance for the seismic check R/γRE.", "1", "R/γ_RE"),
            Output("utilisation", "S over R/γRE.", "1", "S γ_RE/R"),
        ),
        formulas=(
            "S ≤ R / γ_RE",
            "γ_RE = 0.75 steel strength, 0.80 steel stability; 0.75 to 1.00 masonry",
            "γ_RE = 0.75 beams, 0.75 or 0.80 columns (μ_N < or ≥ 0.15), 0.85 walls and shear; 0.80 to 0.90 timber",
            "γ_RE = 1.0 when vertical seismic action dominates",
        ),
        assumptions=("Resistance and effect in the same unit.",),
        limitations=("Material codes may give other values for special members; those govern.",),
        sources=(SOURCE,),
        related=("mechanical/L-8107",),
        formula=_formula,
    )
)
