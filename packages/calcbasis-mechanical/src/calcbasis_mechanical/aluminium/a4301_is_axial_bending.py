"""mechanical/A-4301 — axial force with bending (IS 8147:1976)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, load, need, outside, positive
from ._is8147 import IS_NOTE, MODULUS, is8147

CALC_ID = "mechanical/A-4301"


def _formula(v, ctx):
    axial, major = v["axial_stress"] / v["axial_permissible"], v["bending_stress"] / v["bending_permissible"]
    out = {"axial_part": axial}
    if v["load"] == "tension":
        out["amplification"] = 1.0
    else:
        slenderness = need(v, "slenderness", "Compression with bending")
        euler_stress = pi**2 * v["modulus"] / slenderness**2
        out["euler_stress"] = euler_stress
        if v["axial_stress"] >= euler_stress:
            raise outside(CALC_ID, "the axial stress reaches the Euler stress.", "Use a stiffer member.")
        out["amplification"] = 1.0 / (1.0 - v["axial_stress"] / euler_stress)
    out["bending_part"] = major * out["amplification"]
    out["utilization"] = axial + out["bending_part"]
    out["largest_bending"] = max(0.0, 1.0 - axial) * v["bending_permissible"] / out["amplification"]
    if out["utilization"] > 1.0 + EPS:
        ctx.warn("limit_exceeded", "The member does not pass the check.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium members with axial force and bending (IS 8147)",
        version="1.0.0",
        summary=(
            "Interaction check of aluminium members under tension or compression together with bending, "
            "with the growth of the moment in struts, by IS 8147."
        ),
        keywords=(
            "IS 8147 combined axial and bending stress",
            "aluminium beam column interaction working stress",
            "aluminium tension and bending permissible stress",
            "铝合金 印标 拉弯 压弯",
            "铝合金 IS 8147 组合应力 偏心压杆",
        ),
        inputs=(
            choice("load", "Axial load: tension or compression.", "tension", "compression"),
            load("axial_stress", "Axial stress.", "MPa", "f_a"),
            positive(
                "axial_permissible",
                "Permissible axial stress: tension from A-1113, compression from A-2401.",
                "MPa",
                "p_a",
            ),
            load(
                "bending_stress", "Bending stress: tension side for a tie, compression side for a strut.", "MPa", "f_b"
            ),
            positive(
                "bending_permissible",
                ("Permissible bending stress on this side, with lateral and local buckling for compression."),
                "MPa",
                "p_b",
            ),
            positive(
                "slenderness", "Slenderness l/r in the plane of bending, for compression.", "1", "λ", required=False
            ),
            MODULUS,
        ),
        outputs=(
            Output("utilization", "Result of the check; at most 1.", "1", "U"),
            Output("axial_part", "Share of the axial stress.", "1", "U_a"),
            Output("bending_part", "Share of the bending stress.", "1", "U_b"),
            Output("euler_stress", "Euler stress in the plane of bending.", "MPa", "p_e"),
            Output("amplification", "Growth of the moment.", "1", "k"),
            Output("largest_bending", "Largest bending stress beside this axial stress.", "MPa", "f_b,max"),
        ),
        formulas=(
            "tension: U = f_a/p_a + f_b/p_b",
            "compression: U = f_a/p_a + f_b/(p_b·(1 − f_a/p_e))",
            "p_e = π²·E/λ²",
            "U_a = f_a/p_a, U_b = k·f_b/p_b, k = 1/(1 − f_a/p_e)",
            "f_b,max = (1 − f_a/p_a)·p_b/k",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "Bending acts about one axis.",
        ),
        limitations=(
            IS_NOTE,
            ("Points with side support in the plane of bending need the check without growth too: use slenderness 1."),
            "For wind or erection loads raise the permissible stresses first (A-1007).",
        ),
        sources=(is8147("7.5.1 and 7.5.2", "Combined axial and bending stresses."),),
        related=(
            "mechanical/A-2401",
            "mechanical/A-3302",
            "mechanical/A-4302",
            "mechanical/A-4201",
        ),
        formula=_formula,
    )
)
