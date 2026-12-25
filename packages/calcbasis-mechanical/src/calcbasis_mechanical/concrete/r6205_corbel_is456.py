"""mechanical/R-6205 — Corbel (IS 456)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    CUBE_STRENGTH,
    SCOPE_IS,
    block,
    check_range,
    is456,
    is_shear,
    is_shear_limit,
)

CALC_ID = "mechanical/R-6205"


def _formula(v, ctx):
    f, fy, b, d = v["concrete_strength"], v["yield_strength"], v["width"], v["effective_depth"]
    check_range("is456", f, fy, CALC_ID)
    gap, high = v["load_distance"], v["height"]
    if d >= high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Both are measured at the face of the column.",
        )
    if gap >= d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load is not closer to the column than the effective depth, so this is a cantilever beam.",
            hint="Use mechanical/R-2701 and mechanical/R-2702.",
        )
    force, pull = v["force"] * 1e3, v["level_force"] * 1e3
    design = 0.87 * fy
    rules = block("is456", f, fy)
    moment = force * gap + pull * v["pull_height"]
    if moment > rules.moment(rules.limit * d, b, d):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the corbel is too shallow for its bending moment.",
            hint="Make it deeper or wider, or use stronger concrete.",
        )
    x = rules.solve(moment, b, d)
    arm = d - rules.centre * x
    bending = moment / arm
    tie = max(bending, 0.5 * force) + pull
    steel = tie / design
    stress = force / (b * d)
    top = is_shear_limit(f)
    own = is_shear(f, 100.0 * steel / (b * d))
    boosted = min(2.0 * d * own / gap, top)
    links = 0.87 * min(v["link_strength"], 415.0)
    by_shear = gap * b * max(stress - boosted, 0.0) / links
    result = {
        "arm": arm,
        "compression_depth": x,
        "bending_tie": bending / 1e3,
        "tie_force": tie / 1e3,
        "main_steel": steel,
        "steel_ratio": 100.0 * steel / (b * d),
        "level_links": max(0.5 * steel, by_shear, 0.4 * gap * b / links),
        "shear_links": by_shear,
        "link_zone": 2.0 * d / 3.0,
        "shear_stress": stress,
        "concrete_stress": own,
        "raised_stress": boosted,
        "stress_limit": top,
        "utilization": 100.0 * stress / top,
    }
    if stress > top * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The shear stress at the column is above the largest one. Make the corbel deeper or wider, or use stronger concrete.",
        )
    edge = v["edge_height"]
    if edge is not None and edge < 0.5 * high * (1.0 - 1e-9):
        ctx.warn("thin_edge", "At the outer edge of the bearing the corbel is less than half as deep as at the column.")
    given = v["steel_area"]
    if given is not None:
        result["steel_use"] = 100.0 * steel / given
        if steel > given * (1.0 + 1e-9):
            ctx.warn("bars_too_weak", "The given main bars are below the needed ones.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Corbel (IS 456)",
        version="1.0.0",
        summary="Main bars and level links of a short bracket on a column, with the check of its size and shear stress, to IS 456:2000, clauses 28 and 40.5.",
        keywords=(
            "corbel",
            "bracket",
            "short cantilever",
            "strut and tie",
            "horizontal links",
            "IS 456",
            "Indian standard",
            "印度规范",
            "牛腿",
            "柱牛腿",
            "水平箍筋",
        ),
        inputs=(
            positive("force", "Design vertical load on the corbel.", "kN", "F_u"),
            zero("level_force", "Design level force that pulls away from the column.", "kN", "H_u", "no level force"),
            positive("load_distance", "Distance from the line of the load to the face of the column.", "mm", "a_v"),
            Param(
                "pull_height",
                "Height of the level force above the main bars.",
                unit="mm",
                symbol="e_h",
                default=50.0,
                default_reason="cover, half a bar and the bearing plate",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("width", "Width of the corbel.", "mm", "b"),
            positive("height", "Height of the corbel at the face of the column.", "mm", "D"),
            positive("effective_depth", "Effective depth there.", "mm", "d"),
            positive("edge_height", "Height of the corbel at the outer edge of the bearing.", "mm", "h_e", False),
            CUBE_STRENGTH,
            Param(
                "yield_strength",
                "Characteristic yield strength of the main bars.",
                unit="MPa",
                symbol="f_y",
                default=500.0,
                default_reason="Fe 500",
                hard_min=250.0,
                hard_max=500.0,
            ),
            Param(
                "link_strength",
                "Characteristic yield strength of the links. At most 415 MPa counts.",
                unit="MPa",
                symbol="f_yv",
                default=415.0,
                default_reason="Fe 415, the most that counts",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("steel_area", "Area of the given main bars, for a check.", "mm**2", "A_g", False),
        ),
        outputs=(
            Output("main_steel", "Main bars at the top.", "mm**2", "A_s"),
            Output("level_links", "Level links in the upper part.", "mm**2", "A_h"),
            Output("utilization", "Shear stress over the largest one.", "percent", "η"),
            Output("tie_force", "Force of the main bars.", "kN", "T"),
            Output("bending_tie", "Part of it from the bending moment.", "kN", "T_m"),
            Output("arm", "Lever arm at the face of the column.", "mm", "z"),
            Output("compression_depth", "Depth of the neutral axis.", "mm", "x"),
            Output("steel_ratio", "Main bars over the section.", "percent", "p_t"),
            Output("shear_links", "Links that the shear stress needs.", "mm**2", "A_v"),
            Output("link_zone", "Depth from the main bars down over which the links are spread.", "mm", "l_w"),
            Output("shear_stress", "Shear stress at the face of the column.", "MPa", "τ_v"),
            Output("concrete_stress", "Shear strength of the concrete far from supports.", "MPa", "τ_c"),
            Output("raised_stress", "The same, raised for the close load.", "MPa", "τ_e"),
            Output("stress_limit", "Largest shear stress, Table 20.", "MPa", "τ_cmax"),
            Output("steel_use", "Needed over given main bars.", "percent", "η_s"),
        ),
        formulas=(
            "M = F_u·a_v + H_u·e_h = 0.36·f_ck·b·x·z, z = d − 0.42·x",
            "T = max(M/z, F_u/2) + H_u, A_s = T/(0.87·f_y), T_m = M/z",
            "τ_v = F_u/(b·d) ≤ τ_cmax, τ_e = min(2·d·τ_c/a_v, τ_cmax)",
            "A_v = a_v·b·(τ_v − τ_e)/(0.87·f_yv)",
            "A_h = max(A_s/2, A_v, 0.4·a_v·b/(0.87·f_yv)), l_w = 2·d/3",
        ),
        assumptions=(
            "The section at the face of the column holds the moment as a strut and a tie, with the concrete block of Annex G.",
        ),
        limitations=(
            SCOPE_IS,
            "The load must be closer to the column than the effective depth.",
            "The main bars need a welded cross bar or a loop at the front, and the bearing must not reach past the straight part (28.2.2).",
            "Bearings that hold back movement pull on the corbel. Enter this pull as level_force.",
            "Check the pressure under the bearing too.",
        ),
        sources=(
            is456("28", "Corbels."),
            is456("40.5.1 and 40.5.2", "Shear strength close to a support."),
            is456("Annex G and Tables 19, 20", "Bending and shear stress."),
        ),
        related=(
            "mechanical/R-6201",
            "mechanical/R-6202",
            "mechanical/R-2702",
            "mechanical/R-4701",
        ),
        formula=_formula,
    )
)
