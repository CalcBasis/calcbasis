"""mechanical/A-4004 — equivalent moment factor of an aluminium beam-column (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb50429 import GB_NOTE, bad, choice, gb50429, need

CALC_ID = "mechanical/A-4004"
CASES = ("end_moments", "end_moments_and_load", "load_only", "cantilever_or_sway")


def _formula(v, ctx):
    case, out = v["case"], {}
    if case in ("load_only", "cantilever_or_sway"):
        if v["first_moment"] is not None or v["second_moment"] is not None:
            raise bad("The end moments do not count in this case.", "Leave them out or choose another case.")
        return {"equivalent_moment": 1.0}
    one, two = need(v, "first_moment", "This case"), need(v, "second_moment", "This case")
    if abs(two) > abs(one):
        one, two = two, one
    if one == 0.0:
        raise bad("Both end moments are zero.", "Enter the end moments or choose load_only.")
    ratio = two / one
    out = {"moment_ratio": ratio, "larger_moment": abs(one)}
    if case == "end_moments":
        factor = 0.65 + 0.35 * ratio
        out["design_moment"] = factor * abs(one)
    else:
        factor = 0.85 if ratio < 0.0 else 1.0
    return {"equivalent_moment": factor, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent moment factor of an aluminium beam-column (GB 50429)",
        version="1.0.0",
        summary=(
            "Factor β_m of GB 50429-2007 that turns an uneven moment over the length of an aluminium member in "
            "compression into an equal one, from the end moments and the load across the member."
        ),
        keywords=(
            "equivalent moment factor aluminium",
            "beta_m beam-column aluminum",
            "end moment ratio aluminium column",
            "铝合金 等效弯矩系数",
            "压弯构件 β_mx 铝合金",
        ),
        inputs=(
            choice(
                "case",
                "End moments alone, end moments with a load across the member, such a load alone, or a cantilever or "
                "column of a sway frame with first-order moments.",
                *CASES,
            ),
            Param("first_moment", "Moment at one end.", unit="kN*m", symbol="M_1", required=False),
            Param(
                "second_moment",
                "Moment at the other end: same sign if both bend the member to one side, opposite sign if not.",
                unit="kN*m",
                symbol="M_2",
                required=False,
            ),
        ),
        outputs=(
            Output("equivalent_moment", "Equivalent moment factor.", "1", "β_m"),
            Output("design_moment", "Equivalent moment, for end moments alone.", "kN*m", "M_eq"),
            Output("larger_moment", "Larger end moment.", "kN*m", "M_a", intermediate=True),
            Output("moment_ratio", "Smaller over larger end moment, with sign.", "1", "ψ_M", intermediate=True),
        ),
        formulas=(
            "end moments alone: β_m = 0.65 + 0.35·ψ_M, ψ_M = M_2/M_1 with |M_1| ≥ |M_2|",
            "with a load across: β_m = 1 for ψ_M ≥ 0, 0.85 for ψ_M < 0",
            "load alone, cantilever, sway or weakly braced frame: β_m = 1",
            "M_eq = β_m·M_a, M_a = |M_1|",
        ),
        assumptions=(
            "The program sorts the two end moments by size.",
            "One end moment of zero with a load across the member counts as bending to one side.",
        ),
        limitations=(
            GB_NOTE,
            "With a load across the member, the factor goes with the largest moment along the length, not with an end "
            "moment.",
        ),
        sources=(gb50429("8.2.1, item 2", "Equivalent moment factor."),),
        related=("mechanical/A-4002", "mechanical/G-7407"),
        formula=_formula,
    )
)
