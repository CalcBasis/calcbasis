"""mechanical/A-6110 — T-stubs in tension in aluminium end plate joints (EN 1999-1-1)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, Param, register

from ._en1999 import (
    EN_NOTE,
    GAMMA_1,
    GAMMA_2,
    PROOF,
    ULTIMATE,
    YOUNG,
    bad,
    check_strengths,
    choice,
    en1999,
    load,
    passes,
    positive,
)

CALC_ID = "mechanical/A-6110"


def _formula(v, ctx):
    check_strengths(v)
    thick, arm = v["thickness"], v["web_distance"]
    proof, ultimate = v["proof_strength"], v["ultimate_strength"]
    lever = min(v["edge_distance"], 1.25 * arm)
    if v["length_mode1"] is None:
        outer = 4.0 * arm + 1.25 * v["edge_distance"]
        first, second = min(2.0 * pi * arm, outer), outer
    else:
        first = v["length_mode1"]
        second = v["length_mode2"] or first
    start, end = proof / YOUNG, v["ultimate_strain"] / 100.0
    if end <= 1.5 * start:
        raise bad("The strain at the tensile strength is too small.", "Check ultimate_strain.")
    harden = (end - 1.5 * start) / (1.5 * (end - start))
    usable = proof * (1.0 + harden * (ultimate - proof) / proof)  # f_u/k
    plate = 0.25 * thick**2 / v["gamma_m1"]
    if v["hole_diameter"] >= first:
        raise bad("The bolt hole is wider than the effective length.", "Check hole_diameter.")
    at_web = plate * first * v["haz_ultimate_factor"] * usable
    at_bolt = plate * (first - v["hole_diameter"]) * usable
    count, strong = v["bolts"], v["bolt_tension_resistance"]
    elastic = (
        (0.9 if v["bolt"] == "steel" else 0.6) * v["bolt_proof_strength"] * v["stress_area"] / v["gamma_m2"] / 1.0e3
    )
    if v["prying"] == "no":
        modes = {"mode_1": 2.0 * at_web / arm / 1.0e3, "mode_3": count * strong}
        pry = 0.0
    else:
        tough, soft = plate * second * v["haz_ultimate_factor"] * usable, plate * second * v["haz_proof_factor"] * proof
        modes = {
            "mode_1": 2.0 * (at_web + at_bolt) / arm / 1.0e3,
            "mode_2a": (2.0 * tough / 1.0e3 + lever * count * min(elastic, strong)) / (arm + lever),
            "mode_2b": (2.0 * soft / 1.0e3 + lever * count * strong) / (arm + lever),
            "mode_3": count * strong,
        }
    lowest = min(modes.values())
    ruling = min(modes, key=modes.get)
    if v["prying"] == "yes":
        pry = {
            "mode_1": 2.0 * at_bolt / lever / 1.0e3,
            "mode_2a": count * min(elastic, strong) - lowest,
            "mode_2b": count * strong - lowest,
            "mode_3": 0.0,
        }[ruling]
        pry = max(pry, 0.0)
    use = v["force"] / lowest
    passes(ctx, use, "The T-stub")
    return {
        "utilization": use,
        "resistance": lowest,
        **modes,
        "failure_mode": {"mode_1": 1.0, "mode_2a": 2.1, "mode_2b": 2.2, "mode_3": 3.0}[ruling],
        "prying_force": pry,
        "effective_length_1": first,
        "effective_length_2": second,
        "lever": lever,
        "usable_strength": usable,
    }


register(
    Calculation(
        id=CALC_ID,
        name="T-stubs in tension in aluminium end plate joints (EN 1999-1-1)",
        version="1.0.1",
        summary=(
            "Tension resistance of an equivalent T-stub in an aluminium end plate or flange joint by annex "
            "B of Eurocode 9: bending of the plate, bolt failure with prying, and bolt failure alone."
        ),
        keywords=(
            "aluminium T-stub tension resistance annex B",
            "end plate prying aluminum bolts yield line",
            "EN 1999 annex B equivalent T-stub failure modes",
            "铝合金 T形件 受拉 撬力",
            "欧标 铝合金 端板 等效T形件",
        ),
        inputs=(
            load("force", "Design tension on the T-stub.", "kN", "F_Ed"),
            positive("thickness", "Thickness of the plate or flange.", "mm", "t_f"),
            positive(
                "web_distance",
                (
                    "Distance from the bolt to the yield line at the web: to the web face less 0.8·√2 of the weld "
                    "throat or 0.8 of the root radius."
                ),
                "mm",
                "m",
            ),
            positive("edge_distance", "Distance from the bolt to the edge of the plate.", "mm", "e"),
            positive("hole_diameter", "Bolt hole diameter.", "mm", "d_0"),
            positive(
                "length_mode1",
                ("Effective length for mode 1. Without it the value for one inner bolt row that acts alone."),
                "mm",
                "l_1",
                required=False,
            ),
            positive("length_mode2", "Effective length for mode 2, if it differs.", "mm", "l_2", required=False),
            PROOF,
            ULTIMATE,
            Param(
                "ultimate_strain",
                "Strain at the tensile strength.",
                unit="percent",
                symbol="ε_u",
                hard_min=1.0,
                hard_max=30.0,
            ),
            positive(
                "haz_proof_factor",
                "Factor on the proof strength at the web; 1 without a weld.",
                "1",
                "ρ_o",
                hard_max=1.0,
            ),
            positive(
                "haz_ultimate_factor",
                "Factor on the tensile strength at the web; 1 without a weld.",
                "1",
                "ρ_u",
                hard_max=1.0,
            ),
            positive(
                "bolts",
                "Number of bolts in this length, both sides together.",
                "1",
                "n_b",
                whole=True,
                default=2,
                default_reason="One bolt row.",
            ),
            choice("bolt", "Bolt material.", "steel", "aluminium", default="steel", default_reason="Usual choice."),
            positive("bolt_proof_strength", "Yield or proof strength of the bolt.", "MPa", "f_yb"),
            positive("stress_area", "Tensile stress area of the bolt.", "mm**2", "A_s"),
            positive(
                "bolt_tension_resistance", "Design tension resistance of one bolt with punching (A-6101).", "kN", "B_u"
            ),
            choice(
                "prying",
                "no only if prying forces cannot arise.",
                "yes",
                "no",
                default="yes",
                default_reason="The plate touches the other part at its edges.",
            ),
            GAMMA_1,
            GAMMA_2,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("resistance", "Lowest resistance.", "kN", "F_Rd"),
            Output("mode_1", "Bending of the plate alone.", "kN", "F_1"),
            Output("mode_2a", "Plate at its ultimate moment, bolts at their proof load.", "kN", "F_2a"),
            Output("mode_2b", "Bolts at failure, plate at its proof moment.", "kN", "F_2b"),
            Output("mode_3", "Bolt failure.", "kN", "F_3"),
            Output("failure_mode", "Mode that rules: 1, 2.1 for 2a, 2.2 for 2b, 3.", "1", "mode"),
            Output("prying_force", "Prying force of both sides in that mode.", "kN", "Q"),
            Output("effective_length_1", "Effective length for mode 1.", "mm", "l_eff,1"),
            Output("effective_length_2", "Effective length for mode 2.", "mm", "l_eff,2"),
            Output("lever", "Distance from the bolt to the prying force.", "mm", "n", intermediate=True),
            Output("usable_strength", "Strength in the plastic hinge at failure.", "MPa", "f_u/k", intermediate=True),
        ),
        formulas=(
            "n = min(e; 1.25·m)",
            "f_u/k = f_o·(1 + ψ·(f_u − f_o)/f_o), ψ = (ε_u − 1.5·ε_o)/(1.5·(ε_u − ε_o)), ε_o = f_o/E",
            "one inner row: l_eff,2 = 4·m + 1.25·e, l_eff,1 = min(2·π·m; l_eff,2)",
            "M_w = t_f²·l_eff·ρ_u·(f_u/k)/(4·γ_M1), M_b = t_f²·(l_eff,1 − d_0)·(f_u/k)/(4·γ_M1)",
            "F_1 = 2·(M_w + M_b)/m; without prying F_1 = 2·M_w/m",
            "F_2a = (2·M_w + n·n_b·B_o)/(m + n), B_o = 0.9·f_yb·A_s/γ_M2 (aluminium 0.6)",
            "F_2b = (2·M_o + n·n_b·B_u)/(m + n), M_o = t_f²·l_eff,2·ρ_o·f_o/(4·γ_M1)",
            "F_3 = n_b·B_u, F_Rd = min(F_1; F_2a; F_2b; F_3)",
            "Q = 2·M_b/n (mode 1), n_b·B − F_Rd (mode 2), 0 (mode 3)",
        ),
        assumptions=(
            "The prying forces follow from the balance of each half of the plate at failure.",
            "One bolt on each side of the web in each row.",
        ),
        limitations=(
            EN_NOTE,
            "The effective lengths of end rows and of groups of rows are in table B.1; enter them.",
            "Bolt rows near a stiffener or a beam flange have other effective lengths.",
            "B_o is taken no larger than B_u.",
        ),
        sources=(en1999("Annex B", "Equivalent T-stub in tension."),),
        related=(
            "mechanical/A-6101",
            "mechanical/A-6105",
            "mechanical/A-6401",
        ),
        formula=_formula,
    )
)
