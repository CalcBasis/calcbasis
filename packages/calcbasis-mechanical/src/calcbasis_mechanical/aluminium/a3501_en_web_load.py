"""mechanical/A-3501 — aluminium webs under point loads and reactions (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, GAMMA_1, YOUNG, choice, en1999, load, need, passes, positive

CALC_ID = "mechanical/A-3501"


def _formula(v, ctx):
    web, flange, clear = v["web_thickness"], v["flange_thickness"], v["web_depth"]
    straight = v["straight_depth"] or clear
    kind, spacing = v["loading"], v["stiffener_spacing"]
    stiff = min(v["bearing_length"], straight)
    if stiff < v["bearing_length"]:
        ctx.warn("bearing_cut", "Only a bearing length up to the depth of the web counts.")
    web_strength, flange_strength = v["web_strength"], v["flange_strength"] or v["web_strength"]
    if kind == "near_end":
        gap = need(v, "end_distance", "A load near the end")
        factor = min(6.0, 2.0 + 6.0 * (stiff + gap) / straight)
    else:
        factor = (6.0 if kind == "one_flange" else 3.5) + (2.0 * (straight / spacing) ** 2 if spacing else 0.0)
    critical = 0.9 * factor * YOUNG * web**3 / clear
    first = flange_strength * v["flange_width"] / (web_strength * web)

    def loaded(second):
        size = stiff + 2.0 * flange * (1.0 + sqrt(first + second))
        if kind == "near_end":
            reach = min(stiff + gap, factor * YOUNG * web**2 / (2.0 * web_strength * clear))
            size = min(
                size,
                reach + flange * sqrt(first / 2.0 + (reach / flange) ** 2 + second),
                reach + flange * sqrt(first + second),
            )
        if spacing:
            size = min(size, spacing)
        return size, sqrt(size * web * web_strength / critical)

    length, slenderness = loaded(0.02 * (clear / flange) ** 2)
    if slenderness <= 0.5:
        length, slenderness = loaded(0.0)
    share = min(1.0, 0.5 / slenderness)
    resistance = share * length * web * web_strength / v["gamma_m1"] / 1.0e3
    use = v["force"] / resistance
    passes(ctx, use, "The web")
    return {
        "utilization": use,
        "resistance": resistance,
        "effective_length": share * length,
        "loaded_length": length,
        "reduction_factor": share,
        "slenderness": slenderness,
        "critical_force": critical / 1.0e3,
        "buckling_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium webs under point loads and reactions (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Resistance of the web of an extruded or welded aluminium beam to a point load or support reaction through "
            "the flange, by Eurocode 9, against crushing and local buckling."
        ),
        keywords=(
            "web crushing aluminium beam Eurocode 9",
            "patch loading aluminum web bearing",
            "point load on flange aluminium EN 1999 6.7.5",
            "欧标铝合金 腹板 集中荷载",
            "EN 1999 铝梁 支座反力 腹板承载力",
        ),
        inputs=(
            load("force", "Design point load or reaction.", "kN", "F_Ed"),
            choice(
                "loading",
                "one_flange if shear in the web carries the load away, both_flanges if it passes through to the other "
                "flange, near_end if it acts near an end without a stiffener.",
                "one_flange",
                "both_flanges",
                "near_end",
            ),
            load(
                "bearing_length",
                "Length of stiff bearing on the flange, with a 1:1 spread through solid metal.",
                "mm",
                "s_s",
            ),
            positive("web_depth", "Depth of the web between the flanges.", "mm", "h_w"),
            positive(
                "straight_depth",
                "Straight depth of the web between the fillets; the full depth if left out.",
                "mm",
                "b_w",
                required=False,
            ),
            positive("web_thickness", "Web thickness.", "mm", "t_w"),
            positive("flange_width", "Flange width; in box girders no more than 15·t_f each side.", "mm", "b_f"),
            positive("flange_thickness", "Flange thickness.", "mm", "t_f"),
            load("end_distance", "near_end: distance from the bearing to the end.", "mm", "c", required=False),
            positive(
                "stiffener_spacing", "Distance between stiffeners across the web, if any.", "mm", "a", required=False
            ),
            positive("web_strength", "0.2 % proof strength of the web.", "MPa", "f_ow"),
            positive(
                "flange_strength", "0.2 % proof strength of the flange, if different.", "MPa", "f_of", required=False
            ),
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("resistance", "Resistance to the point load.", "kN", "F_Rd"),
            Output("effective_length", "Effective length.", "mm", "L_eff"),
            Output("loaded_length", "Effective loaded length.", "mm", "l_y"),
            Output("reduction_factor", "Reduction factor for local buckling.", "1", "χ_F"),
            Output("slenderness", "Slenderness of the web.", "1", "λ_F", intermediate=True),
            Output("critical_force", "Elastic critical force.", "kN", "F_cr", intermediate=True),
            Output("buckling_factor", "Buckling factor.", "1", "k_F", intermediate=True),
        ),
        formulas=(
            "k_F = k_1 + 2·(b_w/a)², k_1 = 6 (one flange), 3.5 (both); end: 2 + 6·(s_s + c)/b_w ≤ 6",
            "F_cr = 0.9·k_F·E·t_w³/h_w, m_1 = f_of·b_f/(f_ow·t_w)",
            "m_2 = 0.02·(h_w/t_f)² if λ_F > 0.5, otherwise 0",
            "l_y = s_s + 2·t_f·(1 + √(m_1 + m_2)) ≤ a",
            "near end also l_y ≤ l_e + t_f·√(m_1/2 + (l_e/t_f)² + m_2) and l_e + t_f·√(m_1 + m_2)",
            "l_e = k_F·E·t_w²/(2·f_ow·h_w) ≤ s_s + c",
            "λ_F = √(l_y·t_w·f_ow/F_cr), χ_F = 0.5/λ_F ≤ 1, L_eff = χ_F·l_y",
            "F_Rd = L_eff·t_w·f_ow/γ_M1",
        ),
        assumptions=(
            "E = 70000 MPa. m_2 is first taken into account and dropped if the slenderness comes out at 0.5 or less.",
            "The flanges are held sideways.",
        ),
        limitations=(
            EN_NOTE,
            "Webs with stiffeners along the beam are not covered.",
            "If the bearing does not follow the slope of the beam at its end, set bearing_length to 0.",
            "With bending also check F_Ed/F_Rd + 0.8·M_Ed/M_Rd ≤ 1.4 (6.7.6.2).",
        ),
        sources=(en1999("6.2.11 and 6.7.5", "Resistance of webs to transverse forces."),),
        related=("mechanical/A-3402", "mechanical/A-3403", "mechanical/A-3101"),
        formula=_formula,
    )
)
