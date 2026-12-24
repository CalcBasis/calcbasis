"""mechanical/C-4606 — Conical and hyperbolic paraboloid shell footings (IS 9456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is9456, positive, zero

CALC_ID = "mechanical/C-4606"
SCOPE = "Follows IS 9456:1980, Appendices A and B: membrane forces and yield line load."


def _formula(v, ctx):
    rise, reach, load = v["rise"], v["reach"], v["axial_load"]
    plan = rise / reach
    result = {}
    thick = v["thickness"]
    if v["shape"] == "cone":
        if v["column_radius"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a cone needs column_radius.",
                hint="Radius where the shell meets the column.",
            )
        ring = v["column_radius"]
        if ring >= reach:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: column_radius must be smaller than reach.",
                hint="reach is the outer radius of the cone.",
            )
        half = math.atan(reach / rise)
        edge, top = reach / math.sin(half), ring / math.sin(half)
        area = math.pi * reach**2
        contact = load / area
        along = contact * math.tan(half) * (edge**2 - top**2) / (2.0 * top)
        around = (
            contact * edge * math.sin(half) ** 3 / math.cos(half)
            if v["pressure_kind"] == "vertical"
            else contact * edge * math.tan(half)
        )
        turn = v["moment"]
        if turn > 0.0:
            peak = 4.0 * turn / (math.pi * edge**3 * math.sin(half) ** 3)
            along += (
                2.0
                * peak
                / (edge * math.sin(2.0 * half))
                * ((edge**4 - top**4) / (4.0 * top**2) - (edge**3 - top**3) / (3.0 * top) * math.cos(half) ** 2)
            )
            around += peak * edge * math.tan(half)
            result["edge_shear"] = peak * (edge**4 - top**4) / (4.0 * edge * top**2 * math.cos(half))
            if 4.0 * turn / (math.pi * reach**3) > contact * (1.0 + 1e-12):
                ctx.warn(
                    "footing_lifts",
                    "The moment lifts one side of the footing. The linear pressure of the calculation needs contact everywhere.",
                )
        result |= {"meridian_force": along, "hoop_force": around}
        press, pull = along, around
        if v["tension_strength"] is not None:
            ratio = ring / reach
            shape = ratio**3 - 3.0 * ratio + 2.0
            sheet = v["tension_strength"] * math.cos(half) * (1.0 - ratio) ** 2 / (2.0 * reach)
            hinge = v["hinge_moment"] * math.sin(half) ** 2 * ratio / reach**2
            beam = v["edge_strength"] * math.cos(half) * math.sin(half) * (1.0 - ratio) / reach**2
            limit = 6.0 * (sheet + hinge + beam) / shape
            result["ultimate_load"] = limit * area
    else:
        if v["moment"] > 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the hypar formulas here are for a central load.",
                hint="Give the largest pressure as an equal pressure with a larger axial_load.",
            )
        warp = rise / reach**2
        area = 4.0 * reach**2
        contact = load / area
        shear = contact / (2.0 * warp)
        press = pull = shear
        if v["pressure_kind"] == "normal":
            steep = math.sqrt(1.0 + 2.0 * (warp * reach) ** 2)
            shear *= steep
            side = 1.5 * contact * reach * math.asinh(reach / math.sqrt(1.0 / warp**2 + reach**2))
            press, pull = shear, shear + side
            result["corner_direct_force"] = side
        result |= {
            "shell_shear": shear,
            "edge_beam_tension": shear * reach,
            "ridge_compression": 2.0 * shear * math.hypot(reach, rise),
        }
        if v["tension_strength"] is not None:
            sheet, beam = v["tension_strength"] * rise, v["edge_strength"] * plan
            diagonal = 8.0 * sheet + 12.0 * beam + 6.0 * v["ridge_moment"] / reach
            ridge = 4.0 * sheet + 8.0 * beam + 8.0 / math.sqrt(2.0) * v["ridge_moment"] / reach
            result["ultimate_load"] = min(diagonal, ridge)
            result["failure_factor"] = ridge / diagonal
    result |= {
        "contact_pressure": contact,
        "rise_ratio": plan,
        "steel_area": 1000.0 * pull / v["steel_stress"],
        "concrete_stress": press / (1000.0 * thick),
    }
    if v["concrete_strength"] is not None:
        result["concrete_utilization"] = 100.0 * result["concrete_stress"] / v["concrete_strength"]
        if result["concrete_utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "concrete_overstressed",
                f"The shell uses {result['concrete_utilization']:.4g} % of the allowed compression.",
            )
    if v["allowed_pressure"] is not None:
        result["soil_utilization"] = 100.0 * contact / v["allowed_pressure"]
        if result["soil_utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "soil_overloaded", f"The mean pressure is {result['soil_utilization']:.4g} % of the allowed pressure."
            )
    if not 0.5 * (1.0 - 1e-12) <= plan <= 1.0 + 1e-12:
        ctx.warn("rise_outside_rule", f"Rise over reach is {plan:.3g}. IS 9456 advises 0.5 to 1.")
    if thick < 0.15 * (1.0 - 1e-12):
        ctx.warn("shell_thin", "IS 9456 asks for at least 150 mm cast in place and 120 mm for precast shells.")
    share = 0.1 * result["steel_area"] / (1000.0 * thick)
    if share < 0.5:
        ctx.warn(
            "minimum_steel_governs", f"The steel is {share:.3g} % of the section. IS 9456 asks for at least 0.5 %."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Conical and hyperbolic paraboloid shell footings (IS 9456)",
        version="1.0.0",
        summary="Forces in a cone or a hypar shell footing under a column load by the membrane theory of IS 9456, with the steel, the compression in the concrete, the ultimate load and the shape rules.",
        keywords=(
            "圆锥形的薄壳基础",
            "cone shaped footing",
            "shell footing",
            "shell foundation",
            "conical shell",
            "cone footing",
            "hypar footing",
            "hyperbolic paraboloid",
            "membrane theory",
            "hoop tension",
            "edge beam",
            "ridge beam",
            "壳体基础",
            "锥形壳基础",
            "圆锥壳基础",
            "双曲抛物面壳",
            "扭壳基础",
            "薄膜内力",
            "环向拉力",
            "IS 9456",
        ),
        inputs=(
            Param(
                "shape",
                "cone for a conical shell, hypar for a square footing of four hyperbolic paraboloids.",
                kind="choice",
                choices=("cone", "hypar"),
            ),
            positive(
                "axial_load",
                "Load of the column at the bottom of the shell, without the weight of footing and soil.",
                "kN",
                "P",
            ),
            Param(
                "moment",
                "Moment at the bottom, for the cone.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
                default=0.0,
                default_reason="central load, enter the moment when there is one",
            ),
            positive(
                "reach", "Outer radius of the cone, or side length of one quarter of the hypar footing.", "m", "r_2"
            ),
            positive("rise", "Height of the full cone, or rise of the hypar.", "m", "f"),
            positive("column_radius", "Radius where the cone meets the column.", "m", "r_1", False),
            positive("thickness", "Thickness of the shell.", "m", "t"),
            Param(
                "pressure_kind",
                "normal for a soil pressure square to the shell, vertical for a vertical pressure.",
                kind="choice",
                choices=("normal", "vertical"),
                default="normal",
                default_reason="gives the larger tension, on the safe side",
            ),
            positive(
                "steel_stress", "Allowed tension in the steel, or design strength with factored loads.", "MPa", "σ_s"
            ),
            positive(
                "concrete_strength",
                "Allowed compression in the concrete, or design strength with factored loads.",
                "MPa",
                "σ_c",
                False,
            ),
            positive("allowed_pressure", "Allowed soil pressure.", "kPa", "q_a", False),
            positive(
                "tension_strength",
                "Ultimate tension of the shell steel per metre, hoop steel of the cone. Needed for the ultimate load.",
                "kN/m",
                "N_u",
                False,
            ),
            zero(
                "edge_strength",
                "Ultimate tension of the ring beam or edge beam.",
                "kN",
                "N_b",
                "no edge beam counted, on the safe side",
            ),
            zero(
                "hinge_moment",
                "Ultimate moment of the cone at the column per metre.",
                "kN*m/m",
                "M_u",
                "left out, on the safe side",
            ),
            zero(
                "ridge_moment",
                "Ultimate moment of the ridge section of the hypar.",
                "kN*m",
                "M_r",
                "left out, on the safe side",
            ),
        ),
        outputs=(
            Output("contact_pressure", "Mean pressure on the plan area.", "kPa", "p_v"),
            Output("meridian_force", "Largest compression along the cone, at the column.", "kN/m", "N_r"),
            Output("hoop_force", "Largest ring tension of the cone, at the outer edge.", "kN/m", "N_θ"),
            Output("edge_shear", "Largest shear in the cone from the moment.", "kN/m", "N_rθ"),
            Output(
                "shell_shear",
                "Shear in the hypar shell. It means equal tension and compression along the diagonals.",
                "kN/m",
                "t_s",
            ),
            Output(
                "corner_direct_force", "Direct force in the hypar from a normal pressure, at the corner.", "kN/m", "N_x"
            ),
            Output("edge_beam_tension", "Tension in the edge beam of the hypar.", "kN", "T_e"),
            Output("ridge_compression", "Compression in the ridge beam of the hypar at the column.", "kN", "C_r"),
            Output("steel_area", "Steel for the largest tension of the shell.", "mm**2/m", "A_s"),
            Output("concrete_stress", "Compression in the shell.", "MPa", "σ"),
            Output("concrete_utilization", "Compression over the allowed compression.", "percent", "η_c"),
            Output("soil_utilization", "Mean pressure over the allowed pressure.", "percent", "η_q"),
            Output("rise_ratio", "Rise over reach.", "1", "r_f"),
            Output("ultimate_load", "Column load at which the shell itself fails, by yield lines.", "kN", "P_u"),
            Output(
                "failure_factor",
                "Load for ridge failure over load for diagonal failure of the hypar. The smaller load counts.",
                "1",
                "r_u",
            ),
        ),
        formulas=(
            "p_v = P/(π·r_2²) (cone)",
            "N_r = p_v·tan α·(s_2² − s_1²)/(2·s_1)",
            "N_θ = p_v·s_2·tan α (normal pressure)",
            "N_θ = p_v·s_2·sin³ α/cos α (vertical pressure)",
            "t_s = p_v·r_2²/(2·f) (hypar, vertical pressure)",
            "T_e = t_s·r_2",
            "C_r = 2·t_s·√(r_2² + f²)",
            "P_u = min(8·N_u·f + 12·N_b·f/r_2 + 6·M_r/r_2, 4·N_u·f + 8·N_b·f/r_2 + 8/√2·M_r/r_2) (hypar)",
        ),
        assumptions=(
            "The shell carries the soil pressure by direct forces only (membrane theory), and the pressure is even or linear.",
            "s runs along the cone from its tip, and tan α = r_2/f.",
            "The hypar footing is square with four equal quarters and a rise f at the column.",
            "The ultimate load of the hypar uses the short forms of the code, and the same ridge moment for both ways to fail.",
        ),
        limitations=(
            SCOPE,
            "Three formulas of the text have misprints: the ring force under a moment, the ring beam term of the ultimate load and the compression in the ridge beam. The calculation uses the forms that balance the loads.",
            "The shell also needs an edge ring beam or edge beams, and bending near the column is not in the result.",
            "The working stresses are your input. IS 9456 is based on M20 concrete and the working stress method.",
        ),
        sources=(
            is9456("Appendix A and B", "Membrane forces of cone and hypar shells and the ultimate loads."),
            is9456("5 to 7", "Rise, thickness and least steel."),
        ),
        related=(
            "mechanical/C-4201",
            "mechanical/C-4502",
            "mechanical/C-4601",
        ),
        formula=_formula,
    )
)
