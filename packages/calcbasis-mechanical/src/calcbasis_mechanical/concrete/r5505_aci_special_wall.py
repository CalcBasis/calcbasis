"""mechanical/R-5505 — Special structural wall (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._aci import (
    FC,
    FY,
    INCH,
    SCOPE_CODES,
    SHEAR,
    aci318,
    check_range,
    root_stress,
    special_materials,
    tie_yield,
    wall_factor,
)

CALC_ID = "mechanical/R-5505"


def _formula(v, ctx):
    f, t, length, high = v["concrete_strength"], v["thickness"], v["length"] * 1000.0, v["height"] * 1000.0
    check_range("aci318_95", f, None, CALC_ID)
    special_materials(ctx, f, v["yield_strength"])
    steel = tie_yield(v["yield_strength"])
    area, root = t * length, root_stress(f)
    factor = SHEAR if v["shear_factor"] == "flexure" else 0.60
    across, up = v["horizontal_ratio"] / 100.0, v["vertical_ratio"] / 100.0
    concrete = wall_factor(high / length)
    most = (10.0 if v["pier"] == "yes" else 8.0) * root
    stress = min(concrete * root + across * steel, most)
    if concrete * root + across * steel > most * (1.0 + 1e-9):
        ctx.warn("size_governs", "The strength is limited by the size of the wall (21.6.5.6). More bars do not help.")
    force = v["shear_force"] * 1000.0
    strength = factor * stress * area
    if force > strength * (1.0 + 1e-9):
        ctx.warn("shear_too_high", f"The shear force uses {100.0 * force / strength:.4g} % of the design strength.")
    if force > area * root:
        least_across = least_up = 0.0025
    else:
        strong = v["small_strong_bars"] == "yes"
        least_across, least_up = (0.0020, 0.0012) if strong else (0.0025, 0.0015)
    if across < least_across * (1.0 - 1e-9) or up < least_up * (1.0 - 1e-9):
        ctx.warn("too_little_steel", "The wall has less steel than 21.6.2.1 or 14.3 asks for.")
    if high <= 2.0 * length and up < across * (1.0 - 1e-9):
        ctx.warn(
            "vertical_steel",
            "A wall not higher than twice its length needs at least as much vertical as horizontal steel (21.6.5.5).",
        )
    if v["spacing"] > 18.0 * INCH * (1.0 + 1e-3):
        ctx.warn("spacing_too_large", "The bars must be at most 18 in (457 mm) apart (21.6.2.1).")
    if force > 2.0 * area * root and v["curtains"] == "one":
        ctx.warn("two_curtains", "This shear force needs two layers of bars (21.6.2.2).")
    press = v["axial_force"] * 1000.0 / area
    bend = 6.0 * v["moment"] * 1e6 / (t * length**2)
    edge = press + bend
    if edge > 0.2 * f * (1.0 + 1e-9):
        ctx.warn(
            "boundary_needed",
            "The edge stress is above 0.2·f'c. The wall needs boundary elements, up to the height where the stress is below 0.15·f'c (21.6.6.1).",
        )
    if v["boundary_length"] >= length / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: boundary_length must be below half of the wall length.",
            hint="It is the length of one boundary element, in mm.",
        )
    arm = length - v["boundary_length"]
    return {
        "utilization": 100.0 * force / strength,
        "design_strength": strength / 1000.0,
        "concrete_factor": concrete,
        "needed_horizontal": 100.0 * max(force / (factor * area) - concrete * root, 0.0) / steel,
        "least_horizontal": 100.0 * least_across,
        "least_vertical": 100.0 * least_up,
        "edge_stress": edge,
        "boundary_limit": 0.2 * f,
        "stop_stress": 0.15 * f,
        "boundary_force": v["axial_force"] + v["moment"] * 1000.0 / arm,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Special structural wall (ACI 318-95)",
        version="1.0.0",
        summary="Shear strength, least steel and the need for boundary elements of a wall in an earthquake zone, to ACI 318-95, 21.6.",
        keywords=(
            "special structural wall",
            "shear wall",
            "seismic wall",
            "boundary element",
            "wall pier",
            "horizontal reinforcement",
            "ACI 318",
            "抗震墙",
            "剪力墙",
            "边缘构件",
            "墙肢",
            "水平分布筋",
            "美标抗震墙",
        ),
        inputs=(
            positive("length", "Horizontal length of the wall.", "m", "l_w"),
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            positive(
                "height",
                "Height of the whole wall, or of the pier if its ratio of height to length is larger.",
                "m",
                "h_w",
            ),
            FC,
            FY,
            positive("shear_force", "Factored shear force from the analysis.", "kN", "V_u"),
            not_negative("axial_force", "Factored axial compression from gravity loads.", "kN", "P_u"),
            not_negative("moment", "Factored moment at the same section.", "kN*m", "M_u"),
            Param(
                "horizontal_ratio",
                "Horizontal bars over the vertical section of the wall.",
                unit="percent",
                symbol="ρ_n",
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "vertical_ratio",
                "Vertical bars over the horizontal section, without the bars at the edges.",
                unit="percent",
                symbol="ρ_v",
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "spacing",
                "Largest spacing of the bars.",
                unit="mm",
                symbol="s",
                default=300.0,
                default_reason="usual spacing in walls",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "curtains",
                "Layers of bars.",
                kind="choice",
                choices=("one", "two"),
                default="two",
                default_reason="two layers",
            ),
            Param(
                "shear_factor",
                "flexure: φ = 0.85, if the member yields in bending before its nominal shear strength is reached. shear: φ = 0.60.",
                kind="choice",
                choices=("flexure", "shear"),
                default="shear",
                default_reason="the smaller factor (9.3.4.1)",
            ),
            Param(
                "pier",
                "Whether this is one of several piers that share the shear force. One pier may then go up to 10·√f'c, but all together only to 8·√f'c.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="single wall",
            ),
            Param(
                "small_strong_bars",
                "Whether the wall has deformed bars up to No. 5 (16 mm) of Grade 60 or stronger. It only matters at a small shear force.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="usual bars of walls",
            ),
            zero(
                "boundary_length", "Length of one boundary element along the wall.", "mm", "l_be", "edges of the wall"
            ),
        ),
        outputs=(
            Output("utilization", "Shear force over design shear strength.", "percent", "η"),
            Output("design_strength", "Design shear strength.", "kN", "φV_n"),
            Output("concrete_factor", "Factor of √f_ck.", "1", "α_c"),
            Output("needed_horizontal", "Horizontal steel that the shear force needs.", "percent", "ρ_r"),
            Output("least_horizontal", "Least horizontal steel.", "percent", "ρ_h1"),
            Output("least_vertical", "Least vertical steel.", "percent", "ρ_v1"),
            Output("edge_stress", "Largest edge stress of the uncracked section.", "MPa", "σ_e"),
            Output("boundary_limit", "Edge stress above which boundary elements are needed.", "MPa", "σ_b"),
            Output("stop_stress", "Edge stress below which they may end.", "MPa", "σ_o"),
            Output("boundary_force", "Compression in a boundary element that carries all loads.", "kN", "P_b"),
        ),
        formulas=(
            "φV_n = φ·l_w·t·(α_c·√f_ck + ρ_n·f_yk) in psi, φ = 0.60 or 0.85",
            "α_c = 3 for h_w/l_w ≤ 1.5, 2 for h_w/l_w ≥ 2, in line between",
            "φV_n ≤ φ·8·√f_ck·l_w·t, 10·√f_ck for one pier of several",
            "ρ_r = [V_u/(φ·l_w·t) − α_c·√f_ck]/f_yk",
            "V_u > √f_ck·l_w·t: ρ_h1 = ρ_v1 = 0.25 %, else 14.3",
            "ρ_v ≥ ρ_n for h_w ≤ 2·l_w, two layers for V_u > 2·√f_ck·l_w·t",
            "σ_e = P_u/(l_w·t) + 6·M_u/(t·l_w²), σ_b = 0.2·f_ck, σ_o = 0.15·f_ck",
            "P_b = P_u + M_u/(l_w − l_be)",
        ),
        assumptions=(
            "The wall is a rectangle of constant thickness, uncracked for the edge stress.",
            "√f_ck counts up to 100 psi, f_yk up to 60000 psi.",
        ),
        limitations=(
            SCOPE_CODES,
            "Boundary elements need the ties of 21.4.4, see R-4604, and enough strength for P_b as a short column. This is not checked.",
            "The bending strength of the wall is not checked.",
        ),
        sources=(
            aci318("21.6.2", "Bars of walls."),
            aci318("21.6.5", "Shear strength."),
            aci318("21.6.6", "Boundary elements."),
            aci318("9.3.4 and 14.3", "Strength factor and least steel."),
        ),
        related=(
            "mechanical/R-5504",
            "mechanical/R-4604",
            "mechanical/R-3605",
            "mechanical/R-5507",
        ),
        formula=_formula,
    )
)
