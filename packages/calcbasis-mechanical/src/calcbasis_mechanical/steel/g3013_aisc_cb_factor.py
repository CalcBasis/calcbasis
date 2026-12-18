"""mechanical/G-3013 — lateral-torsional buckling modification factor C_b, AISC 360 section F1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3013"

AISC_F1 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter F, section F1 "
    "(lateral-torsional buckling modification factor)",
    publisher="AISC",
    license_status="method_cited",
    note="C_b from the absolute moments at the quarter, centre and three-quarter points of the unbraced "
    "segment and the largest moment in it. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def cb(m_max: float, m_a: float, m_b: float, m_c: float) -> float:
    return 12.5 * m_max / (2.5 * m_max + 3.0 * m_a + 4.0 * m_b + 3.0 * m_c)


def _formula(v, ctx):
    m_max, m_a, m_b, m_c = (
        abs(v[k]) for k in ("moment_max", "moment_quarter", "moment_centre", "moment_three_quarter")
    )
    if m_max == 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the largest moment in the segment is zero, so there is "
            "no bending to modify. No result is returned.",
            hint="Give the moments of the unbraced segment being checked.",
        )
    if max(m_a, m_b, m_c) > m_max * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: a quarter-point moment is larger than moment_max, "
            "which must be the largest absolute moment anywhere in the segment. No result is returned.",
            hint="Set moment_max to the largest absolute moment in the unbraced segment.",
        )
    return {"cb": cb(m_max, m_a, m_b, m_c)}


def _moment(name: str, description: str, symbol: str) -> Param:
    return Param(name, description, unit="kN*m", symbol=symbol)


register(
    Calculation(
        id=CALC_ID,
        name="Lateral-torsional buckling modification factor Cb (AISC 360 F1)",
        version="1.0.0",
        summary=(
            "Lateral-torsional buckling modification factor C_b of AISC 360 section F1 for a beam segment "
            "between brace points, from the largest moment in the segment and the moments at its quarter, "
            "centre and three-quarter points. C_b is 1.0 for uniform moment and larger when the moment varies, "
            "which raises the lateral-torsional buckling strength. Only the sizes of the moments matter; signs "
            "are ignored."
        ),
        keywords=(
            "AISC 360",
            "Cb",
            "lateral-torsional buckling modification factor",
            "moment gradient",
            "quarter point moments",
            "unbraced length",
            "美标",
            "侧扭屈曲",
            "弯矩修正系数",
            "等效弯矩系数",
            "整体稳定",
            "无支撑长度",
        ),
        inputs=(
            _moment("moment_max", "Largest absolute moment anywhere in the unbraced segment.", "M_max"),
            _moment("moment_quarter", "Moment at the quarter point of the segment.", "M_A"),
            _moment("moment_centre", "Moment at the centre of the segment.", "M_B"),
            _moment("moment_three_quarter", "Moment at the three-quarter point of the segment.", "M_C"),
        ),
        outputs=(Output("cb", "Lateral-torsional buckling modification factor.", "1", "C_b"),),
        formulas=("C_b = 12.5·M_max/(2.5·M_max + 3·M_A + 4·M_B + 3·M_C)",),
        assumptions=(
            "Doubly symmetric member; the ends of the segment are braced against lateral movement and twist.",
            "Load applied at the shear centre level.",
        ),
        limitations=(
            "Singly symmetric members in reverse curvature need the additional factor R_m, which is not included.",
            "For a cantilever whose free end is unbraced the Specification sets C_b = 1.0.",
        ),
        sources=(AISC_F1,),
        related=("mechanical/G-3001",),
        formula=_formula,
    )
)
