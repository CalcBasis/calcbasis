"""mechanical/G-2309 — GB 50017 effective length of chords with varying force and of crossed diagonals."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2309"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.4.2, expressions (7.4.2-3) and (7.4.2-4) and item 5; 7.4.3, expression (7.4.3)",
    note="Out-of-plane effective length of a truss chord laterally supported every two panels with different "
    "compression in the two panels, l_0 = l_1·(0.75 + 0.25·N_2/N_1) but not less than 0.5·l_1; and of a "
    "compression diagonal crossed at mid-length by an equal diagonal in tension: both continuous, "
    "l·√(½·(1 − ¾·N_0/N)); tension diagonal interrupted and spliced by a gusset plate, l·√(1 − ¾·N_0/N); "
    "both not less than 0.5·l; compression diagonal interrupted and spliced with the tension diagonal "
    "continuous, 0.5·l under the condition of item 5. The cases with the other diagonal in compression, "
    "expression (7.4.2-1) and the item before (7.4.2-2), are not fully legible in the public copy and are "
    "not implemented. Method cited; text not reproduced. Checked against a public online copy of the text "
    "of GB 50017-2017 on 2026-12-19.",
)

CASES = ("chord_two_panels", "crossed_both_continuous", "crossed_tension_spliced", "crossed_compression_spliced")


def chord_length_factor(force_ratio: float) -> float:
    """l_0/l_1 of (7.4.3); force_ratio = N_2/N_1, negative when N_2 is tension."""
    return max(0.75 + 0.25 * force_ratio, 0.5)


def crossed_length_factor(case: str, force_ratio: float) -> float:
    """l_0/l of (7.4.2-3) or (7.4.2-4); force_ratio = N_0/N with N_0 the tension in the other diagonal."""
    inside = 1.0 - 0.75 * force_ratio
    if case == "crossed_both_continuous":
        inside *= 0.5
    return max(math.sqrt(max(inside, 0.0)), 0.5)


def _formula(v, ctx):
    case, length, force, other = v["case"], v["length"], v["member_force"], v["other_force"]
    out = {}
    if case == "chord_two_panels":
        if abs(other) > force:
            raise CalcError(
                "invalid_value",
                "N_1 must be the larger compression; the other force is larger in size.",
                hint="Enter the larger compression as member_force and the smaller compression (or the "
                "tension, as a negative value) as other_force.",
            )
        factor = chord_length_factor(other / force)
    else:
        if other < 0.0:
            raise CalcError(
                "out_of_scope",
                "The other diagonal is in compression; those cases of clause 7.4.2 are not implemented.",
                hint="Enter the tension in the other diagonal as a positive other_force, or take the "
                "effective length for two compression diagonals from the standard.",
            )
        if case == "crossed_compression_spliced":
            stiffness = v["tension_member_stiffness"]
            need = 3.0 * max(force - other, 0.0) * 1e3 * length**2 / (4.0 * math.pi**2)
            out["required_stiffness"] = need
            if other >= force or (stiffness is not None and stiffness >= need):
                factor = 0.5
            else:
                raise CalcError(
                    "out_of_scope",
                    "The tension diagonal neither carries at least the compression nor is shown to be stiff "
                    "enough out of plane, so the 0.5·l of item 5 does not apply.",
                    hint="Enter tension_member_stiffness (E·I_y of the tension diagonal) of at least "
                    f"{need:.4g} N·mm², or make the compression diagonal continuous.",
                )
        else:
            factor = crossed_length_factor(case, other / force)
        out["in_plane_length"] = 0.5 * length
    out["length_factor"] = factor
    out["effective_length"] = factor * length
    if v["radius_of_gyration"] is not None:
        out["slenderness"] = factor * length / v["radius_of_gyration"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective length with varying chord force and for crossed diagonals (GB 50017)",
        version="1.0.0",
        summary=(
            "Out-of-plane effective length of a truss chord whose compression differs between the two panels "
            "of one unbraced length, GB 50017 clause 7.4.3, and of a compression diagonal crossed at its "
            "middle by an equal diagonal in tension, clause 7.4.2."
        ),
        keywords=(
            "GB 50017 crossed diagonals effective length",
            "cross bracing out-of-plane buckling length",
            "chord varying axial force effective length",
            "tension diagonal restraint",
            "交叉腹杆计算长度",
            "交叉斜杆平面外计算长度",
            "弦杆轴力变化计算长度",
            "桁架平面外计算长度",
        ),
        inputs=(
            Param(
                "case",
                "chord_two_panels; crossed_both_continuous; crossed_tension_spliced (the tension diagonal is "
                "interrupted at the crossing and spliced by a gusset plate); crossed_compression_spliced (the "
                "compression diagonal is interrupted and spliced, the tension diagonal continuous).",
                kind="choice",
                choices=CASES,
            ),
            Param(
                "length",
                "Chord: distance l_1 between lateral supports (two panels). Diagonal: distance l between "
                "joint centres, not counting the crossing as a joint.",
                unit="mm",
                symbol="l",
                **_POS,
            ),
            Param(
                "member_force",
                "Chord: the larger compression N_1. Diagonal: its compression N.",
                unit="kN",
                symbol="N",
                **_POS,
            ),
            Param(
                "other_force",
                "Chord: the force N_2 in the other panel, compression positive, tension negative. Diagonal: "
                "the tension N_0 in the other diagonal, as a positive value.",
                unit="kN",
                symbol="N_0",
            ),
            Param(
                "tension_member_stiffness",
                "Out-of-plane bending stiffness E·I_y of the continuous tension diagonal, for "
                "crossed_compression_spliced.",
                unit="N*mm**2",
                symbol="EI_y",
                required=False,
                **_POS,
            ),
            Param(
                "radius_of_gyration",
                "Radius of gyration for out-of-plane buckling, to get the slenderness.",
                unit="mm",
                symbol="i",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_length", "Out-of-plane effective length.", "mm", "l_0"),
            Output("slenderness", "l_0/i, when i is given.", "1", "λ"),
            Output("length_factor", "l_0 divided by the length entered.", "1", "l_0/l", intermediate=True),
            Output(
                "in_plane_length",
                "In-plane effective length of a crossed diagonal: joint centre to crossing.",
                "mm",
                "l_0,in",
                intermediate=True,
            ),
            Output(
                "required_stiffness",
                "E·I_y the tension diagonal needs for 0.5·l when N_0 < N.",
                "N*mm**2",
                "EI_y,req",
                intermediate=True,
            ),
        ),
        formulas=(
            "chord: l_0 = l_1·(0.75 + 0.25·N_2/N_1) ≥ 0.5·l_1",
            "both diagonals continuous, other in tension: l_0 = l·√(½·(1 − ¾·N_0/N)) ≥ 0.5·l",
            "tension diagonal spliced at the crossing: l_0 = l·√(1 − ¾·N_0/N) ≥ 0.5·l",
            "compression diagonal spliced, tension continuous: l_0 = 0.5·l if N_0 ≥ N or EI_y ≥ 3·N_0·l²/(4π²)·(N/N_0 − 1)",
            "in the truss plane: l_0 = l/2",
        ),
        assumptions=(
            "The two diagonals have the same length and section and cross at mid-length.",
            "The chord is laterally supported at every second panel point.",
        ),
        limitations=(
            "The other diagonal in compression is refused: those expressions could not be read in full in "
            "the public copy of the standard.",
            "A tension diagonal takes l_0 = l. Single angles connected by one leg follow clause 7.6.2 instead.",
            "The chord expression also applies out of plane to main compression diagonals of subdivided web "
            "systems and to verticals of K systems.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2308", "mechanical/G-2307", "mechanical/G-2302"),
        formula=_formula,
    )
)
