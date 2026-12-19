"""mechanical/G-2405 — GB 50017 limb slenderness limits and design shear of lattice columns."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2405"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.2.4, 7.2.5 and 7.2.7",
    note="Shear in an axially compressed member V = A·f/(85·ε_k), constant along the length and shared by the "
    "lacing or batten planes; limb slenderness λ_1 ≤ 0.7·λ_max for laced members, and λ_1 ≤ 40·ε_k and "
    "≤ 0.5·λ_max (λ_max not less than 50) for battened members; lacing inclined at 40° to 70°. Method cited; "
    "text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19. "
    "The forces in a lacing bar and in a batten follow from statics and are derived here, not taken from the "
    "standard.",
)


def _formula(v, ctx):
    eps = math.sqrt(235.0 / v["yield_strength"])
    shear = v["gross_area"] * v["design_strength"] / (85.0 * eps) * 1e-3
    per_plane = shear / v["plane_count"]
    lam_1, lam_max = v["limb_slenderness"], v["member_slenderness"]
    out = {"shear": shear, "shear_per_plane": per_plane, "steel_grade_factor": eps}
    if v["connection"] == "lacing":
        if lam_max is not None:
            out["limb_slenderness_limit"] = 0.7 * lam_max
        angle = v["lacing_angle"]
        if angle is not None:
            if not 40.0 <= angle <= 70.0:
                ctx.warn("lacing_angle", f"The lacing is at {angle:.0f}° to the member axis; it should be 40° to 70°.")
            out["lacing_force"] = per_plane / (v["lacing_bars_per_plane"] * math.sin(math.radians(angle)))
    else:
        out["limb_slenderness_limit"] = 40.0 * eps
        if lam_max is not None:
            out["limb_slenderness_limit"] = min(out["limb_slenderness_limit"], 0.5 * max(lam_max, 50.0))
        pitch, spacing = v["batten_pitch"], v["limb_spacing"]
        if (pitch is None) != (spacing is None):
            raise CalcError(
                "invalid_value",
                "The batten forces need both the batten pitch and the distance between the limb axes.",
                hint="Enter batten_pitch and limb_spacing together, or leave both out.",
            )
        if pitch is not None:
            out["batten_shear"] = per_plane * pitch / spacing
            out["batten_moment"] = per_plane * pitch / 2.0 * 1e-3
    if lam_1 is not None and "limb_slenderness_limit" in out:
        out["limb_utilization"] = lam_1 / out["limb_slenderness_limit"]
        if out["limb_utilization"] > 1.0:
            ctx.warn(
                "limb_too_slender",
                f"λ_1 = {lam_1:.1f} exceeds the limit of {out['limb_slenderness_limit']:.1f}: the limb could "
                "buckle before the member as a whole.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Limb slenderness and shear of laced and battened columns (GB 50017)",
        version="1.0.0",
        summary=(
            "Design shear V = A·f/(85·ε_k) of an axially compressed lattice member and the limits on the "
            "slenderness of its limbs, GB 50017 clauses 7.2.4, 7.2.5 and 7.2.7. From the shear it also gives "
            "the force in a diagonal lacing bar, or the shear and end moment of a batten."
        ),
        keywords=(
            "GB 50017 lacing shear",
            "battened column limb slenderness",
            "lattice column shear force",
            "lacing bar force",
            "batten moment",
            "格构柱缀材剪力",
            "分肢长细比",
            "缀条内力",
            "缀板内力",
            "分肢稳定",
        ),
        inputs=(
            Param("gross_area", "Gross area of all limbs together.", unit="mm**2", symbol="A", **_POS),
            Param(
                "design_strength",
                "Design strength f of the steel, for example 215 MPa for Q235 and 305 MPa for Q355 up to 16 mm. "
                "No default: it depends on the steel.",
                unit="MPa",
                symbol="f",
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the steel, for ε_k.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "connection",
                "How the limbs are connected: lacing or battens.",
                kind="choice",
                choices=("lacing", "battens"),
            ),
            Param(
                "plane_count",
                "Number of lacing or batten planes that share the shear.",
                symbol="n_p",
                default=2,
                default_reason="a two-limb member with lacing or battens on both faces",
                whole=True,
                hard_min=1,
                hard_max=4,
            ),
            Param(
                "limb_slenderness",
                "Slenderness of one limb between connection points.",
                symbol="λ_1",
                required=False,
                **_POS,
            ),
            Param(
                "member_slenderness",
                "Larger of the slendernesses of the member in its two directions, with the equivalent "
                "slenderness (G-2404) for an open axis.",
                symbol="λ_max",
                required=False,
                **_POS,
            ),
            Param(
                "lacing_angle",
                "Angle between a diagonal lacing bar and the member axis.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "lacing_bars_per_plane",
                "Diagonal bars cut by a cross-section in one lacing plane: 1 for single lacing, 2 for crossed lacing.",
                symbol="n_d",
                default=1,
                default_reason="single lacing",
                whole=True,
                hard_min=1,
                hard_max=2,
            ),
            Param(
                "batten_pitch",
                "Centre-to-centre distance of the battens along the member.",
                unit="mm",
                symbol="l_1",
                required=False,
                **_POS,
            ),
            Param(
                "limb_spacing",
                "Distance between the axes of the two limbs joined by a batten.",
                unit="mm",
                symbol="c",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("shear", "Design shear of the member.", "kN", "V"),
            Output("shear_per_plane", "Shear carried by one lacing or batten plane.", "kN", "V_1"),
            Output("limb_slenderness_limit", "Largest slenderness allowed for a limb.", "1", "λ_1,max"),
            Output("limb_utilization", "Limb slenderness divided by its limit.", "1", "λ_1/λ_1,max"),
            Output("lacing_force", "Axial force in one diagonal lacing bar.", "kN", "N_d"),
            Output("batten_shear", "Shear force in one batten.", "kN", "T"),
            Output("batten_moment", "Bending moment in a batten at the limb axis.", "kN*m", "M_b"),
            Output("steel_grade_factor", "ε_k = √(235/f_y).", "1", "ε_k", intermediate=True),
        ),
        formulas=(
            "V = A·f/(85·ε_k)",
            "V_1 = V/n_p",
            "lacing: λ_1 ≤ 0.7·λ_max",
            "battens: λ_1 ≤ 40·ε_k and λ_1 ≤ 0.5·λ_max, with λ_max ≥ 50",
            "N_d = V_1/(n_d·sin α)",
            "T = V_1·l_1/c, M_b = V_1·l_1/2",
        ),
        assumptions=(
            "The shear is constant along the member and shared equally by the lacing or batten planes.",
            "Lacing bar force: the bars cut by a section in one plane carry the plane's shear by their "
            "components across the member.",
            "Batten forces: points of contraflexure at mid-height of each limb panel and at the middle of the "
            "batten, the usual frame model of a battened member with two limbs.",
        ),
        limitations=(
            "The strut check of the lacing bars and the strength check of the battens and their welds are "
            "not carried out here.",
            "For battened members the standard also asks that the battens at one cross-section have at least "
            "6 times the line stiffness of the larger limb, and for diaphragms at no more than 9 times the "
            "larger side of the section or 8 m; these are not checked.",
            "Members that also carry bending have a real shear to compare with V; that is not covered.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2404", "mechanical/G-2302", "mechanical/G-4407"),
        formula=_formula,
    )
)
