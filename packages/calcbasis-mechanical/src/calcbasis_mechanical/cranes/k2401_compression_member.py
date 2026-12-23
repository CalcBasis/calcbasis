"""mechanical/K-2401 — compression member of a crane by the ω method (IS 807)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INDIAN, is807, optional_zero, positive

CALC_ID = "mechanical/K-2401"
HELD = {"pinned_both_ends": 1.0, "one_end_rigid": 0.8, "both_ends_rigid": 0.7}
LIMIT = {"main": 150.0, "auxiliary": 240.0}


def _formula(v, ctx):
    force, second = v["axial_force"], v["second_force"]
    factor = HELD[v["ends"]]
    if second is not None:
        if second > force:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: second_force must be the smaller compression.",
                hint="Enter the larger force as axial_force.",
            )
        factor = min(factor, 0.75 + 0.25 * second / force)
    length = factor * v["length"]
    slenderness = 1e3 * length / v["radius_of_gyration"]
    limit = LIMIT[v["member"]]
    omega = v["omega"]
    axial = 1e3 * force / (1e2 * v["area"])
    buckling = omega * axial
    basic = v["allowable_stress"]
    use = buckling / (basic / 1.15)
    result = {
        "buckling_length": length,
        "slenderness": slenderness,
        "slenderness_limit": limit,
        "axial_stress": axial,
        "buckling_stress": buckling,
        "allowable_compression": basic / 1.15,
        "axial_utilization": 100.0 * use,
    }
    if v["moment"] > 0.0:
        if v["section_modulus"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a moment needs section_modulus.",
                hint="Enter the elastic section modulus.",
            )
        bending = 1e3 * v["moment"] / v["section_modulus"]
        both = buckling + 0.9 * bending
        result |= {"bending_stress": bending, "combined_stress": both, "combined_utilization": 100.0 * both / basic}
        use = max(use, both / basic)
    result["utilization"] = 100.0 * use
    if slenderness > limit * (1.0 + 1e-9):
        ctx.warn("too_slender", "The member is more slender than IS 807 allows.")
    if use > 1.0 + 1e-9:
        ctx.warn("overstressed", "The compression with the buckling factor is above the allowable stress.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Compression member of a crane (ω method)",
        version="1.0.0",
        summary="Buckling length, slenderness limit and buckling check of a compression member in a crane, also with a bending moment, by the ω method of IS 807.",
        keywords=(
            "crane compression member",
            "omega method buckling",
            "slenderness limit 150 240",
            "buckling length truss member",
            "column with bending crane",
            "IS 807",
            "起重机 受压构件 稳定",
            "折减系数 ω 法",
            "长细比 限值",
        ),
        inputs=(
            positive("axial_force", "Compression in the member.", "kN", "N"),
            positive("area", "Gross area of the section.", "cm**2", "A"),
            positive("length", "Length between the nodes.", "m", "l"),
            positive("radius_of_gyration", "Radius of gyration for this buckling direction.", "mm", "i"),
            positive(
                "omega",
                "Buckling factor for the slenderness, from tables 24 to 27 of IS 807 for your steel.",
                None,
                "ω",
                hard_max=20.0,
            ),
            positive("allowable_stress", "Basic allowable stress of the load case.", "MPa", "σ_a"),
            Param(
                "ends",
                "How cross members hold the ends of the member.",
                kind="choice",
                choices=tuple(HELD),
                default="pinned_both_ends",
                default_reason="safe side, and the rule in the plane of a truss",
            ),
            positive(
                "second_force",
                "Smaller compression in the second half, for a chord held only at both ends of two panels.",
                "kN",
                "N_2",
                required=False,
            ),
            Param(
                "member",
                "Main member, or auxiliary member such as wind bracing.",
                kind="choice",
                choices=tuple(LIMIT),
                default="main",
                default_reason="stricter limit",
            ),
            optional_zero("moment", "Bending moment in the same direction as buckling.", "kN*m", "M", "no moment"),
            positive(
                "section_modulus",
                "Section modulus on the compression side, for the moment.",
                "cm**3",
                "W",
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Worse one of both checks.", "percent", "η"),
            Output("slenderness", "Slenderness of the member.", "1", "λ"),
            Output("slenderness_limit", "Largest slenderness.", "1", "λ_max"),
            Output("buckling_length", "Buckling length.", "m", "l_k"),
            Output("axial_stress", "Compression without buckling factor.", "MPa", "σ_n"),
            Output("buckling_stress", "Compression with buckling factor.", "MPa", "σ_ω"),
            Output("allowable_compression", "Allowable compression.", "MPa", "σ_ca"),
            Output("axial_utilization", "Check without the moment.", "percent", "η_1"),
            Output("bending_stress", "Bending stress.", "MPa", "σ_b"),
            Output("combined_stress", "Stress from compression and bending.", "MPa", "σ_c"),
            Output("combined_utilization", "Check with the moment.", "percent", "η_2"),
        ),
        formulas=(
            "l_k = β·l; β = 1, 0.8, 0.7 for pinned ends, one rigid end, two rigid ends, at most 0.75 + 0.25·N_2/N",
            "λ = l_k/i ≤ λ_max, λ_max = 150 for main and 240 for auxiliary members",
            "σ_n = N/A, σ_ω = ω·σ_n, σ_ca = σ_a/1.15, η_1 = σ_ω/σ_ca",
            "σ_b = M/W, σ_c = σ_ω + 0.9·σ_b, η_2 = σ_c/σ_a",
            "η = max(η_1, η_2)",
        ),
        assumptions=("Straight member with a constant section.",),
        limitations=(
            INDIAN,
            "The page does not look up ω. Read it from the table for your steel at the slenderness shown here, and run the page again.",
            "Clause 12 of IS 807 allows a slenderness of 180 for main members. The page uses the 150 of table 28.",
            "Check both buckling directions. Open sections with a moment can also buckle sideways.",
            "For built-up members use the slenderness from the page on built-up members.",
        ),
        sources=(
            is807(
                "12, 14, 17.2, 17.3, table 28",
                "Compression with and without bending, buckling lengths and slenderness limits.",
            ),
        ),
        related=(
            "mechanical/K-2406",
            "mechanical/K-2407",
            "mechanical/K-2002",
        ),
        formula=_formula,
    )
)
