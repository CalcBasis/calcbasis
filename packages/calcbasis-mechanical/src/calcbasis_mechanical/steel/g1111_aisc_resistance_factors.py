"""mechanical/G-1111 — resistance factor φ and safety factor Ω by limit state, AISC 360."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1111"

# limit state: (φ, Ω, section where AISC 360-16 states the pair)
FACTORS = {
    "tension_yielding": (0.90, 1.67, "D2(a)"),
    "tension_rupture": (0.75, 2.00, "D2(b)"),
    "pin_tension_rupture": (0.75, 2.00, "D5.1(a)"),
    "pin_shear_rupture": (0.75, 2.00, "D5.1(b)"),
    "compression": (0.90, 1.67, "E1"),
    "flexure": (0.90, 1.67, "F1"),
    "shear": (0.90, 1.67, "G1(a)"),
    "shear_rolled_i_stocky_web": (1.00, 1.50, "G2.1(a)"),
    "hss_torsion": (0.90, 1.67, "H3.1"),
    "composite_encased_compression": (0.75, 2.00, "I2.1b"),
    "composite_positive_flexure": (0.90, 1.67, "I3.2a"),
    "stud_anchor_shear": (0.65, 2.31, "I8.3a"),
    "stud_anchor_tension": (0.75, 2.00, "I8.3b"),
    "fillet_weld": (0.75, 2.00, "J2.4"),
    "bolt_tension_or_shear": (0.75, 2.00, "J3.6"),
    "slip_standard_hole": (1.00, 1.50, "J3.8(a)"),
    "slip_oversized_or_parallel_slot": (0.85, 1.76, "J3.8(b)"),
    "slip_long_slot": (0.70, 2.14, "J3.8(c)"),
    "bolt_hole_bearing_tearout": (0.75, 2.00, "J3.10"),
    "element_tension_yielding": (0.90, 1.67, "J4.1(a)"),
    "element_tension_rupture": (0.75, 2.00, "J4.1(b)"),
    "element_shear_yielding": (1.00, 1.50, "J4.2(a)"),
    "element_shear_rupture": (0.75, 2.00, "J4.2(b)"),
    "block_shear": (0.75, 2.00, "J4.3"),
    "element_compression_short": (0.90, 1.67, "J4.4(a)"),
    "bearing_contact_surfaces": (0.75, 2.00, "J7"),
    "concrete_bearing": (0.65, 2.31, "J8"),
    "flange_local_bending": (0.90, 1.67, "J10.1"),
    "web_local_yielding": (1.00, 1.50, "J10.2"),
    "web_local_crippling": (0.75, 2.00, "J10.3"),
    "web_sidesway_buckling": (0.85, 1.76, "J10.4"),
    "web_compression_buckling": (0.90, 1.67, "J10.5"),
    "web_panel_zone_shear": (0.90, 1.67, "J10.6"),
}

AISC = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapters D to J",
    publisher="AISC",
    license_status="method_cited",
    section="Sections named in the description of each limit state",
    note="Resistance factors φ (LRFD) and safety factors Ω (ASD) as stated beside each limit state in the "
    "Specification; G2.1(a) applies to webs of rolled I shapes with h/t_w ≤ 2.24·√(E/F_y); J4.4(a) to "
    "connecting elements in compression with L_c/r ≤ 25; J8 in the absence of code regulations. Method cited; "
    "text not reproduced. Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on "
    "2026-12-20; the 2022 edition was not read.",
)

_CHOICE_HELP = "; ".join(f"{k} ({v[2]})" for k, v in FACTORS.items())


def _formula(v, ctx):
    phi, omega, _ = FACTORS[v["limit_state"]]
    out = {"resistance_factor": phi, "safety_factor": omega, "calibrated_ratio": phi * omega / 1.5}
    if v["nominal_strength"] is not None:
        out["design_strength"] = phi * v["nominal_strength"]
        out["allowable_strength"] = v["nominal_strength"] / omega
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Resistance and safety factors φ and Ω by limit state (AISC 360)",
        version="1.0.0",
        summary=(
            "Looks up the LRFD resistance factor φ and the ASD safety factor Ω that AISC 360 assigns to a limit "
            "state, from tension, compression, flexure, shear and torsion of members to composite anchors, "
            "welds, bolts, slip, connecting elements, bearing and concentrated forces on webs, and applies them "
            "to a nominal strength when one is given. Also shows φ·Ω/1.5, which is 1 when Ω follows the "
            "Commentary relation Ω = 1.5/φ."
        ),
        keywords=(
            "AISC 360",
            "resistance factor",
            "safety factor",
            "phi",
            "omega",
            "LRFD",
            "ASD",
            "limit state",
            "design strength",
            "allowable strength",
            "美标",
            "抗力系数",
            "安全系数",
            "极限状态",
            "φ Ω 表",
        ),
        inputs=(
            Param(
                "limit_state",
                "Limit state, with the section of AISC 360 that gives its factors: " + _CHOICE_HELP + ".",
                kind="choice",
                choices=tuple(FACTORS),
            ),
            Param(
                "nominal_strength",
                "Nominal strength R_n of that limit state, in kN (or a moment entered as the same number). Optional.",
                unit="kN",
                symbol="R_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("resistance_factor", "LRFD resistance factor φ.", "1", "φ"),
            Output("safety_factor", "ASD safety factor Ω.", "1", "Ω"),
            Output("design_strength", "φ·R_n (when R_n is given).", "kN", "φR_n"),
            Output("allowable_strength", "R_n/Ω (when R_n is given).", "kN", "R_n/Ω"),
            Output("calibrated_ratio", "φ·Ω/1.5; 1 when Ω = 1.5/φ.", "1", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "LRFD: R_u ≤ φ·R_n;   ASD: R_a ≤ R_n/Ω",
            "φ, Ω from the section of AISC 360 that covers the limit state",
        ),
        assumptions=("The limit state and its conditions (such as h/t_w for G2.1(a)) are chosen by the user.",),
        limitations=(
            "Covers the limit states listed; seismic provisions (AISC 341), fatigue and the factors inside "
            "table J2.5 for groove welds are not included.",
        ),
        sources=(AISC,),
        related=("mechanical/G-1006",),
        formula=_formula,
    )
)
