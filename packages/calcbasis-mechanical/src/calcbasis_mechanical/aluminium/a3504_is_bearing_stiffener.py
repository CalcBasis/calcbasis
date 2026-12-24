"""mechanical/A-3504 — webs and stiffeners under point loads (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, bad, load, need, positive
from ._is8147 import IS_NOTE, PROOF_C, ULT, buckling, is8147

CALC_ID = "mechanical/A-3504"


def _formula(v, ctx):
    depth, t, load = v["clear_depth"], v["web_thickness"], v["load"]
    stiff = v["stiff_bearing"]
    if stiff > 0.5 * v["overall_depth"]:
        stiff = 0.5 * v["overall_depth"]
        ctx.warn("stiff_length", "At most half the depth of the beam counts as stiff bearing.")
    width = stiff + 0.5 * v["overall_depth"]
    slenderness = 1.73 * depth / t
    stress, _ = buckling(slenderness, v["proof_compression"], v["ultimate_strength"])
    alone = stress * width * t / 1.0e3
    out = {"web_slenderness": slenderness, "web_stress": stress, "bearing_width": width, "web_load": alone}
    out["web_utilization"] = load / alone
    if load > alone * (1.0 + EPS):
        ctx.warn("stiffener_needed", "The web needs a bearing stiffener at this load.")
    if v["stiffener_area"] is not None:
        radius = need(v, "stiffener_radius", "The check of the stiffener")
        ratio = 0.7 * (v["stiffener_length"] or depth) / radius
        allowed, _ = buckling(ratio, v["proof_compression"], v["ultimate_strength"])
        out |= {"stiffener_slenderness": ratio, "stiffener_stress": allowed}
        out["utilization"] = 0.75 * load * 1.0e3 / (allowed * v["stiffener_area"])
        if out["utilization"] > 1.0 + EPS:
            ctx.warn("limit_exceeded", "The bearing stiffener is too weak.")
    if v["flange_thickness"] is not None:
        share = 1.0 if v["total_load"] is None else load / v["total_load"]
        if share > 1.0 + EPS:
            raise bad("The reaction is above the total load on the beam.", "Check load and total_load.")
        out["torsion_inertia"] = v["overall_depth"] ** 3 * v["flange_thickness"] / 250.0 * share
        out["seat_width"] = v["overall_depth"] / 3.5
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium webs and bearing stiffeners under point loads (IS 8147)",
        version="1.0.0",
        summary=(
            "Load that an aluminium web carries without a bearing stiffener, strut check of the stiffener, "
            "and its stiffness against twisting at supports, by IS 8147."
        ),
        keywords=(
            "IS 8147 bearing stiffener",
            "aluminium web crushing concentrated load reaction",
            "bearing stiffener strut three quarters load",
            "铝合金 印标 承压加劲肋",
            "铝合金 IS 8147 腹板 集中荷载 支座",
        ),
        inputs=(
            load("load", "Point load or support reaction.", "kN", "R"),
            positive("overall_depth", "Overall depth of the beam with flange plates.", "mm", "d_o"),
            positive("clear_depth", "Depth of the web between fillets or toes of the flange angles.", "mm", "d"),
            positive("web_thickness", "Thickness of the web.", "mm", "t"),
            load(
                "stiff_bearing",
                "Length of the bearing that does not bend; at most half the beam depth counts.",
                "mm",
                "b_s",
            ),
            PROOF_C,
            ULT,
            positive(
                "stiffener_area",
                "Area of the stiffener pair with 20·t of web on each side of its middle line.",
                "mm**2",
                "A_s",
                required=False,
            ),
            positive(
                "stiffener_radius",
                "Its radius of gyration about the axis parallel to the web.",
                "mm",
                "r_s",
                required=False,
            ),
            positive(
                "stiffener_length",
                "Length of the stiffener; leave out to use the web depth.",
                "mm",
                "L_s",
                required=False,
            ),
            positive(
                "flange_thickness",
                (
                    "Largest thickness of the compression flange, if the stiffener alone keeps the support from "
                    "twisting."
                ),
                "mm",
                "t_o",
                required=False,
            ),
            positive("total_load", "Total load on the beam, for the same check.", "kN", "W", required=False),
        ),
        outputs=(
            Output("web_load", "Load that the web carries without a stiffener.", "kN", "R_w"),
            Output("web_utilization", "Load over this value; above 1 a stiffener is needed.", "1", "U_w"),
            Output("web_slenderness", "Slenderness of the web.", "1", "λ_w"),
            Output("web_stress", "Permissible stress in the web.", "MPa", "p_c"),
            Output("bearing_width", "Length of web that carries the load.", "mm", "b"),
            Output("stiffener_slenderness", "Slenderness of the stiffener.", "1", "λ_s"),
            Output("stiffener_stress", "Permissible stress of the stiffener as a strut.", "MPa", "p_s"),
            Output(
                "utilization", "Three quarters of the load over the strength of the stiffener; at most 1.", "1", "U"
            ),
            Output(
                "torsion_inertia",
                "Least second moment of area of the stiffener pair about the web, against twisting.",
                "mm**4",
                "I_min",
            ),
            Output("seat_width", "Least width of the seat unless the beam is bolted down.", "mm", "w_min"),
        ),
        formulas=(
            "λ_w = 1.73·d/t, p_c from the curve of A-2401",
            "b = min(b_s, d_o/2) + d_o/2, R_w = p_c·t·b",
            "λ_s = 0.7·L_s/r_s, p_s from the same curve",
            "U = 0.75·R/(p_s·A_s)",
            "I_min = d_o³·t_o/250·R/W, w_min = d_o/3.5",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "The load acts in the plane of the web.",
        ),
        limitations=(
            IS_NOTE,
            (
                "The bearing stress at the end of the stiffener, on the area clear of the root, and its "
                "fasteners or welds must be checked too."
            ),
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("8.3.6.3", "Bearing stiffeners."),),
        related=(
            "mechanical/A-5304",
            "mechanical/A-3501",
            "mechanical/A-6208",
            "mechanical/A-5302",
        ),
        formula=_formula,
    )
)
