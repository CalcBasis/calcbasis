"""mechanical/T-2005 — shop-assembled tank by API 650, Appendix J."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CORROSION, GRAVITY, GRAVITY_INPUT, OTHER_EDITIONS, api650, optional_zero, positive

CALC_ID = "mechanical/T-2005"
LARGEST = 6.0  # m
STRESS = 145.0  # MPa
EFFICIENCY = {"spot": 0.85, "none": 0.70}


def _formula(v, ctx):
    d, allowance, eff = v["diameter"], v["corrosion_allowance"], EFFICIENCY[v["radiography"]]
    if v["specific_gravity"] < 1.0:
        ctx.warn("water_counts", "Appendix A counts at least the weight of water, so G = 1 is used.")
    gravity = max(v["specific_gravity"], 1.0)
    calculated = 4.9 * d * max(v["liquid_level"] - 0.3, 0.0) * gravity / (eff * STRESS) + allowance
    least = 4.8 if d <= 3.2 * (1.0 + 1e-9) else 6.0
    required = max(calculated, least)
    if required > 13.0 * (1.0 + 1e-9):
        ctx.warn("thick_plate", "Plates above 13 mm have to be chosen by the toughness rules of section 4 of API 650.")
    result = {
        "required_thickness": required,
        "calculated_thickness": calculated,
        "minimum_thickness": least,
        "bottom_thickness": 6.0 + v["bottom_allowance"],
        "joint_efficiency": eff,
    }
    if v["nominal_thickness"] is not None:
        result["utilization"] = 100.0 * required / v["nominal_thickness"]
        if result["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("too_thin", f"The shell needs {required:.4g} mm.")
    if v["empty_mass"] is not None:
        lug = 2.0 * v["empty_mass"] * GRAVITY / v["lugs"] / 1000.0
        result |= {"lug_load": lug, "lug_breaking_load": 4.0 * lug}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix J shop-assembled tank",
        version="1.0.0",
        summary="Shell and bottom thickness of a tank that is built in the shop and delivered in one piece (up to 6 m diameter), and the load of its lifting lugs, by API 650, Appendix J.",
        keywords=(
            "API 650 Appendix J",
            "shop-assembled storage tank",
            "shop built tank shell thickness",
            "tank lifting lug load",
            "车间组装储罐",
            "工厂制造小罐",
            "储罐吊耳载荷",
        ),
        inputs=(
            positive("diameter", "Nominal tank diameter.", "m", "D", hard_max=LARGEST),
            positive("liquid_level", "Design liquid level above the tank bottom.", "m", "H"),
            GRAVITY_INPUT,
            CORROSION,
            optional_zero(
                "bottom_allowance",
                "Corrosion allowance of the bottom.",
                "mm",
                "CA_b",
                "added only where it is specified, J.3.7",
            ),
            Param(
                "radiography",
                "Radiography of the vertical welds.",
                kind="choice",
                choices=tuple(EFFICIENCY),
                default="spot",
                default_reason="API 650, A.3.4; none needs an agreement of purchaser and manufacturer",
            ),
            positive("nominal_thickness", "Nominal shell thickness to check.", "mm", "t_n", required=False),
            positive("empty_mass", "Mass of the empty tank, for the lifting lugs.", "kg", "m", required=False),
            Param(
                "lugs",
                "Number of lifting lugs that carry the tank together.",
                symbol="n",
                unit="1",
                whole=True,
                default=2,
                default_reason="the smallest number by J.3.8.2",
                hard_min=2.0,
                hard_max=20.0,
            ),
        ),
        outputs=(
            Output("required_thickness", "Smallest nominal shell thickness.", "mm", "t_req"),
            Output("calculated_thickness", "Thickness from the liquid, with corrosion allowance.", "mm", "t"),
            Output("minimum_thickness", "Smallest nominal thickness for the diameter.", "mm", "t_min"),
            Output("bottom_thickness", "Smallest nominal bottom thickness.", "mm", "t_b"),
            Output("joint_efficiency", "Joint efficiency.", "1", "E"),
            Output("utilization", "Needed over given nominal shell thickness.", "percent", "η"),
            Output("lug_load", "Load of one lug, from twice the empty weight.", "kN", "P_L"),
            Output("lug_breaking_load", "Load that one lug has to stand before it breaks.", "kN", "P_u"),
        ),
        formulas=(
            "t = 4.9·D·(H − 0.3)·G/(E·145) + CA, D and H in m, t in mm, 145 MPa, G at least 1",
            "t_min = 4.8 mm for D ≤ 3.2 m, 6 mm above; t_req = max(t, t_min), η = t_req/t_n",
            "t_b = 6 mm + CA_b",
            "P_L = 2·m·g/n, P_u = 4·P_L",
        ),
        assumptions=(
            "The tank is shipped in one piece. The lugs share the load equally, and the pull on each lug is in its own plane.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Slanted slings load the lugs more than this; take the angle into account.",
            "Wind can tip such narrow tanks over; check mechanical/T-5101. Roof, openings and transport need their own checks.",
        ),
        sources=(
            api650(
                "J.1 to J.3 and A.4.1",
                "Scope, smallest plates, the formula of Appendix A and the lifting lugs with twice the empty weight and a safety factor of 4.",
            ),
        ),
        related=("mechanical/T-2004", "mechanical/T-3001", "mechanical/T-5101", "mechanical/T-1006"),
        formula=_formula,
    )
)
