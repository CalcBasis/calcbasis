"""mechanical/B-404 — net area of a plate with staggered holes, EN 1993-1-1 6.2.2.2 (s²/4p rule)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en1993 import EN_1993_1_1_2005

CALC_ID = "mechanical/B-404"


def _formula(v, ctx):
    b, t, d0 = v["plate_width"], v["plate_thickness"], v["hole_diameter"]
    n1, n2 = v["holes_straight"], v["holes_zigzag"]
    s, p = v["stagger"], v["gauge"]
    if abs(n1 - round(n1)) > 1e-9 or abs(n2 - round(n2)) > 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the numbers of holes must be whole numbers.",
            hint="Count the holes in the cross-section and on the zig-zag line.",
        )
    n1, n2 = round(n1), round(n2)
    straight = t * n1 * d0
    zigzag = t * (n2 * d0 - (n2 - 1) * s**2 / (4.0 * p)) if n2 >= 2 else 0.0
    if zigzag < 0.0:
        ctx.warn(
            "zigzag_path_not_critical",
            "The stagger is so large against the gauge that the s²/4p allowance exceeds the holes on the "
            "zig-zag line. That line is not a critical section; its deduction is taken as zero.",
        )
        zigzag = 0.0
    if n2 >= 2 and n1 == 0:
        ctx.warn(
            "no_holes_in_straight_section",
            "holes_straight is 0 although the zig-zag line passes through holes: a straight cross-section "
            "through any one of them contains at least that hole. Check holes_straight.",
        )
    deduction = max(straight, zigzag)
    gross = b * t
    net = gross - deduction
    if net <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the holes take up the whole width; no net area remains.",
            hint="Check the plate width, hole diameter and numbers of holes.",
        )
    if zigzag > straight:
        ctx.warn("zigzag_governs", "The zig-zag path governs the net area.")
    out = {
        "gross_area": gross,
        "straight_deduction": straight,
        "zigzag_deduction": zigzag,
        "net_area": net,
        "net_ratio": net / gross,
    }
    f_u, gamma = v["ultimate_strength"], v["partial_factor"]
    if f_u is not None:
        out["net_section_resistance"] = 0.9 * net * f_u / gamma / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Net area with staggered holes (EN 1993-1-1, s²/4p)",
        version="1.1.0",
        summary=(
            "Works out the net area of a plate with staggered holes by EN 1993-1-1 6.2.2.2: the deduction is the "
            "larger of the holes in a straight cross-section and t (n d0 - Σ s²/4p) along a zig-zag line through "
            "n holes with stagger s and gauge p. With f_u it gives the net section resistance 0.9 A_net f_u / γM2."
        ),
        keywords=("staggered holes", "net area", "s^2/4p", "zig-zag", "EN 1993-1-1", "错列孔", "净截面"),
        inputs=(
            Param(
                "plate_width",
                "Gross width b of the plate.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_thickness",
                "Thickness t of the plate.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("hole_diameter", "Hole diameter d0.", unit="mm", symbol="d_0", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "holes_straight",
                "Most holes in any straight cross-section perpendicular to the force.",
                symbol="n_1",
                hard_min=0.0,
            ),
            Param("holes_zigzag", "Holes on the zig-zag line being checked.", symbol="n_2", hard_min=0.0),
            Param(
                "stagger",
                "Stagger s: spacing of two consecutive holes along the force direction.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
            ),
            Param(
                "gauge",
                "Gauge p: spacing of the same two holes across the force direction.",
                unit="mm",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ultimate_strength",
                "Ultimate strength f_u of the plate. Optional.",
                unit="MPa",
                symbol="f_u",
                required=False,
                hard_min=200.0,
                hard_max=1000.0,
            ),
            Param(
                "partial_factor",
                "Partial factor γM2.",
                symbol="γ_M2",
                default=1.25,
                default_reason="Recommended value of EN 1993-1-1; national annexes may change it.",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("gross_area", "Gross area b t.", "mm**2", "A", intermediate=True),
            Output("straight_deduction", "Deduction of the straight section t n1 d0.", "mm**2", "ΔA_1"),
            Output("zigzag_deduction", "Deduction of the zig-zag line t (n2 d0 - Σ s²/4p).", "mm**2", "ΔA_2"),
            Output("net_area", "Net area.", "mm**2", "A_net"),
            Output("net_ratio", "Net area over gross area.", "1", "A_net/A", intermediate=True),
            Output(
                "net_section_resistance",
                "Design ultimate resistance of the net section 0.9 A_net f_u / γM2.",
                "kN",
                "N_u,Rd",
            ),
        ),
        formulas=(
            "ΔA_1 = t n1 d0",
            "ΔA_2 = t (n2 d0 - (n2 - 1) s²/(4p))",
            "A_net = b t - max(ΔA_1, ΔA_2)",
            "N_u,Rd = 0.9 A_net f_u / γM2",
        ),
        assumptions=("All gaps on the zig-zag line have the same stagger and gauge.",),
        limitations=(
            "For angles and other sections with holes in more than one leg, measure the gauge along the centre "
            "of thickness of the material.",
            "Check every plausible path and take the smallest net area; this calculation checks one zig-zag line.",
        ),
        sources=(EN_1993_1_1_2005,),
        related=("mechanical/B-25", "mechanical/B-403", "mechanical/B-26"),
        formula=_formula,
    )
)
