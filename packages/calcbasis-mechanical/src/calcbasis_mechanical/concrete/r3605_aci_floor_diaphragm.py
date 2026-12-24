"""mechanical/R-3605 — Floor diaphragm with chords and collectors (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._aci import (
    BENDING,
    FC,
    FY,
    GRADE_60,
    INCH,
    SCOPE_CODES,
    SHEAR,
    aci318,
    check_range,
    grade_60_or_more,
    root_stress,
    special_materials,
    tie_yield,
    wall_factor,
)

CALC_ID = "mechanical/R-3605"


def _formula(v, ctx):
    f, t, depth, span = v["concrete_strength"], v["thickness"], v["depth"] * 1000.0, v["span"] * 1000.0
    fy = v["yield_strength"]
    check_range("aci318_95", f, None, CALC_ID)
    special_materials(ctx, f, fy)
    if v["chord_distance"] > v["depth"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: chord_distance must not be above the depth of the floor.",
            hint="It is the distance between the middles of the two chords, in m.",
        )
    if t < 2.0 * INCH * (1.0 - 1e-2):
        ctx.warn("too_thin", "A floor that carries earthquake forces must be at least 2 in (51 mm) thick (21.6.4.1).")
    factor = SHEAR if v["shear_factor"] == "flexure" else 0.60
    area, root = t * depth, root_stress(f)
    share, steel = v["steel_ratio"] / 100.0, tie_yield(fy)
    concrete = wall_factor(span / depth)
    total = concrete * root + share * steel
    if total > 8.0 * root * (1.0 + 1e-9):
        total = 8.0 * root
        ctx.warn("size_governs", "The strength is limited to 8·√f'c on the section (21.6.5.6). More bars do not help.")
    force = v["shear_force"] * 1000.0
    strength = factor * total * area
    if force > strength * (1.0 + 1e-9):
        ctx.warn("shear_too_high", f"The shear force uses {100.0 * force / strength:.4g} % of the design strength.")
    least = 0.0020 if not grade_60_or_more(fy) else max(0.0018 * min(GRADE_60 / fy, 1.0), 0.0014)
    if share < least * (1.0 - 1e-9):
        ctx.warn("too_little_steel", "The floor has less steel than 7.12 asks for.")
    if v["spacing"] > 18.0 * INCH * (1.0 + 1e-3):
        ctx.warn("spacing_too_large", "The bars must be at most 18 in (457 mm) apart (21.6.2.1).")
    chord = v["moment"] / v["chord_distance"] + v["axial_force"]
    result = {
        "utilization": 100.0 * force / strength,
        "design_strength": strength / 1000.0,
        "concrete_factor": concrete,
        "needed_steel": 100.0 * max(force / (factor * area) - concrete * root, 0.0) / steel,
        "least_steel": 100.0 * least,
        "chord_force": chord,
        "chord_steel": chord * 1000.0 / (BENDING * fy),
    }
    if v["collector_force"] is not None:
        result["collector_steel"] = v["collector_force"] * 1000.0 / (BENDING * fy)
        if v["collector_area"] is not None:
            result["collector_stress"] = v["collector_force"] * 1000.0 / v["collector_area"]
            if result["collector_stress"] > 0.2 * f * (1.0 + 1e-9):
                ctx.warn(
                    "collector_ties",
                    "The collector is pressed with more than 0.2·f'c. It needs the close ties of 21.4.4 over its whole length (21.6.2.3).",
                )
    elif v["collector_area"] is not None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: collector_area needs collector_force.", hint="Give both, or leave both out."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Floor diaphragm with chords and collectors (ACI 318-95)",
        version="1.0.0",
        summary="Shear strength of a floor that carries earthquake forces in its own plane, steel of its chords and collectors, to ACI 318-95, 21.6.",
        keywords=(
            "diaphragm",
            "floor diaphragm",
            "chord reinforcement",
            "collector",
            "drag strut",
            "in-plane shear",
            "topping slab",
            "ACI 318",
            "楼板隔板",
            "横隔板",
            "集力构件",
            "弦杆",
            "楼板平面内受剪",
            "美标隔板",
        ),
        inputs=(
            positive("depth", "Depth of the floor along the shear force.", "m", "l_w"),
            positive("span", "Span of the floor between the walls or frames that hold it.", "m", "h_w"),
            positive(
                "thickness",
                "Thickness that carries the shear. For precast floors with a topping that acts alone, the topping only.",
                "mm",
                "t",
            ),
            FC,
            FY,
            positive("shear_force", "Factored shear force of the floor at its support.", "kN", "V_u"),
            not_negative("moment", "Factored moment of the floor in its own plane.", "kN*m", "M_u"),
            positive("chord_distance", "Distance between the chords.", "m", "z"),
            zero(
                "axial_force", "Factored axial pull that one chord carries in addition.", "kN", "N_u", "no axial force"
            ),
            Param(
                "steel_ratio",
                "Bars along the shear force over the section of the floor.",
                unit="percent",
                symbol="ρ_n",
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "spacing",
                "Largest spacing of the bars.",
                unit="mm",
                symbol="s",
                default=300.0,
                default_reason="usual spacing in floors",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_factor",
                "flexure: φ = 0.85, if the member yields in bending before its nominal shear strength is reached. shear: φ = 0.60.",
                kind="choice",
                choices=("flexure", "shear"),
                default="shear",
                default_reason="the smaller factor (9.3.4.1)",
            ),
            positive("collector_force", "Factored force in the collector beside a wall.", "kN", "F_c", False),
            positive(
                "collector_area", "Concrete section of the collector, to check its pressure.", "mm**2", "A_c", False
            ),
        ),
        outputs=(
            Output("utilization", "Shear force over design shear strength.", "percent", "η"),
            Output("design_strength", "Design shear strength.", "kN", "φV_n"),
            Output("concrete_factor", "Factor of √f_ck.", "1", "α_c"),
            Output("needed_steel", "Steel that the shear force needs.", "percent", "ρ_r"),
            Output("least_steel", "Least steel in each direction.", "percent", "ρ_min"),
            Output("chord_force", "Force in a chord.", "kN", "T_u"),
            Output("chord_steel", "Bars of a chord.", "mm**2", "A_ch"),
            Output("collector_steel", "Bars of the collector for a pull.", "mm**2", "A_co"),
            Output("collector_stress", "Pressure in the collector.", "MPa", "σ_c"),
        ),
        formulas=(
            "φV_n = φ·l_w·t·(α_c·√f_ck + ρ_n·f_yk) ≤ φ·8·√f_ck·l_w·t in psi",
            "φ = 0.60 or 0.85, α_c = 3 for h_w/l_w ≤ 1.5, 2 for h_w/l_w ≥ 2, in line between",
            "ρ_r = [V_u/(φ·l_w·t) − α_c·√f_ck]/f_yk",
            "ρ_min = 0.0020 below 60000 psi, 0.0018 at 60000 psi",
            "T_u = M_u/z + N_u, A_ch = T_u/(0.90·f_yk)",
            "A_co = F_c/(0.90·f_yk), σ_c = F_c/A_c ≤ 0.2·f_ck without close ties",
        ),
        assumptions=(
            "The chords carry the whole moment, and the floor between them the whole shear force.",
            "The shear stress is even over the depth of the floor.",
        ),
        limitations=(
            SCOPE_CODES,
            "The transfer from the floor to walls and beams, and openings near the edges, need their own check.",
        ),
        sources=(
            aci318("21.6.2", "Bars, struts and collectors."),
            aci318("21.6.4", "Thickness of floors."),
            aci318("21.6.5", "Shear strength."),
            aci318("21.6.7", "Chords."),
            aci318("7.12 and 9.3", "Least steel and strength factors."),
        ),
        related=(
            "mechanical/R-5505",
            "mechanical/R-3602",
            "mechanical/R-3603",
            "mechanical/R-3006",
        ),
        formula=_formula,
    )
)
