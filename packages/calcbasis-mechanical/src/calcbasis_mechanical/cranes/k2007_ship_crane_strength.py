"""mechanical/K-2007 — strength and buckling check by Bureau Veritas NR526."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BUREAU, bureau, optional_zero, positive

CALC_ID = "mechanical/K-2007"

SAFETY = {"no_wind": 0.67, "with_wind": 0.75, "exceptional": 0.90}


def _formula(v, ctx):
    strength = min(v["yield_strength"], v["tensile_strength"] / 1.2)
    limit = SAFETY[v["load_case"]] * strength
    normal, bend, shear = v["axial_stress"], v["bending_stress"], v["shear_stress"]
    out = {"design_yield": strength, "permissible_stress": limit, "permissible_shear": limit / math.sqrt(3.0)}
    factor = 1.0
    if v["buckling_length"] is not None:
        if v["gyration_radius"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: buckling_length needs gyration_radius.",
                hint="Enter the radius of gyration for the same direction of buckling.",
            )
        slender = 100.0 * v["buckling_length"] / v["gyration_radius"]
        scaled = slender * math.sqrt(strength / 235.0)
        if scaled > 200.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the corrected slenderness is above 200.",
                hint="Use a stiffer section or a shorter buckling length.",
            )
        if scaled >= 20.0:
            a = 112.8e-6 * scaled**2
            b = 0.5 * (1.0 + a) + (0.1 if v["section"] == "closed" else 0.17) * (math.sqrt(a) - 0.2)
            factor = b + math.sqrt(b * b - a)
        out |= {
            "slenderness": slender,
            "corrected_slenderness": scaled,
            "buckling_factor": factor,
            "permissible_compression": limit / factor,
        }
    elif normal < 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a member in compression needs its buckling length.",
            hint="Enter buckling_length and gyration_radius.",
        )
    along = factor * -normal if normal < 0.0 else normal
    total = math.sqrt((along + abs(bend)) ** 2 + 3.0 * shear**2)
    out |= {"comparison_stress": total, "utilization": 100.0 * total / limit}
    if out["utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", "The comparison stress is above the permissible stress.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strength and buckling check of ship cranes (BV NR526)",
        version="1.0.0",
        summary="Safety factor, permissible stress, buckling coefficient and comparison stress of a crane member under tension or compression with bending and shear, by Bureau Veritas rules NR526.",
        keywords=(
            "BV NR526 permissible stress crane",
            "buckling coefficient omega ship crane",
            "classification society crane strength safety factor",
            "deck crane member buckling check",
            "船级社 起重机 许用应力 安全系数",
            "船用起重机 屈曲系数 ω",
            "法国船级社 吊机 强度校核",
        ),
        inputs=(
            Param(
                "load_case",
                "Regular loads without wind, regular loads with wind in service, or exceptional loads.",
                kind="choice",
                choices=("no_wind", "with_wind", "exceptional"),
            ),
            positive("yield_strength", "Smallest yield strength of the steel.", "MPa", "R_eH"),
            positive("tensile_strength", "Smallest tensile strength of the steel.", "MPa", "R_m"),
            Param(
                "axial_stress",
                "Stress from the axial force. Tension is positive, compression negative.",
                unit="MPa",
                symbol="σ_N",
            ),
            optional_zero(
                "bending_stress",
                "Largest bending stress, at mid buckling length if the member is in compression.",
                "MPa",
                "σ_b",
                "no bending",
            ),
            optional_zero("shear_stress", "Shear stress at the same point.", "MPa", "τ", "no shear"),
            positive("buckling_length", "Effective length of buckling.", "m", "S", required=False),
            positive("gyration_radius", "Radius of gyration for this direction.", "cm", "i", required=False),
            Param(
                "section",
                "Closed section, such as a tube or a box, or open section.",
                kind="choice",
                choices=("closed", "open"),
                default="closed",
                default_reason="tube or box",
            ),
        ),
        outputs=(
            Output("comparison_stress", "Comparison stress.", "MPa", "σ_v"),
            Output("utilization", "It in percent of the permissible stress.", "percent", "η_u"),
            Output("design_yield", "Design yield stress.", "MPa", "R_e"),
            Output("permissible_stress", "Permissible stress.", "MPa", "σ_a"),
            Output("permissible_shear", "Permissible stress in pure shear.", "MPa", "τ_a"),
            Output("slenderness", "Slenderness of the member.", "1", "λ"),
            Output("corrected_slenderness", "Slenderness corrected for the yield stress.", "1", "λ_r"),
            Output("buckling_factor", "Buckling coefficient.", "1", "ω"),
            Output("permissible_compression", "Permissible stress in pure compression.", "MPa", "σ_ca"),
        ),
        formulas=(
            "R_e = min(R_eH, R_m/1.2), σ_a = η·R_e, η = 0.67 (no wind), 0.75 (with wind), 0.90 (exceptional)",
            "tension: σ_v = √[(σ_N + σ_b)² + 3·τ²] ≤ σ_a",
            "compression: σ_v = √[(ω·|σ_N| + σ_b)² + 3·τ²] ≤ σ_a",
            "λ = S/i, λ_r = λ·√(R_e/235), ω = 1 for λ_r < 20",
            "A = 112.8·10⁻⁶·λ_r², B = 0.5·(1 + A) + ζ·(√A − 0.2), ω = B + √(B² − A), ζ = 0.1 (closed), 0.17 (open)",
            "τ_a = σ_a/√3, σ_ca = σ_a/ω",
        ),
        assumptions=(
            "The section is symmetrical, so the bending stress is the same on both sides.",
            "Compression and bending act at the middle of the buckling length.",
        ),
        limitations=(
            BUREAU,
            "Asymmetrical sections need two more checks of the rules, which this page does not do.",
            "Plate buckling and fatigue are not checked here.",
            "The dynamic and duty factors must already be in the stresses.",
            "For a pedestal the rules use smaller safety factors. Use the page for pedestals.",
            "We checked the formula for the buckling coefficient against 18 values of the tables in the rules. The differences are below 0.2 percent.",
        ),
        sources=(
            bureau(
                "chapter 2, section 3, clauses 2.3 and 2.4",
                "Safety factors, design yield stress, strength criteria and buckling coefficient.",
            ),
        ),
        related=(
            "mechanical/K-6201",
            "mechanical/K-6202",
            "mechanical/K-6205",
            "mechanical/K-2401",
        ),
        formula=_formula,
    )
)
