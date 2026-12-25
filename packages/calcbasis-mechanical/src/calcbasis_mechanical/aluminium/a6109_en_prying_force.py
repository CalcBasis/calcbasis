"""mechanical/A-6109 — prying forces on bolts (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, GAMMA_1, PROOF, bad, en1999, load, passes, positive

CALC_ID = "mechanical/A-6109"


def _formula(v, ctx):
    arm, thick, length = v["web_distance"], v["thickness"], v["length"]
    lever = min(v["edge_distance"], 1.25 * arm)
    if v["hole_diameter"] * v["bolts"] / 2.0 >= length:
        raise bad("The bolt holes take the whole length.", "Check hole_diameter, bolts and length.")
    unit = v["proof_strength"] * thick**2 / (4.0 * v["gamma_m1"])
    at_web = unit * length * v["haz_factor"]
    at_bolt = unit * (length - v["hole_diameter"] * v["bolts"] / 2.0)
    half = v["force"] * 1.0e3 / 2.0
    pry = max(0.0, (half * arm - at_web) / lever)
    plate = 2.0 * (at_web + at_bolt) / arm / 1.0e3
    out = {
        "prying_force": 2.0 * pry / 1.0e3,
        "bolt_force": 2.0 * (half + pry) / v["bolts"] / 1.0e3,
        "prying_ratio": pry / half if half else 0.0,
        "plate_resistance": plate,
        "force_without_prying": 2.0 * at_web / arm / 1.0e3,
        "thickness_without_prying": thick * sqrt(half * arm / at_web),
        "lever": lever,
    }
    uses = [v["force"] / plate]
    if v["bolt_resistance"] is not None:
        uses.append(out["bolt_force"] / v["bolt_resistance"])
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The plate or the bolts")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Prying force on bolts of an aluminium end plate or flange (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Extra bolt force from prying when an aluminium flange or end plate is pulled off its support, "
            "and the plate thickness at which prying ends."
        ),
        keywords=(
            "prying force bolts aluminium flange",
            "Q force T-stub bolts aluminum end plate thickness",
            "EN 1999 8.5.10 prying",
            "铝合金 螺栓 撬力",
            "欧标 铝合金 法兰 撬力 板厚",
        ),
        inputs=(
            load("force", "Design tension of the T-stub, both sides of the web together.", "kN", "F_Ed"),
            positive(
                "bolts",
                "Bolts in this length, both sides together.",
                "1",
                "n_b",
                whole=True,
                default=2,
                default_reason="One bolt row.",
            ),
            positive("thickness", "Thickness of the flange or end plate.", "mm", "t_f"),
            positive("web_distance", "Distance from the bolt to the yield line at the web.", "mm", "m"),
            positive("edge_distance", "Distance from the bolt to the edge of the plate.", "mm", "e"),
            positive("length", "Effective length of the T-stub (A-6110).", "mm", "l_eff"),
            positive("hole_diameter", "Diameter of the bolt holes.", "mm", "d_0"),
            PROOF,
            positive(
                "haz_factor",
                "Factor on the proof strength at the web for the soft zone of a weld (A-1203).",
                "1",
                "ρ_o",
                hard_max=1.0,
                default=1.0,
                default_reason="Extruded T without a weld.",
            ),
            positive("bolt_resistance", "Tension resistance of one bolt (A-6101).", "kN", "F_t,Rd", required=False),
            GAMMA_1,
        ),
        outputs=(
            Output("prying_force", "Prying force, both sides together.", "kN", "Q"),
            Output("bolt_force", "Force in one bolt with prying.", "kN", "F_t"),
            Output("prying_ratio", "Prying force over applied force.", "1", "Q/F"),
            Output("plate_resistance", "Tension at which the plate yields at the web and at the bolts.", "kN", "F_1"),
            Output("force_without_prying", "Largest tension without prying.", "kN", "F_0"),
            Output("thickness_without_prying", "Plate thickness at which prying ends for this force.", "mm", "t_0"),
            Output("lever", "Distance from the bolt to the prying force.", "mm", "n", intermediate=True),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
        ),
        formulas=(
            "n = min(e; 1.25·m)",
            "M_w = t_f²·l_eff·ρ_o·f_o/(4·γ_M1), M_b = t_f²·(l_eff − d_0·n_b/2)·f_o/(4·γ_M1)",
            "Q = max(0; (F_Ed·m − 2·M_w)/n)",
            "F_t = (F_Ed + Q)/n_b",
            "F_1 = 2·(M_w + M_b)/m, F_0 = 2·M_w/m",
            "t_0 = t_f·√(F_Ed/F_0)",
            "U = max(F_Ed/F_1, F_t/F_t,Rd)",
        ),
        assumptions=(
            (
                "The plate may reach its plastic moment at the web before prying starts. This gives the "
                "smallest prying force that keeps the balance."
            ),
            "The bolts sit in one line on each side of the web.",
        ),
        limitations=(
            EN_NOTE,
            ("An elastic analysis gives larger prying forces at low loads. For fatigue use an elastic method."),
            (
                "The resistance here uses the proof strength only; annex B of the code allows more by strain "
                "hardening (A-6110)."
            ),
            "The effective length must fit the pattern of yield lines round the bolts.",
        ),
        sources=(
            en1999(
                "8.5.10 and annex B",
                "Prying forces. The formula for Q follows from the balance of the T-stub of annex B (own derivation).",
            ),
        ),
        related=(
            "mechanical/A-6110",
            "mechanical/A-6101",
            "mechanical/A-6402",
        ),
        formula=_formula,
    )
)
