"""mechanical/A-9103 — shear resistance of webs of aluminium sheeting (EN 1999-1-4)."""

from __future__ import annotations

from math import radians, sin, sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, GAMMA_1, PROOF, YOUNG, bad, choice, load, need, passes, positive
from ._sheet_shell import SHEET_NOTE, en1999_4

CALC_ID = "mechanical/A-9103"


def _formula(v, ctx):
    height, angle, t = v["web_height"], radians(v["web_angle"]), v["thickness"]
    slant = height / sin(angle)
    base = sqrt(v["proof_strength"] / YOUNG) / t * 0.346
    out = {"slant_height": slant}
    if v["stiffener_inertia"] is not None:
        folded, flat = (
            need(v, "developed_height", "A web with stiffeners"),
            need(v, "largest_flat", "A web with stiffeners"),
        )
        if folded < slant * (1.0 - EPS) or flat > folded:
            raise bad(
                "The developed height is below the slant height or the largest flat part is longer than the web.",
                "Check the heights of the web.",
            )
        factor = 5.34 + 2.10 / t * (v["stiffener_inertia"] / folded) ** (1.0 / 3.0)
        slender = max(base * folded * sqrt(5.34 / factor), base * flat)
        out["shear_buckling_factor"] = factor
    else:
        slender = base * slant
    if slender <= 0.83:
        share = 0.58
    elif slender <= 1.40 or v["support_stiffening"] == "yes":
        share = 0.48 / slender
    else:
        share = 0.67 / slender**2
    out["web_slenderness"] = slender
    out["shear_strength"] = share * v["proof_strength"]
    out["web_resistance"] = slant * t * out["shear_strength"] / v["gamma_m1"] / 1.0e3
    out["shear_resistance"] = out["web_resistance"] * v["webs"]
    out["utilization"] = v["shear_force"] / out["shear_resistance"]
    passes(ctx, out["utilization"], "The web")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear in the webs of aluminium sheeting (EN 1999-1-4)",
        version="1.0.0",
        summary=(
            "Shear resistance of the sloping webs of cold-formed aluminium sheeting with shear buckling, "
            "plain or with folded stiffeners along the web, by Eurocode 9 part 1-4."
        ),
        keywords=(
            "shear resistance aluminium trapezoidal sheet web",
            "web shear buckling aluminum sheeting",
            "Vb,Rd fbv EN 1999-1-4 6.1.5",
            "欧标 铝压型板 腹板 受剪",
            "EN 1999-1-4 薄板 抗剪",
        ),
        inputs=(
            positive("web_height", "Height of the web between the mid-lines of the flanges.", "mm", "h_w"),
            Param(
                "web_angle",
                "Slope of the web against the flanges, 90 for an upright web.",
                unit="deg",
                symbol="φ",
                hard_min=20.0,
                hard_max=90.0,
            ),
            positive("thickness", "Thickness of the sheet.", "mm", "t"),
            PROOF,
            choice(
                "support_stiffening",
                "yes if cleats at the support keep the web in shape and carry the reaction.",
                "no",
                "yes",
                default="no",
                default_reason="Safe value.",
            ),
            positive(
                "webs", "Webs that share the shear force.", "1", "n", whole=True, default=1, default_reason="One web."
            ),
            GAMMA_1,
            positive(
                "stiffener_inertia",
                (
                    "Sum of the second moments of area of the folded stiffeners in one web, each with 12·t at both "
                    "sides."
                ),
                "mm**4",
                "ΣI_s",
                required=False,
            ),
            positive(
                "developed_height", "Height of the web measured along all its folds.", "mm", "s_d", required=False
            ),
            positive(
                "largest_flat",
                "Height of the largest flat part of the web along its slope.",
                "mm",
                "s_p",
                required=False,
            ),
            load(
                "shear_force",
                "Design shear force on these webs.",
                "kN",
                "V_Ed",
                default=0.0,
                default_reason="Resistance only.",
            ),
        ),
        outputs=(
            Output("shear_resistance", "Shear resistance of all the webs.", "kN", "V_Rd"),
            Output("web_resistance", "Shear resistance of one web.", "kN", "V_b,Rd"),
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("shear_strength", "Shear strength with buckling.", "MPa", "f_bv"),
            Output("web_slenderness", "Slenderness of the web.", "1", "λ_w", intermediate=True),
            Output("slant_height", "Height of the web along its slope.", "mm", "s_w", intermediate=True),
            Output(
                "shear_buckling_factor",
                "Shear buckling factor of a web with stiffeners.",
                "1",
                "k_τ",
                intermediate=True,
            ),
        ),
        formulas=(
            "V_b,Rd = (h_w/sin φ)·t·f_bv/γ_M1",
            "λ_w = 0.346·(s_w/t)·√(f_o/E)",
            "with stiffeners: λ_w = 0.346·(s_d/t)·√(5.34·f_o/(k_τ·E)) ≥ 0.346·(s_p/t)·√(f_o/E)",
            "k_τ = 5.34 + (2.10/t)·(ΣI_s/s_d)^(1/3)",
            "f_bv = 0.58·f_o; λ_w > 0.83: 0.48·f_o/λ_w; > 1.40 without cleats: 0.67·f_o/λ_w²",
        ),
        assumptions=("The shear force stands upright and is shared evenly by the webs.",),
        limitations=(
            SHEET_NOTE,
            "Check the web under the support reaction in mechanical/A-9104.",
            (
                "Table 6.1 prints the first range with the sign the wrong way round; it is used here for "
                "slenderness up to 0.83."
            ),
        ),
        sources=(en1999_4("6.1.5, table 6.1", "Shear buckling strength of webs."),),
        related=(
            "mechanical/A-9104",
            "mechanical/A-9105",
            "mechanical/A-9003",
        ),
        formula=_formula,
    )
)
