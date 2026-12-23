"""mechanical/G-7130 — spacing of connectors in built-up cold-formed sections, AISI S100-16 I1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, basis_param, s100

CALC_ID = "mechanical/G-7130"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _need(v, *names):
    for name in names:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for this member. No result is returned.",
                hint=f"Enter {name}.",
            )


def _beam(v, ctx):
    _need(v, "span", "row_distance", "connector_tension", "shear_centre_distance")
    line, load, bearing = v["line_load"], v["concentrated_load"], v["bearing_length"]
    if line is None and load is None:
        _need(v, "line_load")
    g, strength, m = v["row_distance"], v["connector_tension"] * 1e3, v["shear_centre_distance"]
    intensity = 3.0 * line if line is not None else 0.0
    if load is not None:
        _need(v, "bearing_length")
        intensity = max(intensity, load * 1e3 / bearing)
    limits = {"span_limit": v["span"] / 6.0, "force_limit": 2.0 * g * strength / (m * intensity)}
    out = limits | {"greatest_spacing": min(limits.values()), "design_intensity": intensity}
    if load is not None and v["spacing"] is not None and bearing < v["spacing"]:
        out["connector_force"] = load * m / (2.0 * g)
        if out["connector_force"] * 1e3 > strength * (1 + 1e-9):
            ctx.warn("connector_exceeded", "The connectors nearest to the load are not strong enough.")
        out["greatest_spacing"] = limits["span_limit"]
        if line is not None:
            out["greatest_spacing"] = min(limits["span_limit"], 2.0 * g * strength / (m * 3.0 * line))
    return out


def _column(v, ctx):
    _need(v, "overall_slenderness", "part_radius", "spacing", "governing_slenderness")
    local = v["spacing"] / v["part_radius"]
    modified = math.hypot(v["overall_slenderness"], local)
    governing = max(v["governing_slenderness"], modified)
    out = {
        "modified_slenderness": modified,
        "greatest_spacing": 0.5 * v["governing_slenderness"] * v["part_radius"],
        "part_slenderness": local,
    }
    if v["axial_strength"] is not None:
        out["connector_force"] = 0.025 * v["axial_strength"]
    if v["member_width"] is not None:
        out["end_length"] = 1.5 * v["member_width"]
    if modified > v["governing_slenderness"]:
        ctx.warn(
            "modified_governs",
            f"The modified slenderness {governing:.0f} is the largest. Use it for the column strength.",
        )
    return out


def _plate(v, ctx):
    _need(v, "plate_thickness", "plate_stress", "yield_strength", "free_width")
    t, w = v["plate_thickness"], v["free_width"]
    alpha = 1.67 if v["design_basis"] == "ASD" else 1.0
    root = math.sqrt(E_STEEL / v["yield_strength"])
    floor = (1.11 if w / t < 0.50 * root else 1.33) * t * root
    limits = {
        "column_buckling_limit": 1.5 * t * math.sqrt(E_STEEL / (alpha * v["plate_stress"])),
        "edge_buckling_limit": max(3.0 * w, floor),
    }
    if v["shear_flow"] is not None:
        _need(v, "connector_shear")
        limits["shear_limit"] = v["connector_shear"] * 1e3 / v["shear_flow"]
    else:
        ctx.warn("shear_not_checked", "The shear flow is not given, so the strength of the connectors is not checked.")
    return limits | {"greatest_spacing": min(limits.values())}


def _formula(v, ctx):
    out = {"back_to_back_beam": _beam, "two_part_column": _column, "cover_plate": _plate}[v["member"]](v, ctx)
    if v["spacing"] is not None:
        out["utilisation"] = v["spacing"] / out["greatest_spacing"]
        if out["utilisation"] > 1.0 and not math.isclose(out["utilisation"], 1.0, rel_tol=1e-9):
            ctx.warn("spacing_too_large", f"The spacing is {out['utilisation']:.2f} times the greatest spacing.")
    return out


def _opt(name, text, unit, symbol):
    return Param(name, text, unit=unit, symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Built-up cold-formed section: spacing of screws or welds (AISI S100)",
        version="1.0.0",
        summary=(
            "Greatest spacing of the connectors in a beam of two back-to-back C-sections, in a column of two parts with its "
            "modified slenderness, and under a cover plate in compression."
        ),
        keywords=(
            "back-to-back C-section screw spacing",
            "built-up cold-formed I-section connection spacing",
            "modified slenderness ratio built-up column (KL/r)m",
            "double stud screw spacing",
            "cover plate fastener spacing compression",
            "冷弯型钢 双肢拼合 螺钉间距",
            "双C型钢 背对背 组合梁 连接间距",
            "拼合立柱 换算长细比 AISI S100",
        ),
        inputs=(
            basis_param(),
            Param(
                "member",
                "Beam of two C-sections back to back, column of two parts in contact, or a plate in compression on another "
                "part.",
                kind="choice",
                choices=("back_to_back_beam", "two_part_column", "cover_plate"),
            ),
            _opt("spacing", "Spacing of the connectors along the member, to check it.", "mm", "s"),
            _opt("span", "Span of the beam.", "mm", "L"),
            _opt("row_distance", "Distance between the upper and the lower row of connectors.", "mm", "g"),
            _opt("connector_tension", "Available tension strength of one connection.", "kN", "T_s"),
            _opt(
                "shear_centre_distance", "Distance from the shear centre of one C to the middle of its web.", "mm", "m"
            ),
            _opt("line_load", "Uniform load on the beam.", "kN/m", "w"),
            _opt("concentrated_load", "Concentrated load or reaction.", "kN", "P_s"),
            _opt("bearing_length", "Bearing length of that load.", "mm", "N"),
            _opt("overall_slenderness", "KL/r of the whole column about the axis of the built-up section.", "1", "λ_o"),
            _opt("governing_slenderness", "Largest KL/r of the built-up column.", "1", "λ_g"),
            _opt("part_radius", "Least radius of gyration of one part.", "mm", "r_i"),
            _opt("axial_strength", "Available strength of the column.", "kN", "P_a"),
            _opt("member_width", "Largest width of the column.", "mm", "B"),
            _opt("plate_thickness", "Thickness of the cover plate.", "mm", "t"),
            _opt("plate_stress", "Compressive stress in the plate.", "MPa", "f_c"),
            _opt("yield_strength", "Yield strength of the plate.", "MPa", "F_y"),
            _opt("free_width", "Flat width of the narrowest unstiffened part next to the connectors.", "mm", "w_f"),
            _opt("shear_flow", "Shear per length between the plate and the member.", "kN/m", "q_v"),
            _opt("connector_shear", "Available shear strength of the connectors at one place.", "kN", "V_s"),
        ),
        outputs=(
            Output("greatest_spacing", "Greatest spacing of the connectors.", "mm", "s_max"),
            Output("utilisation", "Spacing over the greatest spacing.", "1", "U"),
            Output("connector_force", "Force on one connector at a load or in a column.", "kN", "T_r"),
            Output("modified_slenderness", "Modified slenderness of the column.", "1", "λ_m"),
            Output("end_length", "Length at each end with connectors at most 4 diameters apart.", "mm", "L_e"),
            Output("span_limit", "Limit L/6.", "mm", "s_1", intermediate=True),
            Output("force_limit", "Limit from the tension in the connectors.", "mm", "s_2", intermediate=True),
            Output("design_intensity", "Load per length for the connectors.", "kN/m", "q", intermediate=True),
            Output("part_slenderness", "Slenderness of one part between connectors.", "1", "λ_i", intermediate=True),
            Output("shear_limit", "Limit from the shear between the parts.", "mm", "s_a", intermediate=True),
            Output(
                "column_buckling_limit",
                "Limit from buckling of the plate between connectors.",
                "mm",
                "s_b",
                intermediate=True,
            ),
            Output("edge_buckling_limit", "Limit from the free edge.", "mm", "s_c", intermediate=True),
        ),
        formulas=(
            "s_max = min(L/6, 2·g·T_s/(m·q)), q = max(3·w, P_s/N)",
            "T_r = P_s·m/(2·g) if N < s",
            "λ_m = √(λ_o² + (s/r_i)²), s/r_i ≤ 0.5·λ_g",
            "T_r = 0.025·P_a (column)",
            "s_a = V_s/q_v, s_b = 1.5·t·√(E/(α·f_c)), α = 1.67 (ASD), 1.0 (LRFD, LSD)",
            "s_c = 3·w_f, not below 1.11·t·√(E/F_y) for w_f/t < 0.50·√(E/F_y), else 1.33·t·√(E/F_y)",
        ),
        assumptions=(
            "Forces and strengths follow the same design basis. E = 203 000 MPa.",
            "The connectors of a beam have the same spacing over its whole length.",
            "If the bearing length is below the spacing, the connectors nearest to the load take T_r.",
        ),
        limitations=(
            "The modified slenderness is needed only if the buckling shape puts shear into the connectors.",
            "Column ends need a weld as long as the member is wide, or connectors at most 4 diameters apart over 1.5 "
            "times the width.",
            "Sheathing that carries no load has no such limits.",
        ),
        sources=(s100("I1.1 to I1.3"),),
        related=("mechanical/G-7118", "mechanical/G-7119", "mechanical/G-7120", "mechanical/G-7128"),
        formula=_formula,
    )
)
