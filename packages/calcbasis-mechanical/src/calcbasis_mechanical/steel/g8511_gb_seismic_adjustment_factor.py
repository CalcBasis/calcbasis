"""mechanical/G-8511 — seismic check S ≤ R/γ_RE with the seismic adjustment factor γ_RE, GB 55002-2021 4.3.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8511"
GAMMA_RE = {
    "steel_strength": 0.75,
    "steel_stability": 0.80,
    "composite_beam_bending": 0.75,
    "composite_column_low_axial": 0.75,
    "composite_column_high_axial": 0.80,
    "composite_wall": 0.85,
    "composite_shear_or_eccentric_tension": 0.85,
    "vertical_seismic_governs": 1.00,
}

GB_55002 = Source(
    title="GB 55002-2021, General code for seismic precaution of buildings and municipal engineering",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="4.3.1 and table 4.3.1",
    note="S ≤ R/γ_RE. Table 4.3.1, rows for steel and for concrete and steel-concrete composite members: steel "
    "columns, beams, braces, gusset plates, bolts and welds in strength 0.75, steel columns and braces in stability "
    "0.80; composite beams in bending 0.75, columns in eccentric compression 0.75 with axial ratio below 0.15 and "
    "0.80 otherwise, walls in eccentric compression 0.85, all members in shear or eccentric tension 0.85; 1.0 when "
    "the combination governed by vertical seismic action controls. Masonry and timber rows are not included. This "
    "code replaces GB 50011 clause 5.4.2. Method cited; text not reproduced. Checked against a public online copy of "
    "GB 55002-2021 on 2026-12-21.",
)


def _formula(v, ctx):
    gamma = GAMMA_RE[v["member_case"]]
    out = {"adjustment_factor": gamma}
    if v["resistance"] is not None:
        out["seismic_resistance"] = v["resistance"] / gamma
        if v["action_effect"] is not None:
            out["ratio"] = v["action_effect"] / out["seismic_resistance"]
            if out["ratio"] > 1.0:
                ctx.warn("check_fails", f"S is {out['ratio']:.2f} times R/γ_RE.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic resistance adjustment factor for steel and composite members (GB 55002)",
        version="1.0.0",
        summary=(
            "Gives the seismic adjustment factor γ_RE of GB 55002-2021 table 4.3.1 for steel members (0.75 for "
            "strength, 0.80 for the stability of columns and braces) and steel-concrete composite members, 1.0 when "
            "vertical seismic action governs, and checks a seismic combination effect S against R/γ_RE."
        ),
        keywords=(
            "seismic adjustment factor gamma RE",
            "GB 55002 seismic check",
            "承载力抗震调整系数",
            "γRE 钢结构",
            "抗震承载力验算",
        ),
        inputs=(
            Param("member_case", "Member and action state from table 4.3.1.", kind="choice", choices=tuple(GAMMA_RE)),
            Param(
                "resistance",
                "Design resistance R from the design strengths of the materials.",
                unit="kN",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "action_effect",
                "Design effect S of the seismic combination, in the same quantity as R.",
                unit="kN",
                symbol="S",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("adjustment_factor", "γ_RE.", "1", "γ_RE"),
            Output("seismic_resistance", "R/γ_RE.", "kN", "R_E"),
            Output("ratio", "S/(R/γ_RE).", "1"),
        ),  # fmt: skip
        formulas=(
            "S ≤ R/γ_RE",
            "γ_RE = 0.75 (steel, strength),   0.80 (columns, braces, stability)",
            "composite: 0.75 (beam; column n < 0.15),  0.80 (n ≥ 0.15),  0.85 (wall, shear)",
            "γ_RE = 1.0 when vertical seismic action governs",
        ),
        assumptions=("R and S are entered as forces; the check is the same for moments in consistent units.",),
        limitations=(
            "Masonry and timber rows of table 4.3.1 are not included.",
            "Where another clause gives its own γ_RE (for example 0.75 for panel zones and links), that value applies.",
        ),
        sources=(GB_55002,),
        related=("mechanical/G-8505", "mechanical/G-6008", "mechanical/G-8506"),
        formula=_formula,
    )
)
