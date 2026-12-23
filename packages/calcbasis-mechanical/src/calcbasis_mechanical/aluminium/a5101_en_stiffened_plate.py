"""mechanical/A-5101 — aluminium plates with lengthwise stiffeners in compression (EN 1999-1-1)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import (
    CLASS,
    EN_NOTE,
    EPS,
    FLEXURAL,
    GAMMA_1,
    GAMMA_2,
    PROOF,
    ULTIMATE,
    YOUNG,
    bad,
    choice,
    en1999,
    load,
    need,
    optional,
    passes,
    positive,
    reduction,
)

CALC_ID = "mechanical/A-5101"


def _formula(v, ctx):
    width, thickness, length, inertia = v["width"], v["thickness"], v["length"], v["inertia"]
    kind = v["stiffeners"]
    if kind == "multiple":
        spring = 8.9 * YOUNG * thickness**3 / width**3
    else:
        edge = need(v, "edge_width", "One or two stiffeners")
        if kind == "one":
            if edge >= width:
                raise bad("The stiffener lies outside the plate.", "edge_width is the distance to one long edge.")
            spring = 0.27 * YOUNG * thickness**3 * width / (edge * (width - edge)) ** 2
        else:
            if edge > width / 2.0 * (1.0 + EPS):
                raise bad("The two stiffeners cross over.", "edge_width is at most half the width.")
            spring = 1.1 * YOUNG * thickness**3 / (edge**2 * (3.0 * width - 4.0 * edge))
    wave = pi * (YOUNG * inertia / spring) ** 0.25
    if length < wave:
        critical = pi**2 * YOUNG * inertia / length**2 + length**2 * spring / pi**2
    else:
        critical = 2.0 * sqrt(spring * YOUNG * inertia)
    area = v["effective_area"]
    relative = sqrt(area * v["proof_strength"] / critical)
    chi = reduction(relative, *FLEXURAL[v["buckling_class"]])
    strength = v["proof_strength"] / v["gamma_m1"]
    out = {"column_resistance": chi * area * strength / 1.0e3}
    if v["net_area"] is not None:
        out["net_resistance"] = v["net_area"] * need(v, "ultimate_strength", "The net section") / v["gamma_m2"] / 1.0e3
    lowest = min(out.values())
    use = v["force"] / lowest
    if v["inplane_inertia"] is not None:
        out["moment_resistance"] = (
            chi * v["inplane_inertia"] / need(v, "outer_distance", "The moment resistance") * strength / 1.0e6
        )
    passes(ctx, use, "The plate")
    return {
        "utilization": use,
        "resistance": lowest,
        **out,
        "critical_force": critical / 1.0e3,
        "relative_slenderness": relative,
        "reduction_factor": chi,
        "half_wavelength": min(wave, length),
        "plate_spring": spring,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium plates with lengthwise stiffeners (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Compression resistance of an aluminium plate with one, two or many open lengthwise stiffeners "
            "by Eurocode 9. The stiffeners buckle as columns on the elastic bed of the plate."
        ),
        keywords=(
            "stiffened plate compression aluminium Eurocode 9",
            "longitudinal stiffener plate buckling aluminum panel",
            "EN 1999 6.6.2 multi-stiffened plating",
            "铝合金 加劲板 均匀受压",
            "欧标 纵向加劲肋 铝板 屈曲",
        ),
        inputs=(
            load("force", "Design compression force on the whole plate.", "kN", "N_Ed"),
            positive("length", "Length between cross supports.", "mm", "L"),
            positive("width", "Width between the held long edges.", "mm", "b"),
            positive("thickness", "Thickness of the plate.", "mm", "t"),
            choice(
                "stiffeners",
                ("one, two at the same distance from the edges, or multiple (three or more, evenly spaced)."),
                "one",
                "two",
                "multiple",
            ),
            positive(
                "edge_width",
                "One or two stiffeners: distance from a stiffener to the nearer long edge.",
                "mm",
                "b_1",
                required=False,
            ),
            positive(
                "inertia",
                ("Second moment of area of plate and stiffeners over the whole width, for bending out of the plane."),
                "mm**4",
                "I_y",
            ),
            positive(
                "effective_area",
                "Effective area of plate and stiffeners, with local buckling and soft zones.",
                "mm**2",
                "A_eff",
            ),
            positive(
                "net_area", "Net area at holes and welds, with ρ_u in soft zones.", "mm**2", "A_net", required=False
            ),
            positive(
                "inplane_inertia",
                "For a moment in the plane: effective second moment of area in the plane.",
                "mm**4",
                "I_eff",
                required=False,
            ),
            positive(
                "outer_distance",
                "For a moment in the plane: distance from the centre to the outermost stiffener.",
                "mm",
                "y_st",
                required=False,
            ),
            CLASS,
            PROOF,
            optional(ULTIMATE),
            GAMMA_1,
            GAMMA_2,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("resistance", "Lowest resistance to compression.", "kN", "N_Rd"),
            Output("column_resistance", "Resistance to buckling.", "kN", "N_c,Rd"),
            Output("net_resistance", "Resistance at holes and welds.", "kN", "N_u,Rd"),
            Output("moment_resistance", "Buckling resistance to a moment in the plane.", "kN*m", "M_o,Rd"),
            Output("critical_force", "Elastic buckling load.", "kN", "N_cr"),
            Output("relative_slenderness", "Relative slenderness.", "1", "λ_rel"),
            Output("reduction_factor", "Reduction factor.", "1", "χ"),
            Output("half_wavelength", "Half wavelength of the buckles, at most L.", "mm", "l_w"),
            Output("plate_spring", "Spring stiffness of the plate.", "MPa", "c", intermediate=True),
        ),
        formulas=(
            "one: c = 0.27·E·t³·b/(b_1²·(b − b_1)²); two: c = 1.1·E·t³/(b_1²·(3·b − 4·b_1))",
            "multiple: c = 8.9·E·t³/b³",
            "l_w = π·(E·I_y/c)^0.25",
            "N_cr = π²·E·I_y/L² + L²·c/π² for L < l_w, otherwise 2·√(c·E·I_y)",
            "λ_rel = √(A_eff·f_o/N_cr), χ from the column curve (A-2202)",
            "N_c,Rd = χ·A_eff·f_o/γ_M1, N_u,Rd = A_net·f_u/γ_M2",
            "M_o,Rd = χ·I_eff·f_o/(y_st·γ_M1), U = N_Ed/min(N_c,Rd; N_u,Rd)",
        ),
        assumptions=(("All four edges of the plate are held. The stiffeners run the whole length and twist easily."),),
        limitations=(
            EN_NOTE,
            ("Closed stiffeners, corrugated plates and hollow panels: take the buckling load of A-5104."),
            ("If the force falls along the plate, it may be checked at 0.4·l_w from the end with the larger force."),
        ),
        sources=(en1999("6.6.2 and 6.6.3", "Stiffened plates under compression and in-plane moment."),),
        related=(
            "mechanical/A-5104",
            "mechanical/A-5001",
            "mechanical/A-1603",
        ),
        formula=_formula,
    )
)
