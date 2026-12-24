"""mechanical/C-6614 — Soil that spreads sideways after liquefaction: load on piles (GB 50011, FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50011, gec3, positive, zero

CALC_ID = "mechanical/C-6614"
SCOPE = "GB 50011-2010 (2016) for the pressure on the whole row, FHWA GEC 3 (2011) for single piles."


def _need(v, names, what):
    lacking = [n for n in names if v[n] is None]
    if lacking:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {what} needs {', '.join(lacking)}.", hint="See the choice for method."
        )


def _formula(v, ctx):
    method, thick = v["method"], v["liquefied_thickness"]
    if method == "displacement":
        _need(v, ("pile_diameter", "soil_modulus", "bending_stiffness", "displacement"), "the displacement method")
        size, rigidity, move = v["pile_diameter"], v["bending_stiffness"], v["displacement"] / 1000.0
        beta = 1000.0 * v["soil_modulus"] * (thick * size) ** 2 / rigidity
        if not 0.001 * (1.0 - 1e-9) <= beta <= 10.0 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: β is {beta:.4g}. The charts hold from 0.001 to 10.",
                hint="Use a pile model with p-y curves and a moving soil.",
            )
        moment = 0.09 * beta**0.45 * rigidity * move / (thick * size)
        shear = 0.17 * beta**0.68 * rigidity * move / (thick**2 * size)
        result = {
            "pile_moment": moment,
            "pile_shear": shear,
            "stiffness_number": beta,
            "moment_depth": max(0.5 - math.log10(beta), 0.0) * size,
        }
        strong = v["yield_moment"]
        if strong is not None:
            result["utilization"] = 100.0 * moment / strong
            if moment > strong * (1.0 + 1e-9):
                ctx.warn(
                    "pile_yields",
                    f"The moment is {100.0 * moment / strong:.4g} % of the yield moment. The pile forms plastic hinges and the elastic charts end.",
                )
        return result
    crust, gamma, cohesion = v["crust_thickness"], v["crust_unit_weight"], v["crust_cohesion"]
    _need(v, ("crust_thickness", "crust_unit_weight", "crust_friction_angle"), "the pressure of the soil")
    passive = math.tan(math.radians(45.0 + v["crust_friction_angle"] / 2.0)) ** 2
    top = passive * v["surcharge"] + 2.0 * cohesion * math.sqrt(passive)

    def slab(z1: float, z2: float) -> tuple[float, float]:
        # resultant per metre of width and its moment about the bottom of the liquefied layer
        a, b = top + passive * gamma * z1, top + passive * gamma * z2
        h = z2 - z1
        force = 0.5 * (a + b) * h
        return force, force * (crust + thick - z2) + h**2 * (2.0 * a + b) / 6.0

    if method == "row_gb50011":
        _need(v, ("row_width", "liquefied_unit_weight"), "the method of GB 50011")
        wide = v["row_width"]
        force, moment = (wide * x for x in slab(0.0, crust))
        above = v["surcharge"] + gamma * crust
        inner = v["liquefied_unit_weight"]
        soft = wide * (above * thick + inner * thick**2 / 2.0) / 3.0
        turn = wide * (above * thick**2 / 2.0 + inner * thick**3 / 6.0) / 3.0
        result = {
            "crust_force": force,
            "liquefied_force": soft,
            "total_force": force + soft,
            "base_moment": moment + turn,
        }
    else:
        _need(v, ("pile_diameter",), "the method of GEC 3")
        times = 2.0 if v["crust_soil"] == "cohesive" else 3.0
        deep = v["cap_depth"]
        if deep > crust:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the cap reaches below the crust.",
                hint="The rule for the width of the cap holds inside the crust.",
            )
        force = moment = 0.0
        if deep > 0.0:
            _need(v, ("cap_width",), "a cap in the crust")
            force, moment = ((v["cap_width"] + 2.0 * deep) * x for x in slab(0.0, deep))
        lower = slab(deep, crust)
        wide = times * v["pile_diameter"] * v["pile_count"]
        force += wide * lower[0]
        moment += wide * lower[1]
        result = {
            "crust_force": force,
            "total_force": force,
            "base_moment": moment,
            "pile_width": times * v["pile_diameter"],
        }
    result["force_per_pile"] = result["total_force"] / v["pile_count"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Soil that spreads sideways after liquefaction: load on piles (GB 50011, FHWA)",
        version="1.0.0",
        summary="Force and moment on a row of piles from a crust that slides on liquefied soil, or the bending moment and shear of one pile from a given ground displacement, to GB 50011-2010, 4.3.10 and 4.4.6, and FHWA GEC 3, 7.4 and 10.9.",
        keywords=(
            "滑动的土 推桩",
            "地震 土 推力 桩",
            "sliding ground pushes on piles in an earthquake",
            "lateral spreading",
            "liquefaction",
            "kinematic load",
            "pile bending moment",
            "passive pressure",
            "crust",
            "slope near a river",
            "earthquake",
            "液化侧向扩展",
            "侧向流动",
            "液化土侧压力",
            "桩的侧向推力",
            "被动土压力",
            "非液化上覆土层",
            "地震",
            "桩身弯矩",
            "GB 50011",
        ),
        inputs=(
            Param(
                "method",
                "row_gb50011: passive pressure of the crust and one third of the total vertical stress in the liquefied soil, over the width of the pile row. piles_fhwa: passive pressure of the crust on 2 or 3 pile widths and on the cap. displacement: moment and shear of one elastic pile from the slip of the crust.",
                kind="choice",
                choices=("row_gb50011", "piles_fhwa", "displacement"),
            ),
            positive("liquefied_thickness", "Thickness of the liquefied layer.", "m", "T"),
            positive("crust_thickness", "Thickness of the soil above that does not liquefy.", "m", "h", False),
            positive("crust_unit_weight", "Unit weight of this soil.", "kN/m**3", "γ", False),
            Param(
                "crust_friction_angle",
                "Friction angle of this soil.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_max=50.0,
            ),
            zero(
                "crust_cohesion",
                "Cohesion of this soil. Clay with a low cohesion by mistake gives a load that is too small.",
                "kPa",
                "c",
                "soil without cohesion",
            ),
            zero("surcharge", "Load on the ground.", "kPa", "q", "no load on the ground"),
            positive("liquefied_unit_weight", "Saturated unit weight of the liquefied soil.", "kN/m**3", "γ_s", False),
            positive(
                "row_width",
                "Width between the outer edges of the edge piles, at right angles to the movement.",
                "m",
                "W",
                False,
            ),
            Param(
                "pile_count",
                "Number of piles that take the load.",
                unit="1",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="one pile",
            ),
            Param(
                "crust_soil",
                "Soil of the crust: 2 pile widths count for cohesive soil, 3 for soil without cohesion.",
                kind="choice",
                choices=("cohesive", "cohesionless"),
                default="cohesionless",
                default_reason="gives the larger load",
            ),
            positive("cap_width", "Width of the pile cap at right angles to the movement.", "m", "B_c", False),
            zero("cap_depth", "Depth of the underside of the cap below the ground.", "m", "d_c", "no cap in the crust"),
            positive("pile_diameter", "Outer diameter of the pile.", "m", "D", False),
            positive(
                "soil_modulus",
                "Young's modulus of the firm soil above and below the liquefied layer.",
                "MPa",
                "E_s",
                False,
            ),
            positive("bending_stiffness", "Bending stiffness of the pile.", "kN*m**2", "EI", False),
            positive("displacement", "Slip of the crust against the firm ground below.", "mm", "Δ", False),
            positive("yield_moment", "Yield moment of the pile.", "kN*m", "M_y", False),
        ),
        outputs=(
            Output("total_force", "Force of the soil on all piles and the cap.", "kN", "P"),
            Output("crust_force", "Part from the crust.", "kN", "P_c"),
            Output("liquefied_force", "Part from the liquefied layer.", "kN", "P_l"),
            Output("base_moment", "Moment of the force about the bottom of the liquefied layer.", "kN*m", "M_b"),
            Output("force_per_pile", "Force for each pile.", "kN", "P_1"),
            Output("pile_width", "Width of soil that pushes on one pile.", "m", "b_p"),
            Output("pile_moment", "Largest bending moment of the pile.", "kN*m", "M_max"),
            Output("pile_shear", "Largest shear of the pile.", "kN", "V_max"),
            Output("stiffness_number", "Number that sets the shape of the pile.", "1", "β"),
            Output(
                "moment_depth",
                "Distance of the largest moments from the liquefied layer, above and below it.",
                "m",
                "L_m",
            ),
            Output("utilization", "Moment over yield moment.", "percent", "η"),
        ),
        formulas=(
            "K_p = tan²(45° + φ/2)",
            "p(z) = K_p·(q + γ·z) + 2·c·√K_p",
            "P_c = b·∫ p(z) dz, b = W, or 2·D and 3·D for each pile, B_c + 2·d_c for the cap",
            "P_l = W·∫ (q + γ·h + γ_s·z)/3 dz",
            "β = E_s·T²·D²/EI",
            "L_m = D·(0.5 − log β)",
            "M_max = 0.09·β^0.45·EI·Δ/(T·D)",
            "V_max = 0.17·β^0.68·EI·Δ/(T²·D)",
        ),
        assumptions=(
            "The crust moves enough to reach its full passive pressure.",
            "The charts are fits to finite element results of Lam and others (2007) for one elastic pile. The print of the power of β in the shear chart is not sharp: 0.68 or 0.69. The two differ by less than 7 %.",
            "The moment method of GEC 3 leaves the push of the liquefied soil to a separate estimate from its residual strength.",
        ),
        limitations=(
            SCOPE,
            "Both codes advise against building where the ground can spread. Improve or hold back the soil first.",
            "The passive force is an upper limit. If the piles are stronger than it, the soil flows around them.",
            "The inertia of the building is not included.",
            "For a pile group the displacement method gives the value of one pile without group effect.",
        ),
        sources=(
            gb50011(
                "4.3.10 with commentary, 4.4.6",
                "Pressure of the crust and of the liquefied layer, width of the pile row.",
            ),
            gec3(
                "7.4 and 10.9, Figures 10-35 to 10-37",
                "Width of passive pressure, moment and shear from ground displacement.",
            ),
        ),
        related=(
            "mechanical/C-6108",
            "mechanical/C-6608",
            "mechanical/C-2503",
        ),
        formula=_formula,
    )
)
