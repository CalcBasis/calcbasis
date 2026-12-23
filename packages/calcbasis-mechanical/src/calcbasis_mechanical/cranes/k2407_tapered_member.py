"""mechanical/K-2407 — compression member with variable depth (IS 807)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INDIAN, is807, optional_zero, positive

CALC_ID = "mechanical/K-2407"
SHAPES = ("tapered_both_ends", "tapered_one_end", "curved_both_ends", "curved_one_end")


def _reduction(shape: str, root: float, straight: float) -> float:
    """Factor C of table 29. root is the square root of the end over the largest moment of inertia."""
    if shape == "curved_both_ends":
        return 0.48 + 0.02 * root + 0.5 * math.sqrt(root)
    if shape == "curved_one_end":
        return 0.18 + 0.32 * root + 0.5 * math.sqrt(root)
    share = min(straight, 0.5)
    if shape == "tapered_both_ends":
        value = 0.17 + 0.33 * root + 0.5 * math.sqrt(root) + share * (0.62 + math.sqrt(root) - 1.62 * root)
    else:
        value = 0.08 + 0.92 * root + share**2 * (0.32 + 4.0 * math.sqrt(root) - 4.32 * root)
    if straight > 0.5:
        value += (1.0 - value) * min((straight - 0.5) / 0.3, 1.0)
    return min(value, 1.0)


def _formula(v, ctx):
    largest, end = v["largest_inertia"], v["end_inertia"]
    if end > largest:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the end is stiffer than the middle.", hint="Swap the moments of inertia."
        )
    if end < 0.01 * largest * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the end has less than 1 % of the largest moment of inertia.",
            hint="Table 29 stops there. Use a finer model.",
        )
    length, straight = v["length"], v["straight_length"]
    if straight > length:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the straight part is longer than the member.", hint="Check straight_length."
        )
    if straight > 0.0 and v["shape"].startswith("curved"):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: a curved member has no straight part.", hint="Leave straight_length empty."
        )
    root = math.sqrt(end / largest)
    factor = _reduction(v["shape"], root, straight / length)
    inertia = factor * largest
    radius = 10.0 * math.sqrt(inertia / v["area"])
    return {
        "reduction_factor": factor,
        "equivalent_inertia": inertia,
        "equivalent_radius": radius,
        "slenderness": 1e3 * length / radius,
        "length_factor": 1.0 / math.sqrt(factor),
        "depth_ratio": root,
        "critical_force": math.pi**2 * 1e3 * v["elastic_modulus"] * 1e4 * inertia / (1e3 * length) ** 2 / 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compression member with tapered or curved ends",
        version="1.0.0",
        summary="Equivalent moment of inertia, slenderness and length factor of a lattice boom or strut that gets narrower towards its ends, by table 29 of IS 807.",
        keywords=(
            "tapered column buckling",
            "lattice boom variable depth buckling",
            "equivalent moment of inertia tapered strut",
            "length factor variable section",
            "gantry crane leg tapered",
            "IS 807 table 29",
            "变截面 受压构件 计算长度",
            "臂架 变截面 等效惯性矩",
            "支腿 稳定 变截面",
        ),
        inputs=(
            Param(
                "shape",
                "Straight taper at both ends or at one end, or depth that follows a parabola to both ends or to one end.",
                kind="choice",
                choices=SHAPES,
            ),
            positive("length", "Length between the pinned ends.", "m", "l"),
            optional_zero(
                "straight_length",
                "Length of the part with full depth, for a straight taper.",
                "m",
                "l_1",
                "taper over the whole length",
            ),
            positive("largest_inertia", "Largest moment of inertia of the member.", "cm**4", "I_max"),
            positive(
                "end_inertia", "Moment of inertia at the narrow end, at least 1 % of the largest.", "cm**4", "I_0"
            ),
            positive("area", "Area of the section, about the same along the member.", "cm**2", "A"),
            positive(
                "elastic_modulus",
                "Modulus of elasticity.",
                "GPa",
                "E",
                required=False,
                default=206.0,
                default_reason="steel",
            ),
        ),
        outputs=(
            Output("slenderness", "Slenderness for the buckling check.", "1", "λ"),
            Output("length_factor", "Factor on the length when you use the largest section.", "1", "μ"),
            Output("reduction_factor", "Equivalent over largest moment of inertia.", "1", "C"),
            Output("equivalent_inertia", "Equivalent moment of inertia.", "cm**4", "I_e"),
            Output("equivalent_radius", "Equivalent radius of gyration.", "mm", "i_e"),
            Output("depth_ratio", "Depth at the narrow end over largest depth, for a lattice member.", "1", "r"),
            Output("critical_force", "Elastic buckling force, without safety.", "kN", "N_cr"),
        ),
        formulas=(
            "r = √(I_0/I_max) ≥ 0.1, m = min(l_1/l, 0.5)",
            "C = 0.17 + 0.33·r + 0.5·√r + m·(0.62 + √r − 1.62·r) for a taper at both ends",
            "C = 0.08 + 0.92·r + m²·(0.32 + 4·√r − 4.32·r) for a taper at one end",
            "C = 0.48 + 0.02·r + 0.5·√r for a parabola to both ends, C = 0.18 + 0.32·r + 0.5·√r to one end",
            "between l_1 = 0.5·l and 0.8·l: C on a straight line up to 1, above C = 1",
            "I_e = C·I_max, i_e = √(I_e/A), λ = l/i_e, μ = 1/√C",
            "N_cr = π²·E·I_e/l²",
        ),
        assumptions=(
            "Both ends are pinned, and the force stays the same along the member.",
            "The chords keep their area, so the moment of inertia follows the square of the depth.",
        ),
        limitations=(
            INDIAN,
            "IS 807 prints 1.52 instead of 1.62 in the first formula. With 1.62 the factor is 1 for a member without taper, and a computer check of the buckling force agrees within 4 %.",
            "Lacing makes a lattice member softer. Add its part to the slenderness with the page on built-up members.",
            "A boom without side support at its head, or with ropes that pull on it, has another buckling length.",
        ),
        sources=(is807("17.4, table 29", "Reducing factor for compression members with variable height."),),
        related=(
            "mechanical/K-2401",
            "mechanical/K-2406",
            "mechanical/G-1218",
        ),
        formula=_formula,
    )
)
