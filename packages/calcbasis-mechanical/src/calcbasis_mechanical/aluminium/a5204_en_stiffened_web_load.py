"""mechanical/A-5204 — point loads on aluminium webs with a lengthwise stiffener (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, GAMMA_1, YOUNG, en1999, load, outside, passes, positive

CALC_ID = "mechanical/A-5204"


def _formula(v, ctx):
    web, flange, clear, spacing = v["web_thickness"], v["flange_thickness"], v["web_depth"], v["stiffener_spacing"]
    near = v["stiffener_distance"] / clear
    if not 0.05 * (1.0 - EPS) <= near <= 0.3 * (1.0 + EPS):
        raise outside(
            CALC_ID,
            "the stiffener must lie at 0.05 to 0.3 of the web depth from the loaded flange.",
            "Move the stiffener, or use A-3501.",
        )
    stiff = min(v["bearing_length"], clear)
    size = min(10.9 * v["stiffener_inertia"] / (clear * web**3), 13.0 * (spacing / clear) ** 3 + 210.0 * (0.3 - near))
    factor = 6.0 + 2.0 * (clear / spacing) ** 2 + (5.44 * v["stiffener_distance"] / spacing - 0.21) * sqrt(size)
    if factor <= 0.0:
        raise outside(CALC_ID, "the buckling factor comes out negative.", "Use A-3501 without the stiffener.")
    critical = 0.9 * factor * YOUNG * web**3 / clear
    strength = v["web_strength"]
    first = (v["flange_strength"] or strength) * v["flange_width"] / (strength * web)

    def loaded(second):
        length = min(stiff + 2.0 * flange * (1.0 + sqrt(first + second)), spacing)
        return length, sqrt(length * web * strength / critical)

    length, slenderness = loaded(0.02 * (clear / flange) ** 2)
    if slenderness <= 0.5:
        length, slenderness = loaded(0.0)
    share = min(1.0, 0.5 / slenderness)
    resistance = share * length * web * strength / v["gamma_m1"] / 1.0e3
    use = v["force"] / resistance
    passes(ctx, use, "The web")
    return {
        "utilization": use,
        "resistance": resistance,
        "loaded_length": length,
        "reduction_factor": share,
        "buckling_factor": factor,
        "stiffener_size": size,
        "slenderness": slenderness,
        "critical_force": critical / 1.0e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Point loads on aluminium webs with a lengthwise stiffener (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Resistance of an aluminium web with a stiffener along the beam to a point load on the flange "
            "near it, by Eurocode 9, against crushing and local buckling."
        ),
        keywords=(
            "patch load longitudinally stiffened web aluminium",
            "crane wheel load web stiffener aluminum girder",
            "EN 1999 6.7.5.4 longitudinal stiffener kF",
            "铝合金 纵向加劲腹板 局部压力",
            "欧标 铝梁 纵向加劲肋 集中荷载",
        ),
        inputs=(
            load("force", "Design point load.", "kN", "F_Ed"),
            load(
                "bearing_length",
                "Length of stiff bearing on the flange, with a 1:1 spread through solid metal.",
                "mm",
                "s_s",
            ),
            positive("web_depth", "Depth of the web between the flanges.", "mm", "h_w"),
            positive("web_thickness", "Web thickness.", "mm", "t_w"),
            positive("stiffener_spacing", "Distance between stiffeners across the web.", "mm", "a"),
            positive("stiffener_distance", "Clear distance from the loaded flange to the stiffener.", "mm", "b_1"),
            positive(
                "stiffener_inertia",
                "Second moment of area of that stiffener with 15·t_w of web on both sides.",
                "mm**4",
                "I_sl",
            ),
            positive("flange_width", "Flange width; in box girders no more than 15·t_f each side.", "mm", "b_f"),
            positive("flange_thickness", "Flange thickness.", "mm", "t_f"),
            positive("web_strength", "0.2 % proof strength of the web.", "MPa", "f_ow"),
            positive(
                "flange_strength", "0.2 % proof strength of the flange, if different.", "MPa", "f_of", required=False
            ),
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("resistance", "Resistance to the point load.", "kN", "F_Rd"),
            Output("loaded_length", "Effective loaded length.", "mm", "l_y"),
            Output("reduction_factor", "Reduction factor for local buckling.", "1", "χ_F"),
            Output("buckling_factor", "Buckling factor.", "1", "k_F"),
            Output("stiffener_size", "Relative stiffness of the stiffener.", "1", "γ_s"),
            Output("slenderness", "Slenderness of the web.", "1", "λ_F", intermediate=True),
            Output("critical_force", "Elastic critical force.", "kN", "F_cr", intermediate=True),
        ),
        formulas=(
            "γ_s = 10.9·I_sl/(h_w·t_w³) ≤ 13·(a/h_w)³ + 210·(0.3 − b_1/h_w)",
            "k_F = 6 + 2·(h_w/a)² + (5.44·b_1/a − 0.21)·√γ_s",
            "F_cr = 0.9·k_F·E·t_w³/h_w, m_1 = f_of·b_f/(f_ow·t_w)",
            "m_2 = 0.02·(h_w/t_f)² if λ_F > 0.5, otherwise 0",
            "l_y = s_s + 2·t_f·(1 + √(m_1 + m_2)) ≤ a",
            "λ_F = √(l_y·t_w·f_ow/F_cr), χ_F = 0.5/λ_F ≤ 1",
            "F_Rd = χ_F·l_y·t_w·f_ow/γ_M1",
        ),
        assumptions=(
            ("The load acts on one flange, and shear in the web carries it away. The flanges are held sideways."),
        ),
        limitations=(
            EN_NOTE,
            (
                "If the stiffener is close to the flange but far below a, the formula can give less than the "
                "web without stiffener (A-3501)."
            ),
            "With bending also check A-5205.",
        ),
        sources=(en1999("6.7.5.2 to 6.7.5.5", "Resistance to transverse loads with longitudinal stiffeners."),),
        related=(
            "mechanical/A-3501",
            "mechanical/A-5205",
            "mechanical/A-5203",
        ),
        formula=_formula,
    )
)
