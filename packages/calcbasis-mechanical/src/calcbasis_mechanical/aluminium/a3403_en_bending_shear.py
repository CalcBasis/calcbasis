"""mechanical/A-3403 — bending and shear together in aluminium sections (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, GAMMA_1, PROOF, bad, choice, en1999, load, need, passes, positive

CALC_ID = "mechanical/A-3403"


def _formula(v, ctx):
    ratio = v["shear"] / v["shear_resistance"]
    full = v["moment_resistance"]
    reduced = full
    share = 1.0
    if ratio > 0.5:
        share = max(0.0, 1.0 - (2.0 * ratio - 1.0) ** 2)
        if v["section"] == "other":
            reduced = share * full
        else:
            why = "An I-section"
            deep = need(v, "depth", why)
            wide, thick = need(v, "flange_width", why), need(v, "flange_thickness", why)
            web = need(v, "web_thickness", why)
            clear = deep - 2.0 * thick
            divisor = 4.0 if v["section"] == "i_class_1_2" else 6.0
            strength = v["proof_strength"] / v["gamma_m1"]
            reduced = strength * (thick * wide * (deep - thick) + share * web * clear**2 / divisor) / 1.0e6
            reduced = min(full, reduced)
    if reduced <= 0.0:
        raise bad("The shear force uses up the whole section.", "Lower the shear force or choose a larger section.")
    use = max(ratio, v["moment"] / reduced)
    passes(ctx, use, "The section")
    return {
        "utilization": use,
        "reduced_resistance": reduced,
        "shear_ratio": ratio,
        "strength_share": share,
        "reduced_strength": share * v["proof_strength"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bending and shear together in aluminium sections (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Bending resistance of an aluminium section that also carries a large shear force, by Eurocode 9, for "
            "I-sections and for other sections."
        ),
        keywords=(
            "bending and shear interaction aluminium Eurocode 9",
            "reduced moment resistance shear aluminum",
            "f o,V aluminium beam support",
            "欧标铝合金 弯剪组合",
            "EN 1999 铝梁 弯矩 剪力 共同作用",
        ),
        inputs=(
            load("moment", "Design bending moment.", "kN*m", "M_Ed"),
            load("shear", "Design shear force at the same place.", "kN", "V_Ed"),
            positive("moment_resistance", "Bending resistance without shear (A-3101).", "kN*m", "M_Rd"),
            positive("shear_resistance", "Shear resistance (A-3402).", "kN", "V_Rd"),
            choice(
                "section",
                "I-section with equal flanges of class 1 or 2, or class 3, without soft zones; or any other section.",
                "i_class_1_2",
                "i_class_3",
                "other",
            ),
            positive("depth", "I-section: total depth.", "mm", "h", required=False),
            positive("flange_width", "I-section: flange width.", "mm", "b_f", required=False),
            positive("flange_thickness", "I-section: flange thickness.", "mm", "t_f", required=False),
            positive("web_thickness", "I-section: web thickness.", "mm", "t_w", required=False),
            PROOF,
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Largest utilization of bending and shear.", "1", "U"),
            Output("reduced_resistance", "Bending resistance with the shear force.", "kN*m", "M_v,Rd"),
            Output("shear_ratio", "Shear force over shear resistance.", "1", "r_V"),
            Output("strength_share", "Share of the strength left for bending in the web.", "1", "s_V"),
            Output("reduced_strength", "Strength left for bending in the web.", "MPa", "f_o,V", intermediate=True),
        ),
        formulas=(
            "r_V = V_Ed/V_Rd, s_V = 1 for r_V ≤ 0.5, otherwise 1 − (2·r_V − 1)², f_o,V = s_V·f_o",
            "r_V ≤ 0.5: M_v,Rd = M_Rd",
            "I-section: M_v,Rd = (f_o/γ_M1)·(t_f·b_f·(h − t_f) + s_V·t_w·h_w²/k) ≤ M_Rd",
            "h_w = h − 2·t_f, k = 4 (class 1, 2) or 6 (class 3)",
            "other section: M_v,Rd = s_V·M_Rd",
            "U = max(r_V, M_Ed/M_v,Rd)",
        ),
        assumptions=(
            "Other sections: the whole section gets the lower strength, on the safe side, since the flanges carry "
            "little shear.",
        ),
        limitations=(
            EN_NOTE,
            "Webs that buckle in shear follow 6.7.6 instead.",
            "With a twisting moment the shear resistance is smaller; enter the reduced one.",
        ),
        sources=(en1999("6.2.8", "Reduced strength for bending with shear."),),
        related=("mechanical/A-3101", "mechanical/A-3402", "mechanical/A-3501"),
        formula=_formula,
    )
)
