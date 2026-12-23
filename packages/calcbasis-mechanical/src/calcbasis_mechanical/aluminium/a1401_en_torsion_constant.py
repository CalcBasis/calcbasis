"""mechanical/A-1401 — torsion constant of extruded sections with fillets and bulbs (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EN_NOTE, EPS, bad, en1999, load, outside, positive

CALC_ID = "mechanical/A-1401"
# Figure J.1: range of delta, then beta and gamma
RANGE = {
    1: (1.0, 2.0),
    2: (1.0, 2.0),
    3: (2.0, 10.0),
    4: (1.0, 6.0),
    5: (1.0, 6.0),
    6: (1.0, 6.0),
    7: (1.4, 6.0),
    8: (1.4, 6.0),
    9: (1.0, 6.0),
    10: (1.4, 6.0),
    11: (2.0, 6.0),
    12: (1.0, 6.0),
    13: (2.0, 6.0),
    14: (2.0, 6.0),
    15: (2.0, 6.0),
    16: (1.0, 6.0),
    17: (2.0, 6.0),
}
FACTORS = {
    3: (0.20, 1.11),
    4: (0.94, 0.54),
    7: (0.04, 0.63),
    8: (0.26, 0.51),
    9: (0.83, 0.39),
    10: (0.13, 0.58),
    11: (0.03, 0.71),
    12: (0.92, 0.06),
    13: (0.88, 0.063),
    14: (0.12, 0.58),
    15: (0.16, 0.52),
    16: (0.69, 0.20),
    17: (0.36, 1.05),
}


def _formula(v, ctx):
    flat = sum(row["part_width"] * row["part_thickness"] ** 3 / 3.0 for row in v["parts"])
    ends = 0.105 * sum(row["free_ends"] * row["part_thickness"] ** 4 for row in v["parts"])
    joints = 0.0
    for row in v["joints"] or ():
        case, size, base = int(row["joint_case"]), row["size_ratio"], row["joint_thickness"]
        low, high = RANGE[case]
        if not low * (1.0 - EPS) <= size <= high * (1.0 + EPS):
            raise outside(
                CALC_ID, f"case {case} holds for δ from {low:g} to {high:g}.", "Pick another case or change the size."
            )
        if case <= 2:
            other = row["second_thickness"]
            if not base * (1.0 - EPS) <= 5.0 * other or not other <= base * (1.0 + EPS):
                raise outside(
                    CALC_ID, "cases 1 and 2 need t_2/t_1 from 1 to 5.", "Take the thinner plate as second_thickness."
                )
            thin = other / base
            if case == 1:
                share = (0.07 * size + 0.076) * thin
                circle = 2.0 * (3.0 * size + thin + 1.0 - sqrt(2.0 * (2.0 * size + thin) * (2.0 * size + 1.0)))
            else:
                share = (0.10 * size + 0.15) * thin
                circle = ((size + 1.0) ** 2 + (size + 0.25 * thin) * thin) / (2.0 * size + 1.0)
            joints += share * (circle * base) ** 4
        else:
            if case in (5, 6):
                angle = row["joint_angle"]
                if not 45.0 - 1.0e-6 <= angle <= 90.0 + 1.0e-6:
                    raise outside(CALC_ID, "cases 5 and 6 need an angle from 45 to 90 degrees.", "Enter joint_angle.")
                beta, gamma = (
                    (1.21 - 0.0039 * angle, 0.25 + 0.0016 * angle)
                    if case == 5
                    else (1.12 - 0.0017 * angle, 0.94 - 0.0081 * angle)
                )
            else:
                beta, gamma = FACTORS[case]
            joints += ((beta + gamma * size) * base) ** 4
    total = flat - ends + joints
    if total <= 0.0:
        raise bad("The sum is not positive.", "Check the widths and the number of free ends.")
    return {
        "torsion_constant": total,
        "flat_part": flat,
        "end_part": ends,
        "joint_part": joints,
        "joint_share": joints / total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Torsion constant of aluminium extrusions with fillets and bulbs (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "St. Venant torsion constant of an open extruded section from its flat parts, free ends, "
            "fillets and bulbs, by annex J of Eurocode 9."
        ),
        keywords=(
            "torsion constant aluminium extrusion fillet bulb",
            "St. Venant torsion aluminum section annex J",
            "It of open extruded section with bulbs",
            "铝型材 扭转常数 圆角 球缘",
            "EN 1999 附录 J 抗扭惯性矩",
        ),
        inputs=(
            Param(
                "parts",
                "Flat parts of the section.",
                kind="table",
                symbol="i",
                max_rows=40,
                fields=(
                    positive(
                        "part_width",
                        (
                            "Width, up to the edge of the fillet or bulb. In cases 1 and 2 up to the centre line of the "
                            "other plate."
                        ),
                        "mm",
                        "b_i",
                    ),
                    positive("part_thickness", "Thickness.", "mm", "t_i"),
                    Param(
                        "free_ends",
                        "Free ends without a bulb: 0, 1 or 2.",
                        unit="1",
                        symbol="n_i",
                        hard_min=0.0,
                        hard_max=2.0,
                        whole=True,
                    ),
                ),
            ),
            Param(
                "joints",
                "Fillets and bulbs.",
                kind="table",
                symbol="j",
                required=False,
                max_rows=40,
                fields=(
                    Param(
                        "joint_case",
                        "Case number of figure J.1, see the notes.",
                        unit="1",
                        symbol="case",
                        hard_min=1.0,
                        hard_max=17.0,
                        whole=True,
                    ),
                    positive("size_ratio", "Size factor δ of the case.", "1", "δ_j"),
                    positive("joint_thickness", "Thickness of the plate; t_2 in cases 1 and 2.", "mm", "t_j"),
                    load(
                        "second_thickness",
                        "Thickness t_1 of the other plate in cases 1 and 2, otherwise 0.",
                        "mm",
                        "t_1",
                    ),
                    load(
                        "joint_angle", "Angle between the plates in cases 5 and 6, in degrees, otherwise 0.", "1", "a_j"
                    ),
                ),
            ),
        ),
        outputs=(
            Output("torsion_constant", "Torsion constant.", "mm**4", "I_t"),
            Output("flat_part", "Sum over the flat parts.", "mm**4", "I_b"),
            Output("end_part", "Loss at the free ends.", "mm**4", "I_e"),
            Output("joint_part", "Gain from fillets and bulbs.", "mm**4", "I_j"),
            Output("joint_share", "Share of the fillets and bulbs.", "1", "I_j/I_t"),
        ),
        formulas=(
            "I_t = Σ b_i·t_i³/3 − 0.105·Σ n_i·t_i⁴ + I_j",
            "cases 3 to 17: I_j = Σ (β + γ·δ)⁴·t_j⁴",
            "case 1: I_j = (0.07·δ + 0.076)·(t_1/t_2)·D⁴, case 2: I_j = (0.10·δ + 0.15)·(t_1/t_2)·D⁴",
            "case 1: D = 2·(3·δ + t_1/t_2 + 1 − √(2·(2·δ + t_1/t_2)·(2·δ + 1)))·t_2",
            "case 2: D = ((δ + 1)² + (δ + 0.25·t_1/t_2)·t_1/t_2)/(2·δ + 1)·t_2",
        ),
        assumptions=(("The section is open and thin-walled. Closed sections need the formula for hollow sections."),),
        limitations=(
            EN_NOTE,
            (
                "Case 1: corner of two plates with a fillet of radius δ·t_2. Case 2: tee joint with such "
                "fillets on both sides."
            ),
            (
                "Case 3: tee with round fillet of diameter δ·t. 4: tee with 45° fillets of leg δ·t. 5: corner "
                "with a straight fillet. 6: corner with a round fillet of radius δ·t."
            ),
            (
                "Bulbs at one side of the end: 7 round with 45° slope, 8 round with small radius, 9 slope of "
                "45°, 10 square, 11 long block with slope, 12 lip."
            ),
            (
                "Bulbs in the middle of the end: 13 cross plate, 14 square, 15 round, 16 plate with 60° slopes. "
                "17: corner with an inner bulb."
            ),
            (
                "Each flat part ends one thickness beyond a fillet or bulb of cases 3 to 17, where figure J.1 "
                "shades the joint."
            ),
        ),
        sources=(en1999("annex J.1 and figure J.1", "Torsion constant with fillets and bulbs."),),
        related=(
            "mechanical/A-1402",
            "mechanical/A-2204",
            "mechanical/A-3103",
        ),
        formula=_formula,
    )
)
