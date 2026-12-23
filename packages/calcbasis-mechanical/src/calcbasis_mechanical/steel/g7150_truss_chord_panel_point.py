"""mechanical/G-7150 — compression chord of a cold-formed truss at a loaded panel point, AISI S240-20 E4.4.2.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._aisi_s100 import basis_param, s240

CALC_ID = "mechanical/G-7150"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    axial = v["axial_force"] / v["axial_nominal"]
    bending = v["moment"] / v["bending_nominal"]
    load = v["concentrated_load"] / v["crippling_nominal"]
    limit = 1.49 * {"ASD": 1.0 / 1.95, "LRFD": 0.85, "LSD": 0.80}[v["design_basis"]]
    total = axial + bending + load
    if total > limit:
        ctx.warn("overstressed", "The sum of the three parts is above the limit.")
    return {
        "utilisation": total / limit,
        "sum": total,
        "limit": limit,
        "axial_part": axial,
        "bending_part": bending,
        "load_part": load,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Truss compression chord at a loaded panel point: compression, bending and web crippling (AISI S240)",
        version="1.0.0",
        summary=(
            "Interaction of axial compression, bending and a concentrated load in the C-section compression chord of a "
            "cold-formed steel truss at a panel point, for ASD, LRFD and LSD."
        ),
        keywords=(
            "truss chord panel point interaction web crippling",
            "axial compression bending web crippling interaction",
            "cold-formed truss compression chord concentrated load",
            "AISI S240 E4.4.2.3",
            "冷弯薄壁型钢 桁架 上弦 节点 集中荷载",
            "轻钢屋架 弦杆 压弯 腹板压屈 组合",
        ),
        inputs=(
            basis_param(),
            Param("axial_force", "Compression in the chord.", unit="kN", symbol="P", hard_min=0.0),
            Param("moment", "Moment at the panel point.", unit="kN*m", symbol="M_x", hard_min=0.0),
            Param("concentrated_load", "Concentrated load at the panel point.", unit="kN", symbol="R", hard_min=0.0),
            Param(
                "axial_nominal",
                "Nominal axial strength with local buckling only, for F_n = F_y.",
                unit="kN",
                symbol="P_no",
                **_POS,
            ),
            Param(
                "bending_nominal",
                "Nominal bending strength with local buckling only, for F_n = F_y.",
                unit="kN*m",
                symbol="M_nxo",
                **_POS,
            ),
            Param(
                "crippling_nominal",
                "Nominal web crippling strength for a load on one flange away from the end.",
                unit="kN",
                symbol="R_n",
                **_POS,
            ),
        ),
        outputs=(
            Output("utilisation", "Sum over limit.", "1", "η"),
            Output("sum", "Sum of the three parts.", "1", "Σ"),
            Output("limit", "Limit of the sum.", "1", "Σ_lim"),
            Output("axial_part", "Axial part.", "1", "P/P_no", intermediate=True),
            Output("bending_part", "Bending part.", "1", "M_x/M_nxo", intermediate=True),
            Output("load_part", "Web crippling part.", "1", "R/R_n", intermediate=True),
        ),
        formulas=(
            "Σ = P/P_no + M_x/M_nxo + R/R_n ≤ Σ_lim",
            "Σ_lim = 1.49/1.95 (ASD), 1.49·0.85 (LRFD), 1.49·0.80 (LSD)",
            "η = Σ/Σ_lim",
        ),
        assumptions=(
            "The chord is a single C-section, bent about its strong axis.",
            "The three strengths are nominal, without a safety or resistance factor.",
        ),
        limitations=(
            "The chord also needs its member checks between the panel points and each part alone.",
            "Hat and Z-shaped chords are outside this rule.",
        ),
        sources=(s240("E4.4.2.3 and its commentary"),),
        related=("mechanical/G-7118", "mechanical/G-7119", "mechanical/G-7116", "mechanical/G-7147"),
        formula=_formula,
    )
)
