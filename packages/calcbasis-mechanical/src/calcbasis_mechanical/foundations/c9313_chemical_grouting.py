"""mechanical/C-9313 — Silicate and lye grouting of soil: amount of solution (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj79, positive

CALC_ID = "mechanical/C-9313"
SCOPE = "Follows JGJ 79-2012. The standard asks for tests on site; the formulas are for a first design."
NEEDS = {"silicate": ("volume", "solution_density"), "lye": ("hole_length", "radius")}


def _formula(v, ctx):
    kind, n = v["method"], v["porosity"] / 100.0
    fill = v["filling_factor"]
    if n <= 0.0 or (v["lye_purity"] is not None and v["lye_purity"] <= 0.0):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: porosity and lye_purity must be above zero.",
            hint="Both are percentages, such as 45 and 96.",
        )
    for name in NEEDS[kind]:
        if v[name] is None:
            raise CalcError("missing_input", f"{CALC_ID}: {kind} needs {name}.", hint="See the inputs of each method.")
    for name in NEEDS["lye" if kind == "silicate" else "silicate"]:
        if v[name] is not None:
            raise CalcError("invalid_value", f"{CALC_ID}: {name} does not belong to {kind}.", hint="Leave it out.")
    if kind == "silicate":
        light, strong = v["solution_density"], v["supplied_density"]
        if light <= 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: solution_density must be above 1.",
                hint="It is the density over that of water, such as 1.13.",
            )
        volume = v["volume"] * n * fill
        result = {"solution_volume": volume, "solution_mass": volume * light}
        if strong is not None:
            if strong < light:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the supplied solution is weaker than the one to inject.",
                    hint="Compare supplied_density with solution_density.",
                )
            supplied = volume * (light - 1.0) / (strong - 1.0)
            result |= {
                "supplied_volume": supplied,
                "dilution_water": supplied * (strong - light) / (light - 1.0),
                "water_ratio": (strong - light) / (light - 1.0),
            }
        return result
    long, r = v["hole_length"], v["radius"]
    litres = 1000.0 * fill * 1.1 * math.pi * r**2 * (long + r) * n
    result = {
        "solution_volume": litres / 1000.0,
        "treated_depth": long + r,
        "radius_check": 0.6 * math.sqrt(litres / (n * long * 1000.0)),
    }
    if not 0.4 * (1.0 - 1e-9) <= r <= 0.5 * (1.0 + 1e-9):
        ctx.warn("radius_range", "Without tests the standard uses a reach of 0.4 to 0.5 m.")
    if not 2.0 * (1.0 - 1e-9) <= long + r <= 5.0 * (1.0 + 1e-9):
        ctx.warn("depth_range", "The standard recommends to treat 2 to 5 m.")
    if v["lye_concentration"] is not None:
        strength = v["lye_concentration"]
        if strength < 90.0 * (1.0 - 1e-9):
            ctx.warn("weak_lye", "The lye should hold at least 90 g/L.")
        result["lye_mass"] = strength * litres / 1000.0 / (v["lye_purity"] / 100.0)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Silicate and lye grouting of soil: amount of solution (JGJ 79)",
        version="1.0.1",
        summary="Amount of sodium silicate solution to strengthen a volume of loess, the water to dilute it, or the amount of lye for each hole with the reach and the depth of the treatment, to JGJ 79-2012, 8.2 and 8.3.",
        keywords=(
            "grouting",
            "chemical grouting",
            "sodium silicate",
            "water glass",
            "caustic soda",
            "lye",
            "loess",
            "soil stabilisation",
            "grout volume",
            "注浆加固",
            "硅化加固",
            "碱液加固",
            "水玻璃",
            "湿陷性黄土",
            "加固半径",
            "溶液用量",
            "JGJ 79",
        ),
        inputs=(
            Param(
                "method",
                "silicate: sodium silicate solution for a volume of loess. lye: sodium hydroxide solution for one hole.",
                kind="choice",
                choices=("silicate", "lye"),
            ),
            Param(
                "porosity",
                "Mean porosity of the soil before the treatment.",
                unit="percent",
                symbol="n",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "filling_factor",
                "Share of the pores that the solution fills.",
                unit="1",
                symbol="α",
                hard_min=0.6,
                hard_max=0.8,
                default=0.8,
                default_reason="the upper end of the range in 8.2.2 and 8.2.3",
            ),
            positive("volume", "Volume of loess to treat, for silicate.", "m**3", "V_s", False),
            positive(
                "solution_density",
                "Density of the solution when it is injected, over that of water, for silicate.",
                "1",
                "d_N1",
                False,
            ),
            positive(
                "supplied_density",
                "Density of the solution as supplied, over that of water, for silicate.",
                "1",
                "d_N",
                False,
            ),
            positive(
                "hole_length",
                "Length from the lower end of the pipe to the bottom of the hole, for lye.",
                "m",
                "l",
                False,
            ),
            positive(
                "radius",
                "Reach of the treatment around the hole, for lye. The standard uses 0.4 to 0.5 m without tests.",
                "m",
                "r",
                False,
            ),
            positive("lye_concentration", "Sodium hydroxide in the lye, for lye.", "kg/m**3", "M", False),
            Param(
                "lye_purity",
                "Share of sodium hydroxide in the solid lye.",
                unit="percent",
                symbol="P",
                hard_min=0.0,
                hard_max=100.0,
                default=100.0,
                default_reason="pure sodium hydroxide; give the value of the supplier",
            ),
        ),
        outputs=(
            Output(
                "solution_volume",
                "Volume of the solution: for the whole soil volume with silicate, for one hole with lye.",
                "m**3",
                "V",
            ),
            Output("solution_mass", "Mass of the silicate solution.", "t", "Q"),
            Output("supplied_volume", "Volume of the supplied solution.", "m**3", "q"),
            Output("dilution_water", "Water to add to the supplied solution.", "t", "Q_w"),
            Output("water_ratio", "Water to add for each m³ of the supplied solution, in t.", "1", "r_w"),
            Output("treated_depth", "Thickness of the treated soil.", "m", "h"),
            Output("radius_check", "Reach that the volume gives by the formula of the standard.", "m", "r_c"),
            Output("lye_mass", "Solid lye for one hole.", "kg", "G_s"),
        ),
        formulas=(
            "silicate: V = α·n·V_s, Q = V·d_N1",
            "q = V·(d_N1 − 1)/(d_N − 1), Q_w = q·(d_N − d_N1)/(d_N1 − 1), r_w = Q_w/q",
            "lye: V = 1.1·α·π·r²·(l + r)·n, h = l + r",
            "r_c = 0.6·√(V/(n·l))",
            "G_s = M·V/P",
        ),
        assumptions=(
            "Factor 1.1 stands for lye that is lost.",
            "The volumes of solution and water add up.",
        ),
        limitations=(
            SCOPE,
            "The standard prints m³ for Q of formula 8.2.2-1. With the density in the formula it is a mass in t, and the volume is Q/d_N1. It prints t for q of formula 8.2.2-2, but the balance of mass holds for a volume in m³.",
            "The formula for r_c is a rough fit and need not give the reach of the input back.",
            "Only for loess above the ground water that lets 0.1 to 2.0 m of water through in a day.",
            "Tests on site set spacing, pressure and reach. Without tests the holes stand 1.5 to 1.7 reaches apart, the rows 1.5.",
            "Lye burns skin and eyes and heats up when it is dissolved.",
        ),
        sources=(jgj79("8.2.2, 8.2.3 and 8.3.3", "Amount of solution, dilution and reach."),),
        related=(
            "mechanical/C-9201",
            "mechanical/C-9308",
        ),
        formula=_formula,
    )
)
