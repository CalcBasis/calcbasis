"""mechanical/G-3202 — shear strength of a beam web, GB 50017 clause 6.1.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3202"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.1.3",
    note="Shear stress in the web of a solid-web member bent in a principal plane, τ = V·S/(I·t_w) ≤ f_v. Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-18.",
)


def _formula(v, ctx):
    stress = v["shear_force"] * 1000.0 * v["first_moment"] / (v["moment_of_inertia"] * v["web_thickness"])
    out = {"shear_stress": stress, "utilization": stress / v["shear_design_strength"]}
    if out["utilization"] > 1.0:
        ctx.warn("strength_exceeded", f"The shear strength is exceeded: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a beam web, τ = VS/(I·tw) (GB 50017)",
        version="1.0.0",
        summary=(
            "Shear strength check of a solid-web steel beam by GB 50017 clause 6.1.3: the shear stress "
            "τ = V·S/(I·t_w) at the level considered, usually the neutral axis, against the shear design "
            "strength f_v. S is the first moment about the neutral axis of the gross area beyond that level, "
            "and I the gross second moment of area."
        ),
        keywords=(
            "GB 50017",
            "shear strength",
            "beam shear stress",
            "VS/It",
            "web shear",
            "国标",
            "受剪强度",
            "抗剪强度",
            "梁剪应力",
            "腹板剪应力",
            "面积矩",
        ),
        inputs=(
            Param(
                "shear_force",
                "Design shear force in the plane of the web.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_moment",
                "First moment about the neutral axis of the gross area beyond the level where the stress is wanted; the largest value is at the neutral axis.",
                unit="mm**3",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment_of_inertia",
                "Second moment of area of the gross section about the neutral axis.",
                unit="mm**4",
                symbol="I",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_thickness",
                "Web thickness at the level considered.",
                unit="mm",
                symbol="t_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_design_strength",
                "Shear design strength f_v of the steel, for example 125 MPa for Q235 and 175 MPa for Q355 up to "
                "16 mm. No default: it depends on the steel.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=80.0,
                soft_max=300.0,
                range_reason="Shear design strengths of the grades in GB 50017 lie in this range.",
            ),
        ),
        outputs=(
            Output("utilization", "τ/f_v.", "1"),
            Output("shear_stress", "Shear stress at the level considered.", "MPa", "τ"),
        ),
        formulas=("τ = V·S/(I·t_w) ≤ f_v",),
        assumptions=(
            "Solid-web member bent in a principal plane; the web does not buckle in shear before this stress is reached.",
        ),
        limitations=(
            "Webs that rely on post-buckling strength follow clause 6.4; web shear buckling is checked by clause 6.3.",
            "Combined bending, shear and local compression is the equivalent stress check of clause 6.1.5 (G-3203).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-3203", "mechanical/G-3201", "mechanical/G-1201"),
        formula=_formula,
    )
)
