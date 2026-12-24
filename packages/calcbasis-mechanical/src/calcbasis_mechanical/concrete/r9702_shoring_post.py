"""mechanical/R-9702 — Post of a formwork shoring tower: strength and stability (GB 50666)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..foundations._gb import not_negative, positive
from ..steel.g2302_gb_axial_stability import stability_factor
from ._prestress import gb50666

CALC_ID = "mechanical/R-9702"


def _formula(v, ctx):
    outer, wall = v["diameter"], v["wall_thickness"]
    inner = outer - 2.0 * wall
    if inner <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the wall is too thick for the tube.", hint="Both sizes are in mm."
        )
    area = math.pi * (outer**2 - inner**2) / 4.0
    inertia = math.pi * (outer**4 - inner**4) / 64.0
    section = 2.0 * inertia / outer
    radius = math.sqrt(inertia / area)
    f, fy, modulus = v["design_strength"], v["yield_strength"], 206000.0
    slim = v["buckling_length"] / radius
    if slim > 180.0 * (1.0 + 1e-9):
        ctx.warn("too_slender", "The slenderness is above 180. Add ties so that the free length gets shorter.")
    factor = stability_factor(slim / math.pi * math.sqrt(fy / modulus), "b")
    whole = v["dead_force"] + v["live_force"]
    over = v["importance"] * v["reuse_factor"]
    force = over * (1.35 * v["dead_force"] + 1.4 * v["live_factor"] * v["live_force"])
    coupler = v["head"] == "coupler"
    least = (100.0 if v["high_tower"] == "yes" else 50.0) if coupler else 0.0
    shift = max(v["eccentricity"], least)
    moment = force * shift / 1000.0 + over * 1.4 * v["live_factor"] * v["wind_moment"]
    euler = math.pi**2 * modulus * area / (1.1 * slim**2) / 1000.0
    if 0.8 * force >= euler:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the post buckles under this force. The formula has no answer.",
            hint="Shorten the free length or put the posts closer.",
        )
    pure = 1000.0 * force / (area * f)
    bent = 1e6 * moment / (1.15 * section * f)
    strength_use = 100.0 * (pure + bent)
    stable_use = 100.0 * (pure / factor + bent / (1.0 - 0.8 * force / euler))
    uses = [strength_use, stable_use]
    result = {}
    if coupler:
        limit = 10.0 if v["high_tower"] == "yes" else 12.0
        result.update({"coupler_limit": limit, "coupler_utilization": 100.0 * whole / limit})
        uses.append(result["coupler_utilization"])
        if whole > limit * (1.0 + 1e-9):
            ctx.warn(
                "coupler_overloaded",
                "The load of the post is above the limit for couplers. Put the posts closer or use adjustable heads.",
            )
    if max(uses[:2]) > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "too_weak", "The post is too weak. Shorten the free length, put the posts closer or take a stronger tube."
        )
    result.update(
        {
            "utilization": max(uses),
            "design_force": force,
            "design_moment": moment,
            "strength_utilization": strength_use,
            "stability_utilization": stable_use,
            "slenderness": slim,
            "stability_factor": factor,
            "area": area,
            "section_modulus": section,
            "turning_radius": radius,
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Post of a formwork shoring tower: strength and stability (GB 50666)",
        version="1.0.0",
        summary="Checks a steel tube post under formwork for axial force, the eccentric load of couplers, wind moment, slenderness and the load limit of coupler towers, to GB 50666 and GB 50017.",
        keywords=(
            "falsework",
            "shoring",
            "scaffold post",
            "tube and coupler",
            "ringlock",
            "stability",
            "eccentric load",
            "GB 50666",
            "模板支架",
            "高支模",
            "立杆",
            "扣件式钢管",
            "盘扣式",
            "稳定性",
            "满堂架",
        ),
        inputs=(
            positive(
                "dead_force",
                "Force in the post from form, tower, fresh concrete and bars, characteristic value.",
                "kN",
                "N_G",
            ),
            not_negative(
                "live_force",
                "Force in the post from people and tools, and from wind if it adds to the force, characteristic value.",
                "kN",
                "N_Q",
            ),
            Param(
                "head",
                "Top of the post: adjustable_head loads it in the centre, coupler hangs the beam on its side.",
                kind="choice",
                choices=("adjustable_head", "coupler"),
            ),
            Param(
                "high_tower",
                "The tower counts as a high or heavy one under the safety rules for construction.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="the safe choice",
            ),
            Param(
                "eccentricity",
                "Eccentricity of the load. A coupler counts with at least 50 mm, or 100 mm for a high tower.",
                unit="mm",
                symbol="e_0",
                default=0.0,
                default_reason="load in the centre",
                hard_min=0.0,
            ),
            Param(
                "wind_moment",
                "Moment in the post from wind between two ties, characteristic value.",
                unit="kN*m",
                symbol="M_w",
                default=0.0,
                default_reason="no wind on the post",
                hard_min=0.0,
            ),
            positive(
                "buckling_length",
                "Buckling length of the post. The code for the type of tower gives it from the lift height and the free length at the top.",
                "mm",
                "l_0",
            ),
            positive("diameter", "Outer diameter of the tube.", "mm", "D"),
            positive("wall_thickness", "Real thickness of the tube wall, after rust.", "mm", "t"),
            Param(
                "design_strength",
                "Design strength of the tube.",
                unit="MPa",
                symbol="f",
                default=205.0,
                default_reason="Q235 tube of scaffolds",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength of the tube.",
                unit="MPa",
                symbol="f_y",
                default=235.0,
                default_reason="Q235",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "importance",
                "Importance factor: 0.9 for normal towers and 1.0 for important ones.",
                unit="1",
                symbol="γ_0",
                default=1.0,
                default_reason="the safe value",
                hard_min=0.9,
            ),
            Param(
                "reuse_factor",
                "Factor for parts that were used before.",
                unit="1",
                symbol="γ_R",
                default=1.0,
                default_reason="new parts",
                hard_min=1.0,
            ),
            Param(
                "live_factor",
                "Factor of the live load in the combination.",
                unit="1",
                symbol="ψ_c",
                default=0.9,
                default_reason="least value of the code",
                hard_min=0.9,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "Largest of all checks.", "percent", "η"),
            Output("design_force", "Design force, with the factors for importance and reuse.", "kN", "N"),
            Output("design_moment", "Design moment, with the same factors.", "kN*m", "M"),
            Output("strength_utilization", "Check of the strength.", "percent", "η_1"),
            Output("stability_utilization", "Check of the stability.", "percent", "η_2"),
            Output("coupler_utilization", "Load of the post against the limit for couplers.", "percent", "η_3"),
            Output("coupler_limit", "Largest characteristic force with couplers.", "kN", "N_c"),
            Output("slenderness", "Slenderness.", "1", "λ"),
            Output("stability_factor", "Stability factor, class b.", "1", "φ"),
            Output("area", "Area of the tube.", "mm**2", "A"),
            Output("section_modulus", "Section modulus of the tube.", "mm**3", "W"),
            Output("turning_radius", "Radius of gyration.", "mm", "i"),
        ),
        formulas=(
            "N = γ_0·γ_R·(1.35·N_G + 1.4·ψ_c·N_Q)",
            "M = N·e + γ_0·γ_R·1.4·ψ_c·M_w, e = max(e_0, 50 or 100 mm) with couplers",
            "η_1 = N/(A·f) + M/(1.15·W·f)",
            "η_2 = N/(φ·A·f) + M/(1.15·W·f·(1 − 0.8·N/N_E)), N_E = π²·E·A/(1.1·λ²)",
            "λ = l_0/i ≤ 180",
            "N_G + N_Q ≤ N_c = 12 kN, or 10 kN for a high tower, with couplers",
        ),
        assumptions=(
            "The tube is welded and counts as class b of GB 50017.",
            "The moment is even over the length of the post, which is safe.",
        ),
        limitations=(
            "Follows GB 50666-2011 and GB 50017-2017. The code for the type of tower (JGJ 130 for couplers, JGJ/T 231 for ringlock) can give other buckling lengths and factors and must be met too.",
            "The stability of the whole tower, its overturning and the ground under it are separate checks (4.3.7, 4.3.11, 4.3.14).",
            "The slip of couplers is a separate check.",
        ),
        sources=(
            gb50666(
                "4.3.5 to 4.3.7, 4.3.12, 4.3.15, 4.3.16", "Load combination, eccentricity, load limit and slenderness."
            ),
            Source(
                title="GB 50017-2017, Standard for design of steel structures",
                publisher="Ministry of Housing and Urban-Rural Development of the PRC",
                license_status="method_cited",
                year=2017,
                section="7.2.1, 8.1.1, 8.2.1, appendix D",
                note="Strength and stability of a tube with axial force and moment, stability factor of class b.",
            ),
        ),
        related=(
            "mechanical/R-9701",
            "mechanical/L-9202",
            "mechanical/G-4202",
        ),
        formula=_formula,
    )
)
