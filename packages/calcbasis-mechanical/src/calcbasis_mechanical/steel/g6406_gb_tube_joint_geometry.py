"""mechanical/G-6406 — GB 50017 geometric rules for directly welded tube joints."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g6204_gb_gusset_slenderness_limits import epsilon_k

CALC_ID = "mechanical/G-6406"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="13.1.2, 13.1.4, 13.2.1, 13.2.2, expressions (13.1.4) and (13.2.1)",
    note="Circular tubes: outside diameter to wall thickness not above 100·ε_k². Square and rectangular "
    "tubes: largest outside dimension to wall thickness not above 40·ε_k. The chord is not smaller than "
    "the branch in outside size or in wall thickness. Angles between chord and branch and between "
    "branches preferably not below 30°. Joint eccentricity −0.55 ≤ e/D (or e/h) ≤ 0.25; within this range "
    "the moment may be ignored for the joint and a tension chord, and a compression chord takes "
    "M = ΔN·e. Gap between adjacent branches on the chord face not below the sum of their wall "
    "thicknesses. Overlap ratio q/p of overlapped K and N joints between 25 % and 100 %. Method cited; "
    "text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

SHAPES = {"circular": "circular", "rectangular": "rectangular"}


def slenderness_limit(shape: str, yield_strength: float) -> float:
    eps = epsilon_k(yield_strength)
    return 100.0 * eps**2 if shape == "circular" else 40.0 * eps


def _formula(v, ctx):
    shape = v["shape"]
    limit = slenderness_limit(shape, v["yield_strength"])
    chord, tc = v["chord_size"], v["chord_thickness"]
    branch, tb = v["branch_size"], v["branch_thickness"]
    if 2.0 * tc >= chord or 2.0 * tb >= branch:
        raise CalcError(
            "invalid_value",
            "A wall thickness is not less than half the outside size of its tube.",
            hint="Enter outside sizes and wall thicknesses of hollow sections.",
        )
    failed = []

    def check(code, ok, message):
        if not ok:
            failed.append(code)
            ctx.warn(code, message)

    out = {
        "slenderness_limit": limit,
        "chord_slenderness": chord / tc,
        "branch_slenderness": branch / tb,
        "width_ratio": branch / chord,
        "thickness_ratio": tb / tc,
    }
    tol = 1.0 + 1e-12
    check("chord_too_slender", out["chord_slenderness"] <= limit * tol, "The chord wall is too slender (13.1.2).")
    check("branch_too_slender", out["branch_slenderness"] <= limit * tol, "The branch wall is too slender (13.1.2).")
    check("branch_larger_than_chord", branch <= chord * tol, "The branch is larger than the chord (13.2.1).")
    check("branch_thicker_than_chord", tb <= tc * tol, "The branch wall is thicker than the chord wall (13.2.1).")
    check("angle_below_30_degrees", v["angle"] >= 30.0 - 1e-9, "The angle is below 30° (13.2.1).")
    if v["eccentricity"] is not None:
        depth = chord
        if shape == "rectangular":
            if v["chord_depth"] is None:
                raise CalcError(
                    "invalid_value",
                    "The eccentricity check of a rectangular chord needs its depth in the plane of the joint.",
                    hint="Enter chord_depth.",
                )
            depth = v["chord_depth"]
        ratio = v["eccentricity"] / depth
        out["eccentricity_ratio"] = ratio
        check(
            "eccentricity_out_of_range",
            -0.55 - 1e-12 <= ratio <= 0.25 + 1e-12,
            "The eccentricity is outside −0.55 to 0.25 of the chord depth: include its moment in the joint and "
            "member checks.",
        )
        if v["chord_force_difference"] is not None:
            out["eccentricity_moment"] = v["chord_force_difference"] * abs(v["eccentricity"]) * 1e-3
    gap, overlap = v["gap"], v["overlap_length"]
    if gap is not None and overlap is not None:
        raise CalcError(
            "invalid_value",
            "Both a gap and an overlap were given.",
            hint="A joint has either a gap between the branches or an overlap.",
        )
    if gap is not None:
        other = v["second_branch_thickness"] if v["second_branch_thickness"] is not None else tb
        out["least_gap"] = tb + other
        check("gap_too_small", gap >= out["least_gap"] * (1.0 - 1e-12), "The gap is less than t_1 + t_2 (13.2.1).")
    if overlap is not None:
        if v["projected_length"] is None:
            raise CalcError(
                "invalid_value",
                "The overlap ratio needs the projected length of the overlapping branch on the chord.",
                hint="Enter projected_length (p in Figure 13.1.4).",
            )
        out["overlap_ratio"] = overlap / v["projected_length"] * 100.0
        check(
            "overlap_out_of_range",
            25.0 - 1e-9 <= out["overlap_ratio"] <= 100.0 + 1e-9,
            "The overlap ratio is outside 25 % to 100 % (13.2.2).",
        )
    out["failed_rules"] = float(len(failed))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Geometric rules for directly welded tube joints (GB 50017)",
        version="1.0.0",
        summary=(
            "Checks a directly welded joint of circular or rectangular hollow sections against the "
            "geometric rules of GB 50017 clauses 13.1.2, 13.2.1 and 13.2.2: wall slenderness, relative "
            "size and thickness, angle, eccentricity, gap and overlap, with the eccentricity moment of "
            "clause 13.1.4."
        ),
        keywords=(
            "GB 50017 tube joint geometry limits",
            "hollow section joint eccentricity gap overlap",
            "CHS RHS truss joint validity range",
            "diameter to thickness limit tube truss",
            "钢管节点 构造要求",
            "钢管桁架 节点偏心 间隙 搭接率",
            "圆钢管 径厚比限值",
            "支管 主管 夹角",
        ),
        inputs=(
            Param("shape", "Circular or rectangular hollow sections.", kind="choice", choices=tuple(SHAPES)),
            Param(
                "chord_size",
                "Outside diameter of a circular chord, or largest outside dimension of a rectangular one.",
                unit="mm",
                symbol="D",
                **_POS,
            ),
            Param("chord_thickness", "Wall thickness of the chord.", unit="mm", symbol="t", **_POS),
            Param(
                "branch_size",
                "Outside diameter or largest outside dimension of the branch.",
                unit="mm",
                symbol="D_1",
                **_POS,
            ),
            Param("branch_thickness", "Wall thickness of the branch.", unit="mm", symbol="t_1", **_POS),
            Param("yield_strength", "Yield strength of the steel grade.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "angle",
                "Smallest angle between the branch and the chord or another branch.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "chord_depth",
                "Depth of a rectangular chord in the plane of the joint.",
                unit="mm",
                symbol="h",
                required=False,
                **_POS,
            ),
            Param(
                "eccentricity",
                "Joint eccentricity, positive towards the outside of the truss (Figure 13.1.4).",
                unit="mm",
                symbol="e",
                required=False,
            ),
            Param(
                "chord_force_difference",
                "Difference of the chord axial forces on the two sides of the joint.",
                unit="kN",
                symbol="ΔN",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "gap",
                "Clear gap between adjacent branches on the chord face.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "second_branch_thickness",
                "Wall thickness of the other branch at the gap.",
                unit="mm",
                symbol="t_2",
                required=False,
                **_POS,
            ),
            Param("overlap_length", "Overlap length on the chord face.", unit="mm", symbol="q", required=False, **_POS),
            Param(
                "projected_length",
                "Projected length of the overlapping branch on the chord face.",
                unit="mm",
                symbol="p",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("failed_rules", "Number of rules not met.", "1", "n"),
            Output("chord_slenderness", "Outside size to wall thickness of the chord.", "1", "D/t"),
            Output("branch_slenderness", "Outside size to wall thickness of the branch.", "1", "D_1/t_1"),
            Output("slenderness_limit", "Limit: 100·ε_k² (circular) or 40·ε_k (rectangular).", "1", "λ_lim"),
            Output("width_ratio", "Branch size divided by chord size.", "1", "β"),
            Output("thickness_ratio", "Branch thickness divided by chord thickness.", "1", "τ"),
            Output("eccentricity_ratio", "e/D or e/h.", "1", "e/D"),
            Output("eccentricity_moment", "Moment for a compression chord, ΔN·e.", "kN*m", "M"),
            Output("least_gap", "Smallest gap, t_1 + t_2.", "mm", "a_min"),
            Output("overlap_ratio", "Overlap ratio q/p.", "percent", "η_ov"),
        ),
        formulas=(
            "circular: D/t ≤ 100·ε_k²; rectangular: b/t ≤ 40·ε_k",
            "D_1 ≤ D, t_1 ≤ t, θ ≥ 30°",
            "−0.55 ≤ e/D (or e/h) ≤ 0.25; M = ΔN·e",
            "a ≥ t_1 + t_2",
            "25 % ≤ η_ov = q/p ≤ 100 %",
        ),
        assumptions=(
            "Unstiffened joints of tube trusses, arches and towers not under direct dynamic loading.",
            "Branch and chord are of the same shape and steel grade for the slenderness limit.",
            "Without a second branch thickness the two branches at the gap have the same wall.",
        ),
        limitations=(
            "This is a check of geometry; the joint resistance of clauses 13.3 and 13.4 has its own ranges of "
            "validity and is not calculated here.",
            "Weld details, branch end preparation and the order of overlapping branches are not checked.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-6407",),
        formula=_formula,
    )
)
