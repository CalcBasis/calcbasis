"""mechanical/G-7143 — anchorage of a purlin roof under gravity load, AISI S100-16 I6.4.1."""

from __future__ import annotations

from math import cos, radians, sin

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, basis_param, s100

CALC_ID = "mechanical/G-7143"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, t, length = v["depth"], v["thickness"], v["span"] * 1e3
    angle = radians(v["roof_slope"])
    torsion = v["c2"] / 1000.0 * v["product_of_inertia"] / v["inertia"] * length / d
    torsion += v["c3"] * (v["shear_centre_distance"] + 0.25 * v["flange_width"]) * t / d**2
    down = v["c4"] * sin(angle)
    purlins, anchors = v["purlins"], v["anchors"]
    system = v["c5"] / 1000.0 * len(purlins) * E_STEEL * length * t**2 / d**2 / 1e3  # kN/mm
    panel = v["c6"] * length * v["panel_area"] / 1e3 * E_STEEL / 1e3  # kN
    forces, least = [0.0] * len(anchors), None
    total = 0.0
    for row in purlins:
        sign = row["facing"]
        if sign == 0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: facing must be 1 or -1. No result is returned.",
                hint="Enter 1 for a top flange that faces up the slope, -1 for one that faces down.",
            )
        p = v["c1"] * row["line_load"] * v["span"] * (torsion * sign * cos(angle) - down)
        total += p
        eff = [1.0 / (1.0 / a["stiffness"] + abs(a["position"] - row["position"]) * 1e3 / panel) for a in anchors]
        k = sum(eff) + system
        least = k if least is None else min(least, k)
        forces = [f + p * e / k for f, e in zip(forces, eff, strict=True)]
    need = {"ASD": 2.0, "LRFD": 1.0 / 0.75, "LSD": 1.0 / 0.70}[v["design_basis"]] * 20.0 * abs(total) / d
    if least < need:
        ctx.warn(
            "too_flexible",
            "The total stiffness at the worst purlin is below the required stiffness. Stiffen or add anchors.",
        )
    if total < 0.0:
        ctx.warn(
            "down_slope", "The roof pushes down the slope: the anchors must hold it against moving towards the eave."
        )
    worst = max(forces, key=abs)
    return {
        "anchor_force": worst,
        "anchor_force_sum": sum(forces),
        "roof_force": total,
        "least_stiffness": least,
        "required_stiffness": need,
        "stiffness_ratio": need / least,
        "system_stiffness": system,
        "torsion_factor": torsion,
        "slope_factor": down,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Anchorage forces and stiffness of a C- or Z-purlin roof under gravity load (AISI S100)",
        version="1.0.0",
        summary=(
            "Lateral force in the anchorage devices of a sloped purlin roof whose top flanges carry the panel, shared by "
            "the stiffness of anchors, panel and purlins, and the check of the total stiffness against the required one."
        ),
        keywords=(
            "purlin roof anchorage force",
            "anti-roll clip force Z-purlin",
            "AISI S100 I6.4.1 lateral restraint",
            "purlin bracing anchorage gravity load roof slope",
            "anchorage device stiffness purlin",
            "檩条 屋面体系 锚固力 抗倾覆",
            "Z形檩条 防侧倾 锚固装置 刚度",
            "AISI S100 檩条 侧向约束力 屋面坡度",
        ),
        inputs=(
            basis_param(),
            Param(
                "roof_slope",
                "Angle between the vertical and the web of the purlin.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param("span", "Span of the purlins.", unit="m", symbol="L", **_POS),
            Param("depth", "Depth of the purlin.", unit="mm", symbol="d", **_POS),
            Param("flange_width", "Width of the top flange.", unit="mm", symbol="b", **_POS),
            Param("thickness", "Thickness of the purlin.", unit="mm", symbol="t", **_POS),
            Param(
                "inertia",
                "Second moment of area of the full section about the axis square to the web.",
                unit="cm^4",
                symbol="I_x",
                **_POS,
            ),
            Param(
                "product_of_inertia",
                "Product of inertia of the full section. Zero for a C-section.",
                unit="cm^4",
                symbol="I_xy",
                default=0.0,
                default_reason="C-section.",
                hard_min=0.0,
            ),
            Param(
                "shear_centre_distance",
                "Distance from the shear centre to the middle of the web. Zero for a Z-section.",
                unit="mm",
                symbol="m",
                default=0.0,
                default_reason="Z-section.",
                hard_min=0.0,
            ),
            Param("panel_area", "Area of the roof panel per metre of width.", unit="mm^2/m", symbol="A_p", **_POS),
            Param(
                "purlins",
                "Purlin lines of the roof slope.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param("position", "Position along the slope.", unit="m", symbol="s_i"),
                    Param("line_load", "Vertical gravity load on the purlin.", unit="kN/m", symbol="w_i", hard_min=0.0),
                    Param(
                        "facing",
                        "1 for a top flange that faces up the slope, -1 for one that faces down.",
                        unit="1",
                        symbol="α_i",
                        whole=True,
                        hard_min=-1.0,
                        hard_max=1.0,
                        default=1.0,
                        default_reason="Usual for a sloped roof.",
                    ),
                ),
            ),
            Param(
                "anchors",
                "Anchorage devices along one line of anchorage.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param("position", "Position along the slope.", unit="m", symbol="s_j"),
                    Param("stiffness", "Lateral stiffness at the top of the web.", unit="kN/mm", symbol="K_a", **_POS),
                ),
            ),
            Param(
                "c1",
                "C1 of tables I6.4.1-1 to I6.4.1-3 for the roof and the place of the anchors.",
                unit="1",
                symbol="C_1",
                **_POS,
            ),
            Param("c2", "C2 of the same row.", unit="1", symbol="C_2", **_POS),
            Param("c3", "C3 of the same row.", unit="1", symbol="C_3", **_POS),
            Param("c4", "C4 of the same row.", unit="1", symbol="C_4", **_POS),
            Param("c5", "C5 of the same row.", unit="1", symbol="C_5", **_POS),
            Param("c6", "C6 of the same row.", unit="1", symbol="C_6", **_POS),
        ),
        outputs=(
            Output(
                "anchor_force",
                "Greatest force in one anchor, positive when it stops a movement up the slope.",
                "kN",
                "P_L",
            ),
            Output("anchor_force_sum", "Force in all anchors of the line.", "kN", "ΣP_L"),
            Output("roof_force", "Lateral force that all purlins bring in.", "kN", "ΣP_i"),
            Output("least_stiffness", "Total stiffness at the worst purlin.", "kN/mm", "K_tot"),
            Output("required_stiffness", "Required total stiffness.", "kN/mm", "K_req"),
            Output("stiffness_ratio", "Required over present stiffness.", "1", "K_req/K_tot"),
            Output("system_stiffness", "Stiffness of the roof without anchors.", "kN/mm", "K_sys", intermediate=True),
            Output("torsion_factor", "Share of the load that rolls the purlins.", "1", "τ", intermediate=True),
            Output("slope_factor", "Share of the load that pushes down the slope.", "1", "σ", intermediate=True),
        ),
        formulas=(
            "P_i = C_1·w_i·L·(α_i·τ·cos θ − σ), α_i = 1 (top flange facing up the slope) or −1",
            "τ = C_2/1000·I_xy·L/(I_x·d) + C_3·(m + 0.25·b)·t/d², σ = C_4·sin θ",
            "K_eff,ij = 1/(1/K_a + |s_i − s_j|/(C_6·L·A_p·E))",
            "K_sys = C_5/1000·N_p·E·L·t²/d²",
            "K_tot,i = Σ_j K_eff,ij + K_sys",
            "P_L,j = Σ_i P_i·K_eff,ij/K_tot,i",
            "K_req = Ω·20·|ΣP_i|/d (ASD, Ω = 2.00) or 20·|ΣP_i|/(φ·d)",
            "φ = 0.75 (LRFD), 0.70 (LSD)",
        ),
        assumptions=(
            "Loads are those of the design basis: service loads for ASD, factored loads for LRFD and LSD.",
            "All bays have the same span and section. Every bay has a line of anchorage.",
            "The panel carries the force from the purlins to the anchors. Its fasteners there need a check.",
            "The six coefficients are read by the user from the row of the specification that fits the roof.",
        ),
        limitations=(
            "At end bays and exterior frames P_i may not be below 80 % of the value with C2 to C4 of the other places: "
            "run both rows.",
            "The panel must also keep the top flange within span/360 between the lines of anchorage.",
            "For uplift, and for bracing without a panel, other rules apply (mechanical/G-7141, mechanical/G-7138).",
        ),
        sources=(s100("I6.4.1 and its commentary"),),
        related=("mechanical/G-7138", "mechanical/G-7141", "mechanical/G-7142", "mechanical/G-7305"),
        formula=_formula,
    )
)
