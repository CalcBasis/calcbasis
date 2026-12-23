"""mechanical/A-3702 — effective width for deflection (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, MODULUS, aa1967
from ._en1999 import choice, positive

CALC_ID = "mechanical/A-3702"
PARTS = {"outstand": 5.1, "both_edges": 1.6, "web": 0.67, "web_with_stiffener": 0.29}


def _formula(v, ctx):
    k = PARTS[v["part"]]
    ratio = v["width"] / v["thickness"]
    critical = pi**2 * v["modulus"] / (k * ratio) ** 2
    share = 1.0 if v["stress"] <= critical else sqrt(critical / v["stress"])
    return {"effective_width": share * v["width"], "reduction": share, "buckling_stress": critical, "ratio": ratio}


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of thin aluminium parts for deflection (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Part of the width of a thin aluminium plate that still counts for the stiffness at working "
            "load after it has buckled, by the 1967 US specification."
        ),
        keywords=(
            "aluminum effective width deflection",
            "thin gage aluminum section stiffness",
            "buckled aluminum plate effective section deflection",
            "铝合金 美标 挠度 有效宽度",
            "薄壁铝型材 挠度 有效截面",
        ),
        inputs=(
            choice(
                "part",
                ("outstand held along one edge, both_edges held along both, web and web_with_stiffener in bending."),
                "outstand",
                "both_edges",
                "web",
                "web_with_stiffener",
            ),
            positive("width", "Clear width of the part; for a web its height.", "mm", "b"),
            positive("thickness", "Thickness.", "mm", "t"),
            positive("stress", "Largest compressive stress in the part at working load.", "MPa", "f_a"),
            MODULUS,
        ),
        outputs=(
            Output("effective_width", "Effective width.", "mm", "b_e"),
            Output("reduction", "Effective over full width.", "1", "b_e/b"),
            Output("buckling_stress", "Stress at which the part buckles, without a factor of safety.", "MPa", "f_cr"),
            Output("ratio", "Width over thickness.", "1", "b/t"),
        ),
        formulas=(
            ("f_cr = n_a·F_ab = π²·E/(k·b/t)², k = 5.1 (outstand), 1.6 (both edges), 0.67, 0.29 (webs)"),
            "f_a ≤ f_cr: b_e = b",
            "f_a > f_cr: b_e = b·√(f_cr/f_a)",
        ),
        assumptions=(
            ("Only for deflection at working load; strength checks use the full section with the allowable stresses."),
        ),
        limitations=(
            AA_NOTE,
            "For a web the width applies to the compression side.",
            "The specification takes a modulus 100 ksi (690 MPa) lower for the deflection itself.",
        ),
        sources=(aa1967("Sections 4.7.1 and 4.7.6", "Effective width for deflection."),),
        related=(
            "mechanical/A-3210",
            "mechanical/A-3701",
            "mechanical/A-9110",
        ),
        formula=_formula,
    )
)
