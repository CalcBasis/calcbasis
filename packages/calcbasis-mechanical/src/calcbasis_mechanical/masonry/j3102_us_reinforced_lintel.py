"""mechanical/J-3102 — reinforced masonry lintel by working stresses (US manual, 1992)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import (
    PSI,
    US_LOADS,
    US_SCOPE,
    US_STEEL_MODULUS,
    US_STEEL_STRESS,
    US_STRENGTH,
    root_stress,
    tm5809,
    us_cracked,
    us_cracked_inertia,
    us_flexure_stress,
    us_modulus,
    us_rise,
    us_shear_stress,
    wrong,
)

CALC_ID = "mechanical/J-3102"


_SPREAD = 2.0 * math.tan(math.radians(30.0))  # a point load spreads at 60 degrees to the level


def _formula(v, ctx):
    span, width, depth = v["span"], v["width"], v["effective_depth"]
    if depth >= v["lintel_depth"]:
        raise wrong(CALC_ID, "the bars lie below the lintel.", "effective_depth must be less than lintel_depth.")
    apex = 0.5 * span
    level = v["wall_height"] if v["floor_height"] is None else v["floor_height"]
    floors = v["dead_load"] + v["live_load"]
    arch = v["ends_held"] == "yes" and v["wall_height"] >= apex and (floors == 0.0 or level >= apex)
    dead, live = v["lintel_weight"], 0.0
    peak = 0.0  # of the triangle, in kN/m
    if arch:
        peak = v["wall_weight"] * apex
    else:
        dead += v["wall_weight"] * v["wall_height"] + v["dead_load"]
        live = v["live_load"]
    base = _SPREAD * v["point_height"]
    left = max(0.0, apex + v["point_offset"] - 0.5 * base)
    right = min(span, apex + v["point_offset"] + 0.5 * base)
    band = v["point_load"] / base if right > left else 0.0
    if band == 0.0:
        left = right = 0.0

    def loads(x: float) -> tuple[float, float]:
        """Load from the left end to x, and its moment about x."""
        part = min(max(x - left, 0.0), right - left)
        near, far = min(x, apex), max(0.0, x - apex)
        total = (dead + live) * x + band * part
        about = (dead + live) * x**2 / 2.0 + band * part * (x - left - part / 2.0)
        rising = peak * near**2 / span
        total += rising + peak * (far - far**2 / span)
        about += rising * (x - 2.0 * near / 3.0) + peak * (far**2 / 2.0 - far**3 / (3.0 * span))
        return total, about

    whole, about = loads(span)
    start = about / span
    shear = max(start, whole - start)
    low, high = 0.0, span
    for _ in range(80):
        middle = 0.5 * (low + high)
        if loads(middle)[0] < start:
            low = middle
        else:
            high = middle
    moment = start * low - loads(low)[1]

    strength, rise = v["masonry_strength"], us_rise(v)
    modulus = us_modulus(strength)
    modular = US_STEEL_MODULUS / modulus
    k, j, factor = us_cracked(modular * v["steel_area"] / (width * depth))
    masonry = factor * us_flexure_stress(strength) * rise * width * depth**2 / 1e6
    steel = US_STEEL_STRESS * rise * v["steel_area"] * j * depth / 1e6
    stress, allowed = 1000.0 * shear / (width * depth), us_shear_stress(strength) * rise
    if v["bearing_length"] < 203.2 * (1.0 - 1e-9):
        ctx.warn("short_support", "The manual wants a support of at least 8 inch.")
    bearing = 2000.0 * shear / (v["bearing_length"] * width)

    gross = width * v["lintel_depth"] ** 3 / 12.0
    cracking = root_stress(strength, 2.5) * 2.0 * gross / v["lintel_depth"] / 1e6
    cracked = us_cracked_inertia(width, depth, v["steel_area"], modular, k, None)
    share = 1.0 if moment <= cracking else (cracking / moment) ** 3
    inertia = min(gross, share * gross + (1.0 - share) * cracked)

    def at_middle(a: float, b: float) -> float:
        """Deflection of the middle for a load of 1 kN/m from a to b in the left half, times 48·E·I."""
        return 1.5 * span**2 * (b**2 - a**2) - (b**4 - a**4)

    bent = band * (at_middle(min(left, apex), min(right, apex)))
    bent += band * at_middle(min(span - right, apex), min(span - left, apex))
    stiffness = modulus * inertia / 1e9  # kN*m²
    live_part = live * span**4 * 5.0 / 384.0 / stiffness + bent / (48.0 * stiffness)
    dead_part = (5.0 * dead * span**4 / 384.0 + peak * span**4 / 120.0) / stiffness
    deflection = 1000.0 * (live_part + 3.0 * dead_part)
    allowed_deflection = min(1000.0 * span / 600.0, 7.62)

    resistance = min(masonry, steel)
    out = {
        "moment": moment,
        "moment_resistance": resistance,
        "masonry_moment": masonry,
        "steel_moment": steel,
        "shear": shear,
        "shear_stress": stress,
        "allowed_shear": allowed,
        "bearing_stress": bearing,
        "deflection": deflection,
        "allowed_deflection": allowed_deflection,
        "arch": float(arch),
    }
    limit = allowed
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("shear_steel_needed", "The masonry alone does not carry the shear, so steel must carry all of it.")
        limit = min(root_stress(strength, 3.0), 120.0 * PSI) * rise
        out["shear_steel"] = 1e6 * shear / (US_STEEL_STRESS * rise * depth)
    use = max(
        moment / resistance,
        stress / limit,
        bearing / (min(0.25 * strength, 900.0 * PSI) * rise),
        deflection / allowed_deflection,
    )
    if use > 1.0:
        ctx.warn("overloaded", "At least one check of the lintel is not met.")
    return {"utilization": use, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced masonry lintel by working stresses (US manual, 1992)",
        version="1.0.0",
        summary="Lintel of grouted masonry over an opening: load from the wall with or without an arch above, bending, shear, bearing and long-term deflection.",
        keywords=(
            "lintel",
            "arching",
            "triangular load",
            "deflection",
            "过梁",
            "三角形荷载",
            "挠度",
            "起拱作用",
            "masonry",
            "砌体结构",
            "TM 5-809-3",
            "CMU",
            "concrete block",
        ),
        inputs=(
            Param(
                "span",
                "Span between the centres of the supports: the opening and 8 inch.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Real width of the lintel.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "lintel_depth",
                "Whole depth of the lintel.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_depth",
                "Top of the lintel to the centre of the bars.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_area",
                "Area of the lower bars.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            US_STRENGTH,
            Param("lintel_weight", "Weight of the lintel.", unit="kN/m", symbol="w_b", hard_min=0.0),
            Param(
                "wall_weight",
                "Weight of the wall above for each area of its face.",
                unit="kPa",
                symbol="w_w",
                hard_min=0.0,
            ),
            Param("wall_height", "Height of the wall above the lintel.", unit="m", symbol="H", hard_min=0.0),
            Param(
                "ends_held",
                "yes: the wall runs on at both ends, away from corners and joints and not in stacked bond, so an arch can form.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the safe side",
            ),
            Param(
                "dead_load",
                "Uniform dead load from a floor or a roof.",
                unit="kN/m",
                symbol="w_d",
                required=False,
                default=0.0,
                default_reason="no floor on the wall",
                hard_min=0.0,
            ),
            Param(
                "live_load",
                "Uniform live load from a floor or a roof.",
                unit="kN/m",
                symbol="w_l",
                required=False,
                default=0.0,
                default_reason="no floor on the wall",
                hard_min=0.0,
            ),
            Param(
                "floor_height",
                "Height of these loads above the lintel. Without it they lie on top of the wall.",
                unit="m",
                symbol="h_f",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "point_load",
                "Point load above the lintel, taken as a live load.",
                unit="kN",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="no point load",
                hard_min=0.0,
            ),
            Param(
                "point_height",
                "Height of the point load above the lintel.",
                unit="m",
                symbol="h_p",
                required=False,
                default=1.0,
                default_reason="only used with a point load",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "point_offset",
                "Point load to the middle of the lintel.",
                unit="m",
                symbol="x_p",
                required=False,
                default=0.0,
                default_reason="over the middle",
                hard_min=0.0,
            ),
            Param(
                "bearing_length",
                "Length of each support.",
                unit="mm",
                symbol="l_b",
                required=False,
                default=203.2,
                default_reason="8 inch, the least length",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            US_LOADS,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("moment", "Largest moment.", "kN*m", "M"),
            Output("moment_resistance", "Allowable moment, the smaller of steel and masonry.", "kN*m", "M_r"),
            Output("masonry_moment", "Allowable moment of the masonry.", "kN*m", "M_rm"),
            Output("steel_moment", "Allowable moment of the steel.", "kN*m", "M_rs"),
            Output("shear", "Largest shear.", "kN", "V"),
            Output("shear_stress", "Shear stress.", "MPa", "f_v"),
            Output("allowed_shear", "Allowable shear stress without shear steel.", "MPa", "F_v"),
            Output(
                "shear_steel",
                "Upright shear steel for each metre, where it is needed: it carries all the shear.",
                "mm**2/m",
                "A_v",
            ),
            Output("bearing_stress", "Largest bearing stress, with a triangular spread.", "MPa", "f_br"),
            Output("deflection", "Deflection with three times the part from dead load.", "mm", "Δ"),
            Output("allowed_deflection", "Allowable deflection.", "mm", "δ_a"),
            Output(
                "arch", "1: only the triangle of wall below the arch rests on the lintel. 0: all of it does.", "1", "a"
            ),
        ),
        formulas=(
            "triangle under an arch: W = w_w·L²/4, M = w_b·L²/8 + W·L/6",
            "M_rm = F_b·k·j·b·d²/2, M_rs = F_s·A_s·j·d",
            "f_v = V/(b·d) ≤ F_v, f_br = 2·V/(l_b·b)",
            "Δ = Δ_live + 3·Δ_dead ≤ min(L/600, 0.3 in)",
        ),
        assumptions=(
            "Simple beam. All cells of the lintel are grouted.",
            "An arch forms if the ends are held and the wall and the floor loads reach above the tip of the 45 degree triangle. Floor loads then pass the lintel by.",
            "A point load spreads at 60 degrees to the level into a uniform load.",
            "The largest moment is found along the span. The manual adds the moments at the middle, which gives almost the same.",
            "The rise for wind or an earthquake does not apply to the deflection.",
        ),
        limitations=(
            US_SCOPE,
            "The lintel weight is part of the input, and the wall weight counts from its top edge.",
            "Twisting is not covered.",
            "The manual asks for at least one No. 4 bar over each opening.",
        ),
        sources=(
            tm5809(
                "Chapter 8, equations 8-1 to 8-6, Figure 8-1",
                "Loads, effective moment of inertia, long-term deflection and bearing.",
            ),
            tm5809("5-4, 5-5, Table 5-7", "Bending and shear with the allowable stresses."),
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Beam",
                note="Shear, moment and deflection of a simple beam with a partial uniform load and a triangular load.",
            ),
        ),
        related=(
            "mechanical/J-3101",
            "mechanical/J-3001",
            "mechanical/J-3601",
        ),
        formula=_formula,
    )
)
