"""mechanical/R-4701 — Effective length and short column under axial load (IS 456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    BAR_STRENGTH,
    COLUMN_SHAPE,
    CUBE_STRENGTH,
    SCOPE_IS,
    check_range,
    column_shape,
    is456,
    sp24,
)

CALC_ID = "mechanical/R-4701"

_ENDS = {
    "fixed_fixed": 0.65,
    "fixed_hinged": 0.80,
    "hinged_hinged": 1.00,
    "sway_fixed_fixed": 1.20,
    "sway_fixed_partly": 1.50,
    "sway_hinged_fixed": 2.00,
    "cantilever": 2.00,
}


def _factor(top, foot, braced):
    """Effective length over length from the beam stiffness over the column stiffness at both ends."""

    def spare(turn):
        if braced:
            base = 2.0 - 2.0 * math.cos(turn) - turn * math.sin(turn)
            own = turn * (math.sin(turn) - turn * math.cos(turn)) / 4.0
            carried = turn * (turn - math.sin(turn)) / 4.0
            return (own + top * base) * (own + foot * base) - carried**2
        own, carried = turn * math.cos(turn) / 4.0, turn / 4.0
        return (own + top * math.sin(turn)) * (own + foot * math.sin(turn)) - carried**2

    low, high = 1e-3, 1.0
    # the expression starts at zero for no load, so step to its first change of sign
    end = 2.0 * math.pi if braced else math.pi
    steps = 2000
    start = 0.45 * end if braced else 0.02 * end
    last, sign = start, spare(start) > 0.0
    for k in range(1, steps + 1):
        point = start + (end - start) * k / steps
        if (spare(point) > 0.0) != sign:
            low, high = last, point
            break
        last = point
    else:
        return math.pi / end
    for _ in range(60):
        middle = (low + high) / 2.0
        if (spare(middle) > 0.0) == sign:
            low = middle
        else:
            high = middle
    return math.pi / high


def _formula(v, ctx):
    f, fy, length = v["concrete_strength"], v["yield_strength"], v["length"] * 1e3
    check_range("is456", f, fy, CALC_ID)
    area, _ = column_shape(v, CALC_ID)
    h = v["height"]
    b = h if v["width"] is None else v["width"]
    given = (v["top_column_stiffness"], v["top_beam_stiffness"], v["foot_column_stiffness"], v["foot_beam_stiffness"])
    result = {}
    if v["ends"] == "frame":
        if None in given:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: ends frame needs the stiffness of the columns and beams at the top and at the foot.",
                hint="Give I over length for each, summed over the members of the joint. For a fixed foot give a very large beam stiffness.",
            )
        braced = v["sway"] == "no"
        turn = 0.5 if braced else 1.5
        ratios = (turn * given[1] / given[0], turn * given[3] / given[2])
        factor = _factor(*ratios, braced)
        result["top_factor"] = 1.0 / (1.0 + ratios[0])
        result["foot_factor"] = 1.0 / (1.0 + ratios[1])
        if not braced and factor < 1.2:
            factor = 1.2
            ctx.warn(
                "least_length_governs", "The code asks for at least 1.2 times the length for a column that can sway."
            )
    else:
        if any(item is not None for item in given):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the stiffness values are only for ends frame.",
                hint="Leave them out, or choose ends frame.",
            )
        factor = _ENDS[v["ends"]]
    other = factor if v["cross_factor"] is None else v["cross_factor"]
    slim, slim_across = factor * length / h, other * length / b
    ecc, ecc_across = max(length / 500.0 + h / 30.0, 20.0), max(length / 500.0 + b / 30.0, 20.0)
    result.update(
        {
            "length_factor": factor,
            "effective_length": factor * length / 1e3,
            "slenderness": slim,
            "cross_slenderness": slim_across,
            "least_eccentricity": ecc,
            "cross_least_eccentricity": ecc_across,
        }
    )
    short = max(slim, slim_across) < 12.0
    if not short:
        ctx.warn("slender_column", "The column is slender (12 or more). Add the moments of mechanical/R-4705.")
    if length > 60.0 * min(b, h) * (1.0 + 1e-9):
        ctx.warn("column_too_long", "The length is above 60 times the shorter side.")
    if v["ends"] == "cantilever" and length > 100.0 * min(b, h) ** 2 / max(b, h) * (1.0 + 1e-9):
        ctx.warn("cantilever_too_long", "A column with a free end may be at most 100·b²/D long.")
    steel = v["steel_area"]
    if steel is not None:
        share = steel / area
        if share >= 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: steel_area must be below the area of the section.",
                hint="Give the area of all long bars.",
            )
        result["steel_ratio"] = 100.0 * share
        if not 0.008 * (1.0 - 1e-9) <= share <= 0.06 * (1.0 + 1e-9):
            ctx.warn(
                "steel_ratio_out_of_range",
                "The long bars must be 0.8 to 6 % of the section, and better not above 4 % where bars lap.",
            )
        near = ecc <= 0.05 * h * (1.0 + 1e-9) and ecc_across <= 0.05 * b * (1.0 + 1e-9)
        if short and near:
            strength = 0.4 * f * (area - steel) + 0.67 * fy * steel
            helix = (v["helix_diameter"], v["helix_pitch"], v["core_diameter"])
            if any(item is not None for item in helix):
                if None in helix:
                    raise CalcError(
                        "missing_input",
                        f"{CALC_ID}: a helix needs helix_diameter, helix_pitch and core_diameter.",
                        hint="Give all three, or none of them.",
                    )
                bar, pitch, core = helix
                if core >= min(b, h) or bar >= core:
                    raise CalcError(
                        "invalid_value",
                        f"{CALC_ID}: core_diameter must be below the size of the column.",
                        hint="Measure the core to the outside of the helix.",
                    )
                volume = math.pi * bar**2 / 4.0 * math.pi * (core - bar) / (math.pi * core**2 / 4.0 * pitch)
                needed = 0.36 * (area / (math.pi * core**2 / 4.0) - 1.0) * f / min(v["helix_strength"], 415.0)
                result.update({"helix_ratio": 100.0 * volume, "needed_helix_ratio": 100.0 * needed})
                if volume >= needed * (1.0 - 1e-9):
                    strength *= 1.05
                else:
                    ctx.warn("helix_too_weak", "The helix is too thin or too steep, so it adds no strength.")
                if pitch > min(75.0, core / 6.0) * (1.0 + 1e-9) or pitch < max(25.0, 3.0 * bar) * (1.0 - 1e-9):
                    ctx.warn(
                        "helix_pitch_out_of_range",
                        "The pitch must be at most 75 mm and a sixth of the core, and at least 25 mm and 3 bar diameters.",
                    )
            result["axial_strength"] = strength / 1e3
            if v["axial_force"] is not None:
                result["utilization"] = 100.0 * v["axial_force"] * 1e3 / strength
                if v["axial_force"] * 1e3 > strength * (1.0 + 1e-9):
                    ctx.warn("too_weak", "The axial force is above the strength of the column.")
        else:
            ctx.warn(
                "no_axial_formula",
                "The formula for axial load needs a short column whose least eccentricity is at most 0.05 of its size. Use mechanical/R-4703 with the least eccentricity.",
            )
    frame = (v["storey_load"], v["storey_drift"], v["storey_shear"], v["storey_height"])
    if any(item is not None for item in frame):
        if None in frame:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the stability index needs storey_load, storey_drift, storey_shear and storey_height.",
                hint="Give all four, or none of them.",
            )
        index = frame[0] * frame[1] / (frame[2] * frame[3] * 1e3)
        result["stability_index"] = index
        if index > 0.04 * (1.0 + 1e-9):
            ctx.warn(
                "storey_can_sway",
                "The stability index is above 0.04, so the columns of this storey count as columns that can sway.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Effective length and short column under axial load (IS 456)",
        version="1.0.0",
        summary="Effective length of a column from its ends or from the stiffness of the frame, slenderness, least eccentricity, and the axial strength of a short column, to IS 456:2000, clauses 25 and 39 and Annex E.",
        keywords=(
            "effective length",
            "short column",
            "slenderness",
            "minimum eccentricity",
            "helical reinforcement",
            "stability index",
            "no-sway",
            "sway",
            "IS 456",
            "印度规范",
            "计算长度",
            "轴心受压柱",
            "螺旋箍筋",
        ),
        inputs=(
            *COLUMN_SHAPE,
            positive("length", "Clear length of the column between its supports.", "m", "l"),
            Param(
                "ends",
                "How the ends are held. frame: from the stiffness of beams and columns. fixed_fixed to hinged_hinged: both ends cannot move sideways. sway_...: the first end turns as named and moves sideways, the other is fixed. sway_hinged_fixed is free to turn there.",
                kind="choice",
                choices=(
                    "frame",
                    "fixed_fixed",
                    "fixed_hinged",
                    "hinged_hinged",
                    "sway_fixed_fixed",
                    "sway_fixed_partly",
                    "sway_hinged_fixed",
                    "cantilever",
                ),
            ),
            Param(
                "sway",
                "For ends frame. no: walls or bracing stop the storey from moving sideways.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a building with shear walls or bracing",
            ),
            positive(
                "top_column_stiffness",
                "For ends frame: sum of I/length of the columns at the top joint, in the plane of height.",
                "mm**3",
                "K_c1",
                False,
            ),
            not_negative("top_beam_stiffness", "The same sum for the beams at the top joint.", "mm**3", "K_b1", False),
            positive("foot_column_stiffness", "The same sum for the columns at the foot.", "mm**3", "K_c2", False),
            not_negative("foot_beam_stiffness", "The same sum for the beams at the foot.", "mm**3", "K_b2", False),
            positive(
                "cross_factor",
                "Effective length over length in the direction of width. Left out: the same factor.",
                "1",
                "k_y",
                False,
            ),
            CUBE_STRENGTH,
            BAR_STRENGTH,
            positive("steel_area", "Area of all long bars, for the axial strength.", "mm**2", "A_sc", False),
            not_negative("axial_force", "Design axial force.", "kN", "P_u", False),
            positive("helix_diameter", "Diameter of the bar of a helix.", "mm", "φ_h", False),
            positive("helix_pitch", "Pitch of the helix.", "mm", "s_h", False),
            positive("core_diameter", "Diameter of the core to the outside of the helix.", "mm", "D_c", False),
            Param(
                "helix_strength",
                "Characteristic yield strength of the helix. At most 415 MPa counts.",
                unit="MPa",
                symbol="f_yh",
                default=415.0,
                default_reason="Fe 415, the most that counts",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "storey_load",
                "For the stability index: design axial load of all columns of the storey.",
                "kN",
                "ΣP",
                False,
            ),
            positive("storey_drift", "Elastic sideways movement of the storey, first order.", "mm", "Δ_u", False),
            positive("storey_shear", "Design sideways force on the storey.", "kN", "H_u", False),
            positive("storey_height", "Height of the storey.", "m", "h_s", False),
        ),
        outputs=(
            Output("length_factor", "Effective length over length.", "1", "k"),
            Output("effective_length", "Effective length in the plane of height.", "m", "l_ex"),
            Output("slenderness", "Effective length over height. Short below 12.", "1", "λ_x"),
            Output("cross_slenderness", "The same across, over width.", "1", "λ_y"),
            Output("least_eccentricity", "Least eccentricity in the direction of height.", "mm", "e_x"),
            Output("cross_least_eccentricity", "Least eccentricity in the direction of width.", "mm", "e_y"),
            Output("axial_strength", "Axial strength of the short column.", "kN", "P_R"),
            Output("utilization", "Axial force over strength.", "percent", "η"),
            Output("steel_ratio", "Long bars over the section.", "percent", "p"),
            Output("top_factor", "Value β_1 for the chart, at the top.", "1", "β_1"),
            Output("foot_factor", "Value β_2 for the chart, at the foot.", "1", "β_2"),
            Output("helix_ratio", "Volume of the helix over that of the core.", "percent", "ρ_h"),
            Output("needed_helix_ratio", "Smallest value of this ratio.", "percent", "ρ_min"),
            Output("stability_index", "Stability index of the storey. No sway up to 0.04.", "1", "Q"),
        ),
        formulas=(
            "l_ex = k·l, λ_x = l_ex/h, λ_y = k_y·l/b",
            "k = 0.65, 0.80, 1.00 for ends that stay in place; 1.20, 1.50, 2.00, 2.00 for the others",
            "frame: β = K_c/(K_c + m·K_b) at each end, m = 0.5 without sway, 1.5 with sway, g = (1 − β)/β",
            "No sway: (s/4 + g_1)·(s/4 + g_2) = (t/4)², k = π/u",
            "s = u·(sin u − u·cos u)/D_u, t = u·(u − sin u)/D_u, D_u = 2 − 2·cos u − u·sin u",
            "Sway: (u/(4·tan u) + g_1)·(u/(4·tan u) + g_2) = (u/(4·sin u))², k = π/u ≥ 1.2",
            "e_x = max(l/500 + h/30, 20 mm), e_y = max(l/500 + b/30, 20 mm)",
            "P_R = 0.4·f_ck·(A_g − A_sc) + 0.67·f_yk·A_sc for λ < 12 and e ≤ 0.05·h and 0.05·b",
            "Helix with ρ_h ≥ ρ_min: P_R times 1.05",
            "ρ_h = π·φ_h²·(D_c − φ_h)/(D_c²·s_h), ρ_min = 0.36·(A_g/A_c − 1)·f_ck/f_yh, A_c = π·D_c²/4",
            "Q = ΣP·Δ_u/(H_u·h_s), η = P_u/P_R, p = A_sc/A_g",
        ),
        assumptions=(
            "The beams are rigidly joined to the columns, and all columns of the storey buckle at the same time.",
        ),
        limitations=(
            SCOPE_IS,
            "For ends frame the length comes from the equations behind Figures 26 and 27, not from reading the charts. For the example of SP 24 the results are 0.73 and 1.24, where the charts give 0.73 and 1.25.",
            "The factors m for the turning of the beams come from SP 24. The code does not print them.",
            "A round column with bars has at least 6 bars, a rectangular one at least 4, all at least 12 mm thick and at most 300 mm apart.",
            "For the spacing of ties the least of the short side, 16 bar diameters and 300 mm counts (26.5.3.2).",
        ),
        sources=(
            is456("25.1 to 25.4", "Slenderness, limits and least eccentricity."),
            is456("39.3, 39.4", "Short column with axial load, and with a helix."),
            is456("Annex E", "Effective length and stability index."),
            sp24("Appendix D", "Equations behind the charts and an example."),
        ),
        related=(
            "mechanical/R-4703",
            "mechanical/R-4705",
            "mechanical/R-4501",
            "mechanical/R-4001",
        ),
        formula=_formula,
    )
)
