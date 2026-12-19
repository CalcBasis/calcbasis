"""mechanical/G-4504 — GB 50017 moment redistribution design of beams."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4504"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="10.1.3, 10.1.7, 10.2.2, Tables 10.2.2-1 and 10.2.2-2",
    note="With first-order elastic analysis, the hogging moments of continuous and frame beams may be reduced "
    "within the listed limits, with the listed amplification of sway and, for composite beams, deflection. "
    "Steel beams: 15 % with sway factor 1.00, 20 % with 1.05. Composite beams analysed with varying section: "
    "5 % with 1.00 and 1.00, 10 % with 1.05 and 1.05; with constant section: 15 % with 1.00 and 1.00, 20 % "
    "with deflection factor 1.00 and sway factor 1.05. Column end moments and moments from horizontal loads "
    "are not redistributed. The mid-span moment after redistribution is statics, not text of the standard. "
    "A redistribution between two rows is given the factors of the next higher row, which is this "
    "implementation's reading. Method cited; text not reproduced. Checked against a public online copy of "
    "the text of GB 50017-2017 on 2026-12-19.",
)

# beam type -> rows of (limit in percent, deflection factor or None, sway factor)
ROWS = {
    "steel_beam": ((15.0, None, 1.00), (20.0, None, 1.05)),
    "composite_varying_section": ((5.0, 1.00, 1.00), (10.0, 1.05, 1.05)),
    "composite_constant_section": ((15.0, 1.00, 1.00), (20.0, 1.00, 1.05)),
}


def factors(beam_type: str, percent: float):
    """(row limit, deflection factor or None, sway factor) for a redistribution in percent; None above the table."""
    for row in ROWS[beam_type]:
        if percent <= row[0]:
            return row
    return None


def _formula(v, ctx):
    kind = v["beam_type"]
    percent = v["redistribution"]
    row = factors(kind, percent)
    largest = ROWS[kind][-1][0]
    if row is None:
        raise CalcError(
            "out_of_scope",
            f"A redistribution of {percent:g} % exceeds the largest value of {largest:g} % for this beam type.",
            hint=f"Reduce the redistribution to {largest:g} % or less.",
        )
    delta = percent / 100.0
    left = v["support_moment_left"]
    right = v["support_moment_right"]
    out = {
        "redistributed_left": (1.0 - delta) * left,
        "redistributed_right": (1.0 - delta) * right,
        "midspan_increase": delta * (left + right) / 2.0,
        "sway_factor": row[2],
        "largest_redistribution": largest,
    }
    if v["midspan_moment"] is not None:
        out["redistributed_midspan"] = v["midspan_moment"] + out["midspan_increase"]
    if row[1] is not None:
        out["deflection_factor"] = row[1]
    if left == 0.0 and right == 0.0:
        ctx.warn("no_support_moment", "Both support moments are zero: there is nothing to redistribute.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Moment redistribution of continuous and frame beams (GB 50017)",
        version="1.0.0",
        summary=(
            "Support and mid-span moments of a beam span after moment redistribution per GB 50017 clause "
            "10.2.2, with the limit on the redistribution and the amplification factors for sway and "
            "deflection that go with it, for steel beams and steel-concrete composite beams."
        ),
        keywords=(
            "GB 50017 moment redistribution",
            "continuous beam hogging moment reduction",
            "redistribution limit sway amplification",
            "composite beam moment redistribution deflection factor",
            "弯矩调幅设计",
            "调幅幅度限值",
            "侧移增大系数",
            "连续梁 框架梁 调幅",
        ),
        inputs=(
            Param(
                "beam_type",
                "Steel beam, or composite beam analysed with varying or constant section along the span.",
                kind="choice",
                choices=tuple(ROWS),
            ),
            Param(
                "redistribution",
                "Reduction of the elastic support moments, in percent.",
                symbol="δ",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "support_moment_left",
                "Elastic hogging moment at the left support from vertical loads, as a magnitude.",
                unit="kN*m",
                symbol="M_A",
                hard_min=0.0,
            ),
            Param(
                "support_moment_right",
                "Elastic hogging moment at the right support from vertical loads, as a magnitude.",
                unit="kN*m",
                symbol="M_B",
                hard_min=0.0,
            ),
            Param(
                "midspan_moment",
                "Elastic sagging moment at mid-span from the same loads.",
                unit="kN*m",
                symbol="M_C",
                required=False,
            ),
        ),
        outputs=(
            Output("redistributed_left", "Left support moment after redistribution.", "kN*m", "M_Ar"),
            Output("redistributed_right", "Right support moment after redistribution.", "kN*m", "M_Br"),
            Output("redistributed_midspan", "Mid-span moment after redistribution.", "kN*m", "M_Cr"),
            Output("sway_factor", "Amplification factor for sway.", "1", "k_Δ"),
            Output("deflection_factor", "Amplification factor for deflection (composite beams).", "1", "k_v"),
            Output("midspan_increase", "Increase of the mid-span moment.", "kN*m", "ΔM_C", intermediate=True),
            Output("largest_redistribution", "Largest redistribution in the table, in percent.", "1", "δ_max"),
        ),
        formulas=(
            "M_Ar = (1 − δ/100)·M_A",
            "M_Br = (1 − δ/100)·M_B",
            "M_Cr = M_C + δ/100·(M_A + M_B)/2",
        ),
        assumptions=(
            "The support moments are reduced by the same percentage at both ends.",
            "The span carries the same loads before and after, so the mid-span moment rises by the mean of the "
            "two support reductions.",
        ),
        limitations=(
            "Only moments from vertical loads on beams are redistributed. Column end moments and moments from "
            "horizontal loads are not, and beams and columns of the lateral bracing system are excluded.",
            "The tables also set the plate slenderness class of the beam section. The public copy consulted "
            "prints class S1 in every row; read the class from the printed standard.",
            "The largest sagging moment need not be at mid-span; check the span with the redistributed end moments.",
            "For sway frames designed this way the effective length factor of the columns is multiplied by 1.1 "
            "(clause 10.1.7).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4505", "mechanical/G-4408", "mechanical/G-4501", "mechanical/G-1405"),
        formula=_formula,
    )
)
