"""mechanical/A-9208 — buckling of dished and conical ends (EN 1999-1-5)."""

from __future__ import annotations

from math import cos, radians, sin, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import CLASS, EPS, GAMMA_1, POISSON, PROOF, YOUNG, choice, load, need, outside, passes, positive
from ._sheet_shell import SHELL_NOTE, TOLERANCE, en1999_5, imperfection

CALC_ID = "mechanical/A-9208"


def _formula(v, ctx):
    radius, t, knuckle, proof = v["radius"], v["thickness"], v["knuckle_radius"], v["proof_strength"]
    outer, dish = v["side"] == "external", v["shape"] == "dished"
    wall, young = v["cylinder_thickness"], YOUNG
    if t > wall * (1.0 + EPS):
        raise outside(CALC_ID, "the end is thicker than the cylinder.", "The rules need t_T ≤ t_C.")
    if not 35.0 * (1.0 - EPS) <= radius / wall <= 1250.0 * (1.0 + EPS):
        raise outside(CALC_ID, "r/t_C is not between 35 and 1250.", "Change the thickness of the cylinder.")
    if knuckle > 0.4 * radius * (1.0 + EPS):
        raise outside(CALC_ID, "the knuckle radius is above 0.4·r.", "Use a smaller knuckle.")
    if not 1.0 * (1.0 - EPS) <= 1000.0 * proof / young <= 4.0 * (1.0 + EPS):
        raise outside(CALC_ID, "the proof strength is not between 70 and 280 MPa.", "Use the general rules for shells.")
    bend = knuckle / radius
    if dish:
        sphere = need(v, "dish_radius", "A dished end")
        if not 1.2 * (1.0 - EPS) <= sphere / radius <= 3.0 * (1.0 + EPS):
            raise outside(CALC_ID, "r_S/r is not between 1.2 and 3.", "Change the radius of the dish.")
        slope = (radius - knuckle) / (sphere - knuckle)
        if outer:
            edge = max(0.105 * (wall / radius) ** 0.19, 0.088 * bend**0.23)
            critical = (
                1.21 * (sphere / radius) ** 2 * edge ** (0.7 * sqrt(sphere / radius - 1.0)) * young * (t / sphere) ** 2
            )
        else:
            critical = 100.0 * young * (1.85 * bend + 0.68) * (t / sphere) ** 2.45
    else:
        angle = need(v, "half_angle", "A conical end")
        if not 45.0 * (1.0 - EPS) <= angle <= 75.0 * (1.0 + EPS):
            raise outside(
                CALC_ID,
                "the half angle of the cone is not between 45° and 75°.",
                "Check a steeper cone with mechanical/A-9206.",
            )
        turn = radians(angle)
        slope = cos(turn)
        if outer:
            mean = min(radius, radius - knuckle * (1.0 - slope) + sqrt(knuckle * t) * sin(turn))
            critical = 2.42 / (1.0 - POISSON**2) ** 0.75 * young * sin(turn) * slope**1.5 * (t / mean) ** 2.5
        elif knuckle == 0.0:
            critical = 1000.0 * young * (56300.0 / angle**2.5 - 0.71) * (t / (2.0 * radius)) ** 3
        else:
            eta = need(v, "knuckle_factor", "A conical end with a knuckle under internal pressure")
            critical = 1000.0 * eta * young * bend / 2.0 * (t / (2.0 * radius)) ** 3
    if outer:
        squash = (
            proof
            * (14.5 - 450.0 * proof / young)
            * (1.0 + 2.0 * bend + 7.13 * bend**2)
            * slope
            / (2.0 * radius / t) ** 1.5
        )
    else:
        squash = (
            proof
            * (1.2 - 120.0 * proof / young)
            * (1.0 + 3.9 * bend + 67.0 * bend**2)
            * slope
            / (2.0 * radius / t) ** 1.25
        )
    slender = sqrt(squash / critical)
    tolerance = "3" if v["tolerance_class"] == "4" else v["tolerance_class"]
    dent, chi = imperfection("axial", v["buckling_class"], tolerance, slender, proof)
    limit = dent * chi * squash / v["gamma_m1"]
    use = v["pressure"] / 1.0e3 / limit
    passes(ctx, use, "The end")
    return {
        "pressure_resistance": limit * 1.0e3,
        "utilization": use,
        "critical_pressure": critical * 1.0e3,
        "squash_pressure": squash * 1.0e3,
        "slenderness": slender,
        "imperfection_factor": dent,
        "buckling_factor": chi,
        "edge_cosine": slope,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Dished and conical ends of aluminium vessels, buckling (EN 1999-1-5)",
        version="1.0.0",
        summary=(
            "Pressure that a dished or conical aluminium vessel end can resist from outside or inside "
            "before it buckles or yields at the knuckle, by Eurocode 9 part 1-5."
        ),
        keywords=(
            "torispherical head buckling aluminium",
            "toriconical end aluminum tank internal pressure knuckle buckling",
            "EN 1999-1-5 annex B vessel ends",
            "铝制 碟形封头 外压 内压 失稳",
            "EN 1999-1-5 附录 B 锥形封头 折边",
        ),
        inputs=(
            choice(
                "shape",
                "dished: part of a sphere with a knuckle; conical: a cone with or without a knuckle.",
                "dished",
                "conical",
            ),
            choice("side", "Side on which the pressure acts.", "external", "internal"),
            positive("radius", "Mean radius of the cylinder.", "mm", "r"),
            positive("thickness", "Thickness of the end.", "mm", "t_T"),
            positive("cylinder_thickness", "Thickness of the cylinder next to the end.", "mm", "t_C"),
            load("knuckle_radius", "Radius of the knuckle; 0 for a sharp corner.", "mm", "r_T"),
            positive("dish_radius", "Dished end: radius of the sphere.", "mm", "r_S", required=False),
            positive(
                "half_angle",
                "Conical end: angle between the axis and the wall.",
                "deg",
                "α",
                hard_max=90.0,
                required=False,
            ),
            positive(
                "knuckle_factor",
                "Conical end with a knuckle under internal pressure: parameter η of figure B.3.",
                "1",
                "η",
                hard_max=6.0,
                required=False,
            ),
            PROOF,
            GAMMA_1,
            CLASS,
            TOLERANCE,
            load(
                "pressure",
                "Design pressure on that side.",
                "kPa",
                "p_Ed",
                default=0.0,
                default_reason="Resistance only.",
            ),
        ),
        outputs=(
            Output("pressure_resistance", "Largest design pressure.", "kPa", "p_Rd"),
            Output("utilization", "Pressure over resistance; at most 1.", "1", "U"),
            Output("critical_pressure", "Elastic critical pressure.", "kPa", "p_cr"),
            Output("squash_pressure", "Pressure at which the end yields without buckling.", "kPa", "p_Rk"),
            Output("slenderness", "Slenderness of the end.", "1", "λ_θ"),
            Output("imperfection_factor", "Factor for dents.", "1", "α_θ"),
            Output("buckling_factor", "Buckling factor of the perfect shell.", "1", "χ_θ"),
            Output("edge_cosine", "Cosine of the wall angle at the knuckle.", "1", "c_α", intermediate=True),
        ),
        formulas=(
            "p_Rd = α_θ·χ_θ·p_Rk/γ_M1, λ_θ = √(p_Rk/p_cr)",
            "outside, dished: p_cr = 1.21·(r_S/r)²·β^(0.7·√(r_S/r − 1))·E·(t_T/r_S)²",
            "β = max(0.105·(t_C/r)^0.19, 0.088·(r_T/r)^0.23)",
            "outside, conical: p_cr = 2.42/(1 − ν²)^0.75·E·sin α·cos^1.5 α·(t_T/r')^2.5",
            "r' = r − r_T·(1 − cos α) + √(r_T·t_T)·sin α ≤ r",
            ("outside: p_Rk = f_o·(14.5 − 450·f_o/E)·(1 + 2·r_T/r + 7.13·(r_T/r)²)·cos α/(2·r/t_T)^1.5"),
            "inside, dished: p_cr = 100·E·(1.85·r_T/r + 0.68)·(t_T/r_S)^2.45",
            "inside, conical: p_cr = 1000·E·k·(t_T/(2·r))³, k = 56300/α^2.5 − 0.71 or η·r_T/(2·r)",
            "inside: p_Rk = f_o·(1.2 − 120·f_o/E)·(1 + 3.9·r_T/r + 67·(r_T/r)²)·cos α/(2·r/t_T)^1.25",
            "dished: cos α = (r − r_T)/(r_S − r_T)",
        ),
        assumptions=(
            "The pressure is even and acts at right angles to the wall.",
            "The cylinder next to the end is at least as thick as the end.",
            (
                "For a dished end the angle at the knuckle follows from the geometry; the range of 45° to 75° "
                "is applied to cones only."
            ),
        ),
        limitations=(
            SHELL_NOTE,
            (
                "For internal pressure the printed formula of the code has a minus sign (1.2 − 120·f_o/E) where "
                "its own figure B.4 fits a plus sign. The printed formula is used, which gives the lower "
                "resistance."
            ),
            "Leaks, fatigue and the strength of the centre of the end are separate checks.",
            "A code for pressure vessels may ask for more.",
        ),
        sources=(en1999_5("Annex B, (B.1) to (B.17), tables B.1 to B.4", "Toriconical and torispherical ends."),),
        related=(
            "mechanical/A-9202",
            "mechanical/A-9206",
            "mechanical/A-9201",
        ),
        formula=_formula,
    )
)
