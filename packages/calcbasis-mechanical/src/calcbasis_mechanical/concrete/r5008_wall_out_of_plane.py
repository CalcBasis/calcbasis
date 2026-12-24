"""mechanical/R-5008 — Wall bent out of its plane (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._concrete import stability
from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
)
from ._column import extra_eccentricity, section_of, solve

CALC_ID = "mechanical/R-5008"


def _formula(v, ctx):
    part = section_of(
        {**v, "width": 1000.0, "height": v["thickness"], "tension_cover": v["cover"], "compression_cover": None},
        CALC_ID,
    )
    t, h0, force = v["thickness"], part.h0, v["force"] * 1000.0
    slender = v["storey_height"] * 1000.0 * v["height_factor"] / t
    factor = stability(slender)
    if factor is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall is too slender, {slender:.4g} times its thickness.",
            hint="Make the wall thicker. Table 6.2.15 ends at 50.",
        )
    extra = extra_eccentricity(t)
    first = v["moment"] * 1e6 / force
    curve = min(0.5 * part.fc * 1000.0 * t / force, 1.0)
    raised = 1.0 + slender**2 * curve / (1300.0 * (first + extra) / h0)
    start = raised * first + extra

    def spare(area):
        found = part.strength(force, area, area)
        return -1.0 if found is None else found[0] - force * start

    most = 0.02 * 1000.0 * t
    if spare(most) < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: even 2 % of bars at each face would not carry this load.",
            hint="Make the wall thicker or use stronger concrete.",
        )
    by_bending = 0.0 if spare(0.0) >= 0.0 else solve(spare, 0.0, most)
    by_force = max(force / (0.9 * factor) - part.fc * 1000.0 * t, 0.0) / part.fy / 2.0
    area = max(by_bending, by_force)
    result = {
        "face_steel": area,
        "steel_ratio": 100.0 * 2.0 * area / (1000.0 * t),
        "bending_steel": by_bending,
        "force_steel": by_force,
        "design_moment": raised * v["moment"],
        "moment_factor": raised,
        "extra_eccentricity": extra,
        "slenderness": slender,
        "stability_factor": factor,
        "axial_ratio": force / (part.fc * 1000.0 * t),
    }
    if v["given_steel"] is not None:
        result["utilization"] = 100.0 * area / v["given_steel"]
        if v["given_steel"] < area * (1.0 - 1e-9):
            ctx.warn("too_little_steel", "The bars at each face are too few.")
    if area == 0.0:
        ctx.warn(
            "smallest_steel_enough", "The concrete alone carries this load. The smallest bars of R-5105 are enough."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wall bent out of its plane (GB/T 50010)",
        version="1.0.0",
        summary="Upright bars of a concrete wall under axial force and a moment across its thickness, for one metre of wall, with the check as a member in pure compression, to GB/T 50010, 6.2.15 and 6.2.17.",
        keywords=(
            "shear wall",
            "out-of-plane bending",
            "wall",
            "eccentric compression",
            "upright bars",
            "GB 50010",
            "剪力墙",
            "平面外",
            "偏心受压",
            "墙肢",
            "竖向钢筋",
        ),
        inputs=(
            positive("force", "Design axial compression per metre of wall.", "kN/m", "N"),
            not_negative(
                "moment",
                "Design moment across the thickness, per metre of wall, from the first-order analysis.",
                "kN*m/m",
                "M_0",
            ),
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            positive("storey_height", "Clear height of the storey.", "m", "H"),
            Param(
                "height_factor",
                "Effective height over the clear height.",
                unit="1",
                symbol="k_h",
                default=1.0,
                default_reason="held at top and bottom, the ends free to turn",
                hard_min=0.5,
                hard_max=2.0,
            ),
            positive("cover", "Distance from the face to the centre of the upright bars.", "mm", "a_s"),
            CONCRETE_GRADE,
            BARS,
            positive("given_steel", "Upright bars at one face, for a check.", "mm**2/m", "a_g", False),
        ),
        outputs=(
            Output("face_steel", "Upright bars that each face needs.", "mm**2/m", "a_f"),
            Output("utilization", "Needed bars over the given bars.", "percent", "η"),
            Output("steel_ratio", "Bars of both faces over the section.", "percent", "ρ"),
            Output("bending_steel", "Bars at each face for force and moment.", "mm**2/m", "a_M"),
            Output(
                "force_steel",
                "Bars at each face for the force alone, with the wall as a slender member.",
                "mm**2/m",
                "a_N",
            ),
            Output("design_moment", "Moment with the second-order effect.", "kN*m/m", "M"),
            Output("moment_factor", "Factor on the moment.", "1", "η_ns"),
            Output("extra_eccentricity", "Extra eccentricity.", "mm", "e_a"),
            Output("slenderness", "Effective height over the thickness.", "1", "λ_t"),
            Output("stability_factor", "Factor for slender members in pure compression.", "1", "φ"),
            Output("axial_ratio", "Axial force over the strength of the concrete.", "1", "n"),
        ),
        formulas=(
            "λ_t = k_h·H/t",
            "η_ns = 1 + λ_t²·ζ_c/(1300·(M_0/N + e_a)/h_0), ζ_c = 0.5·f_c·t/N ≤ 1",
            "M = η_ns·M_0, e_i = M/N + e_a, e_a = max(20 mm, t/30)",
            "N ≤ α_1·f_c·x + f_y·a_M − σ_s·a_M",
            "N·(e_i + t/2 − a_s) ≤ α_1·f_c·x·(h_0 − x/2) + f_y·a_M·(h_0 − a_s), h_0 = t − a_s",
            "x < 2·a_s: N·(e_i − t/2 + a_s) ≤ f_y·a_M·(h_0 − a_s)",
            "N ≤ 0.9·φ·(f_c·t + 2·f_y·a_N)",
            "a_f = max(a_M, a_N), ρ = 2·a_f/t, η = a_f/a_g",
            "n = N/(f_c·t)",
        ),
        assumptions=(
            "One metre of the wall counts as a rectangular column with the same bars at both faces.",
            "The code lets walls go without the factor on the moment (6.2.4). It is used here, because walls are slender across their thickness.",
        ),
        limitations=(
            SCOPE,
            "Without an earthquake. The smallest bars of a wall come from R-5105 and can govern.",
            "A strip of a wall beside an opening or under a beam carries more than the mean force. Enter the values of that strip.",
            "For a basement wall under earth pressure use C-5402.",
        ),
        sources=(
            gb50010("6.2.17", "Axial force and moment."),
            gb50010("6.2.15", "Pure compression with the factor for slender members."),
            gb50010("6.2.4 and 6.2.5", "Second-order moment and extra eccentricity."),
        ),
        related=(
            "mechanical/R-5007",
            "mechanical/R-5105",
            "mechanical/R-4104",
        ),
        formula=_formula,
    )
)
