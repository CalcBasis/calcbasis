"""mechanical/R-8410 — Shear, torsion and anchorage in a fire (EN 1992-1-2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    CYLINDER,
    check_range,
    en1992,
    en_mean_tension,
    en_softening,
)
from ._fire_en import AGGREGATE, BAR_PROCESS, SCOPE_FIRE, concrete_in_fire, en1992_fire, steel_in_fire

CALC_ID = "mechanical/R-8410"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    heat = v["concrete_temperature"]
    if heat >= 600.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the concrete is too hot to count.",
            hint="Take the smaller section inside the 500 °C line, with its own temperature.",
        )
    concrete = concrete_in_fire(v["aggregate"], heat)[0]
    tension = min(1.0, 1.0 - (heat - 100.0) / 500.0)
    link = steel_in_fire(v["bar_process"], v["link_temperature"])[0]
    b, d, cot = v["reduced_width"], v["effective_depth"], v["strut_cot"]
    arm = 0.9 * d
    crush = en_softening(f) * concrete * f / (cot + 1.0 / cot)
    result = {
        "concrete_factor": concrete,
        "tension_factor": tension,
        "link_factor": link,
        "strut_strength": b * arm * crush / 1000.0,
    }
    if v["link_area"] is not None:
        if v["link_spacing"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: link_area needs link_spacing.",
                hint="Spacing of the links along the beam.",
            )
        each = v["link_area"] / v["link_spacing"] * link * fy * cot
        result["link_strength"] = each * arm / 1000.0
        strength = min(result["link_strength"], result["strut_strength"])
    else:
        if v["bar_ratio"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a beam without links needs bar_ratio.",
                hint="Bars in tension over reduced_width times effective_depth.",
            )
        size = min(1.0 + math.sqrt(200.0 / d), 2.0)
        stress = max(0.18 * size * (min(v["bar_ratio"], 2.0) * f) ** (1.0 / 3.0), 0.035 * size**1.5 * math.sqrt(f))
        result["plain_strength"] = tension * stress * b * d / 1000.0
        strength = result["plain_strength"]
        ctx.warn(
            "no_links",
            "Without links the strength hangs on the tension strength of the hot concrete. EN 1992-1-2 asks for special care here.",
        )
    result["shear_strength"] = strength
    if strength <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at these temperatures the section has no shear strength left.",
            hint="Check the temperatures of the links and of the concrete.",
        )
    use = v["shear_force"] / strength
    if v["torsion"] is not None:
        if v["tube_area"] is None or v["tube_wall"] is None or v["leg_area"] is None or v["link_spacing"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: torsion needs tube_area, tube_wall, leg_area and link_spacing.",
                hint="tube_area is inside the middle line of the thin tube, leg_area is one leg of the outer link.",
            )
        struts = 2.0 * crush * v["tube_area"] * v["tube_wall"] / 1e6
        legs = 2.0 * v["tube_area"] * v["leg_area"] / v["link_spacing"] * link * fy * cot / 1e6
        result |= {"torsion_strength": min(struts, legs)}
        together = v["torsion"] / struts + v["shear_force"] / result["strut_strength"]
        in_links = v["torsion"] / legs + (
            v["shear_force"] / result["link_strength"] if "link_strength" in result else 0.0
        )
        use = max(use, together, in_links)
    result["utilization"] = 100.0 * use
    if v["bar_diameter"] is not None:
        if v["bar_stress"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the anchorage needs bar_stress.",
                hint="Stress in the bar in the fire, where the anchorage starts.",
            )
        bar, warm = v["bar_diameter"], v["cover_temperature"]
        if warm >= 600.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the concrete around the bar has no bond left.",
                hint="Hold the bar at its end, or give it more cover.",
            )
        ease = min(1.0, 1.0 - (warm - 100.0) / 500.0)
        good = (1.0 if v["bond"] == "good" else 0.7) * min(1.0, (132.0 - bar) / 100.0)
        bond = 2.25 * good * ease * 0.7 * en_mean_tension(min(f, 60.0))
        result |= {"bond_strength": bond, "anchorage_length": bar / 4.0 * v["bar_stress"] / bond}
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The beam does not carry these forces in the fire.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear, torsion and anchorage in a fire (EN 1992-1-2)",
        version="1.0.1",
        summary="Shear strength, torsion strength and anchorage length of a concrete beam in a fire, with the smaller section and the strength of the hot links and concrete, to EN 1992-1-2, Annex D.",
        keywords=(
            "fire",
            "shear in fire",
            "torsion in fire",
            "anchorage in fire",
            "links",
            "reduced section",
            "Annex D",
            "EN 1992-1-2",
            "Eurocode 2",
            "欧标",
            "抗火",
            "火灾受剪",
            "受扭",
            "锚固",
        ),
        inputs=(
            positive(
                "reduced_width", "Width of the section that is left in the fire (R-8406 or R-8407).", "mm", "b_fi"
            ),
            positive("effective_depth", "Effective depth of the bars in tension.", "mm", "d"),
            CYLINDER,
            Param(
                "yield_strength",
                "Characteristic yield strength of the links.",
                unit="MPa",
                symbol="f_yk",
                default=500.0,
                default_reason="B500 bars",
                hard_min=250.0,
                hard_max=600.0,
            ),
            AGGREGATE,
            BAR_PROCESS,
            Param(
                "concrete_temperature",
                "Temperature for the strength of the concrete: that of the middle for the zone method, 20 °C for the 500 °C isotherm method.",
                unit="degC",
                symbol="θ_M",
                default=20.0,
                default_reason="500 °C isotherm method",
                hard_min=20.0,
            ),
            Param(
                "link_temperature",
                "Temperature of the links at point P, where they cross the top of the effective area in tension.",
                unit="degC",
                symbol="θ_P",
                hard_min=20.0,
                hard_max=1200.0,
            ),
            positive("shear_force", "Design shear force in the fire.", "kN", "V_fi"),
            positive("link_area", "Area of all legs of one set of links.", "mm**2", "A_sw", False),
            positive("link_spacing", "Spacing of the links.", "mm", "s", False),
            Param(
                "strut_cot",
                "Slope of the struts, cot θ.",
                unit="1",
                symbol="cot θ",
                default=1.0,
                default_reason="struts at 45°, to be safe",
                hard_min=1.0,
                hard_max=2.5,
            ),
            Param(
                "bar_ratio",
                "Bars in tension over b_fi·d, for a beam without links.",
                unit="percent",
                symbol="ρ_l",
                hard_min=0.0,
                hard_max=4.0,
                required=False,
            ),
            positive("torsion", "Design torsion moment in the fire.", "kN*m", "T_fi", False),
            positive("tube_area", "Area inside the middle line of the thin tube.", "mm**2", "A_k", False),
            positive("tube_wall", "Wall thickness of this tube, inside the smaller section.", "mm", "t_ef", False),
            positive("leg_area", "Area of one leg of the outer link.", "mm**2", "A_st", False),
            positive("bar_diameter", "Diameter of a bar to anchor.", "mm", "φ", False),
            positive("bar_stress", "Stress in this bar in the fire.", "MPa", "σ_s", False),
            Param(
                "cover_temperature",
                "Temperature of the concrete around this bar.",
                unit="degC",
                symbol="θ_b",
                default=20.0,
                default_reason="cold end of the bar",
                hard_min=20.0,
            ),
            Param(
                "bond",
                "good: bars at the bottom or in the lower part. poor: all others.",
                kind="choice",
                choices=("good", "poor"),
                default="good",
                default_reason="bars at the bottom",
            ),
        ),
        outputs=(
            Output("shear_strength", "Shear strength in the fire.", "kN", "V_R"),
            Output("utilization", "Worst use for shear and torsion.", "percent", "η"),
            Output("strut_strength", "Shear strength of the struts.", "kN", "V_Rmax"),
            Output("link_strength", "Shear strength of the links.", "kN", "V_Rs"),
            Output("plain_strength", "Shear strength without links.", "kN", "V_Rc"),
            Output("torsion_strength", "Torsion strength in the fire.", "kN*m", "T_R"),
            Output("concrete_factor", "Strength of the concrete over that when cold.", "1", "k_c"),
            Output("tension_factor", "The same for tension.", "1", "k_ct"),
            Output("link_factor", "Strength of the links over that when cold.", "1", "k_s"),
            Output("bond_strength", "Bond strength around the bar.", "MPa", "f_b"),
            Output("anchorage_length", "Basic anchorage length in the fire.", "mm", "l_b"),
        ),
        formulas=(
            "k_c and k_s for θ_M and θ_P from Tables 3.1 and 3.2a",
            "k_ct = 1 − (θ − 100)/500, at most 1",
            "z = 0.9·d, ν = 0.6·(1 − f_ck/250)",
            "V_Rmax = b_fi·z·ν·k_c·f_ck/(cot θ + tan θ)",
            "V_Rs = (A_sw/s)·z·k_s·f_yk·cot θ, V_R = min(V_Rs, V_Rmax)",
            "V_Rc = k_ct·max[0.18·k·(ρ_l·f_ck)^(1/3), 0.035·k^1.5·f_ck^0.5]·b_fi·d, k = 1 + √(200/d) ≤ 2",
            "T_R = min[2·ν·k_c·f_ck·A_k·t_ef/(cot θ + tan θ), 2·A_k·(A_st/s)·k_s·f_yk·cot θ]",
            "η = max(V_fi/V_R, use of the struts, use of the links), T_fi and V_fi added",
            "f_b = 2.25·η_1·η_2·k_ct(θ_b)·0.7·f_ctm, l_b = (φ/4)·σ_s/f_b",
        ),
        assumptions=(
            "The partial factors in a fire are 1.0.",
            "The links of the shear and of the torsion are the same links.",
        ),
        limitations=(
            SCOPE_FIRE,
            "EN 1992-1-2 says that these methods are not fully verified. Shear failures in a fire are very rare.",
            "You need the temperatures, for example from Annex A of EN 1992-1-2 or a computer program.",
            "The strength of the hot links is that for strains of 2 % and more.",
            "Members that follow the tables of EN 1992-1-2 need no check of shear, torsion or anchorage.",
            "Torsion also needs bars along the beam.",
        ),
        sources=(
            en1992_fire("Annex D", "Method and place of the reference temperature."),
            en1992_fire("3.2.2, 3.2.3, Tables 3.1 and 3.2a", "Strength of hot concrete and steel."),
            en1992("6.2, 6.3.2, 8.4.2", "Shear, torsion and bond."),
        ),
        related=(
            "mechanical/R-8406",
            "mechanical/R-8407",
            "mechanical/R-2502",
            "mechanical/R-2505",
        ),
        formula=_formula,
    )
)
