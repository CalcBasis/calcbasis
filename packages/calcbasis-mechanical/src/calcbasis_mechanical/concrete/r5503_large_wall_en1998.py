"""mechanical/R-5503 — Large lightly reinforced wall (EN 1998-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
    en1998_1,
    en_shear,
)

CALC_ID = "mechanical/R-5503"


def _formula(v, ctx):
    f = v["concrete_strength"]
    check_range("en1992", f, 500.0, CALC_ID)
    length, web, clear = v["length"], v["thickness"], v["storey_height"] * 1000.0
    needed = min(4000.0, 2.0 / 3.0 * v["wall_height"] * 1000.0)
    if length < needed * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall is shorter than 4 m and than two thirds of its height.",
            hint="Design it as a ductile wall, see R-5502.",
        )
    if v["first_period"] > 0.5 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the first period is above 0.5 s.",
            hint="All walls are then ductile walls, see R-5502.",
        )
    if v["effective_depth"] >= length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below length.",
            hint="Measure it along the wall to the middle of the bars in tension.",
        )
    q, axial = v["behaviour_factor"], v["axial_force"]
    shear = v["shear_force"] * (q + 1.0) / 2.0
    swing = 0.5 * axial if q > 2.0 * (1.0 + 1e-9) else 0.0
    fcd = v["long_term_factor"] * f / 1.5
    squeeze = min((axial - swing) * 1000.0 / (length * web), 0.2 * fcd)
    plain = (
        (en_shear(f, min(v["bar_ratio"], 2.0), v["effective_depth"]) + 0.15 * squeeze)
        * web
        * v["effective_depth"]
        / 1000.0
    )
    bar = v["bar_diameter"]
    least = 12.0 if v["lowest_storey"] == "yes" else 10.0
    thick = max(150.0, clear / 20.0)
    result = {
        "design_shear": shear,
        "shear_factor": (q + 1.0) / 2.0,
        "highest_axial": axial + swing,
        "lowest_axial": axial - swing,
        "plain_strength": plain,
        "utilization": 100.0 * shear / plain,
        "edge_length": web * max(1.0, 3.0 * v["pressure"] / fcd),
        "tie_spacing": min(100.0, 8.0 * bar),
        "tie_diameter": max(6.0, bar / 3.0),
        "least_bar": least,
        "least_thickness": thick,
        "strut_width": min(0.25 * length, 4.0 * web),
    }
    if web < thick * (1.0 - 1e-9):
        ctx.warn("thin_wall", "The wall is thinner than EN 1998-1 allows.")
    if bar < least * (1.0 - 1e-9):
        ctx.warn("thin_bars", "The vertical bars at the edges are thinner than EN 1998-1 allows.")
    if shear > plain * (1.0 + 1e-9):
        ctx.warn("shear_bars", "The concrete alone does not carry the shear. Design shear bars with a truss model.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Large lightly reinforced wall (EN 1998-1)",
        version="1.0.0",
        summary="Design shear, range of axial force, need for shear bars, edge length and tie rules of a large lightly reinforced concrete wall of class DCM in an earthquake, to EN 1998-1, 5.4.2.5 and 5.4.3.5.",
        keywords=(
            "large lightly reinforced wall",
            "seismic wall",
            "shear wall",
            "rocking",
            "dynamic axial force",
            "DCM",
            "EN 1998-1",
            "Eurocode 8",
            "欧标",
            "抗震",
            "大型少筋墙",
            "剪力墙",
        ),
        inputs=(
            positive("length", "Length of the wall.", "mm", "l_w"),
            positive("thickness", "Thickness of the web.", "mm", "b_w"),
            positive("wall_height", "Height of the whole wall.", "m", "h_w"),
            positive("storey_height", "Clear height of the storey.", "m", "h_s"),
            positive(
                "effective_depth", "Effective depth along the wall, to the middle of the bars in tension.", "mm", "d"
            ),
            positive("first_period", "First period of the building, with a base that does not turn.", "s", "T_1"),
            Param(
                "behaviour_factor",
                "Behaviour factor of the building.",
                unit="1",
                symbol="q",
                hard_min=1.0,
                hard_max=5.0,
            ),
            positive("shear_force", "Shear in the storey from the analysis.", "kN", "V_a"),
            positive(
                "axial_force",
                "Axial force from the dead and live loads in the earthquake case, compression.",
                "kN",
                "N_g",
            ),
            positive(
                "pressure",
                "Mean stress of the concrete in compression at the limit state of bending with axial force.",
                "MPa",
                "σ_cm",
            ),
            Param("bar_ratio", "Bars in tension over b_w·d.", unit="percent", symbol="ρ_l", hard_min=0.0, hard_max=4.0),
            positive("bar_diameter", "Diameter of the vertical bars at the edges.", "mm", "φ"),
            Param(
                "lowest_storey",
                "yes: lowest storey, or a storey where the wall gets shorter by more than a third of the storey height.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="the stricter case",
            ),
            CYLINDER,
            ALPHA_CC,
        ),
        outputs=(
            Output("design_shear", "Design shear in this storey.", "kN", "V_Ed"),
            Output("shear_factor", "Its increase over the analysis.", "1", "k_V"),
            Output("highest_axial", "Highest axial force for the check in bending.", "kN", "N_max"),
            Output("lowest_axial", "Lowest axial force.", "kN", "N_min"),
            Output("plain_strength", "Shear strength without shear bars.", "kN", "V_Rdc"),
            Output(
                "utilization", "Design shear over this strength. Above 100 % the wall needs shear bars.", "percent", "η"
            ),
            Output("edge_length", "Least length of the edge part that holds the vertical bars.", "mm", "l_e"),
            Output("tie_spacing", "Largest vertical spacing of the ties there.", "mm", "s_t"),
            Output("tie_diameter", "Least diameter of the ties.", "mm", "φ_t"),
            Output("least_bar", "Least diameter of the vertical bars there.", "mm", "φ_min"),
            Output("least_thickness", "Least thickness of the wall.", "mm", "b_min"),
            Output("strut_width", "Largest width of a strut in a strut and tie model.", "mm", "w_s"),
        ),
        formulas=(
            "k_V = (q + 1)/2, V_Ed = k_V·V_a",
            "q > 2: N_max = 1.5·N_g, N_min = 0.5·N_g; q ≤ 2: N_max = N_min = N_g",
            "V_Rdc = (v_Rdc + 0.15·σ_cp)·b_w·d, σ_cp = N_min/(l_w·b_w) ≤ 0.2·f_cd",
            "v_Rdc = max[0.12·k·(100·ρ_l·f_ck)^(1/3), 0.035·k^1.5·f_ck^0.5], k = 1 + √(200/d) ≤ 2",
            "l_e = max(b_w, 3·b_w·σ_cm/f_cd), f_cd = α_cc·f_ck/1.5",
            "s_t = min(100 mm, 8·φ), φ_t = max(6 mm, φ/3)",
            "φ_min = 12 mm in the lowest storey, 10 mm above",
            "b_min = max(150 mm, h_s/20), w_s = min(0.25·l_w, 4·b_w)",
        ),
        assumptions=(
            "The lowest axial force counts for the shear strength, to be safe.",
            "Without a closer calculation the axial force swings by half of its value.",
        ),
        limitations=(
            SCOPE_EN,
            "The page checks the length and the period. The building also needs two such walls in each direction that carry at least 20 % of the load above.",
            "Where the design shear stays below V_Rdc, EN 1998-1 does not ask for the least shear bars of the web.",
            "Bending with the two axial forces, buckling of the wall out of its plane and sliding at joints need their own checks. Bars across a joint need 50 % more anchorage.",
            "Ties also go round the vertical bars that bending needs, along the wall at each floor and around openings.",
        ),
        sources=(
            en1998_1(
                "5.2.2.1 (3), 5.4.1.2.3, 5.4.2.5",
                "When a wall is large and lightly reinforced, thickness, shear and axial force.",
            ),
            en1998_1("5.4.3.5", "Shear, edges and ties."),
            en1992("6.2.2", "Shear strength without shear bars."),
        ),
        related=(
            "mechanical/R-5502",
            "mechanical/R-5501",
            "mechanical/R-2502",
        ),
        formula=_formula,
    )
)
