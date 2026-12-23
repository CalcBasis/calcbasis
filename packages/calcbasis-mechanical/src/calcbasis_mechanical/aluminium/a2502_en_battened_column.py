"""mechanical/A-2502 — battened built-up aluminium columns (EN 1999-1-1)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, YOUNG, between, en1999, load, outside, passes, positive

CALC_ID = "mechanical/A-2502"


def _formula(v, ctx):
    force, length, gap, area = v["force"], v["length"], v["chord_distance"], v["chord_area"]
    panel, own, batten, planes = v["panel_length"], v["chord_inertia"], v["batten_inertia"], v["planes"]
    if length < 3.0 * panel * (1.0 - EPS):
        raise outside(CALC_ID, "the member has fewer than three panels.", "The rule needs at least three equal panels.")
    full = 0.5 * gap**2 * area + 2.0 * own
    slender = length / sqrt(full / (2.0 * area))
    share = between(2.0 - slender / 75.0, 0.0, 1.0)
    inertia = 0.5 * gap**2 * area + 2.0 * share * own
    stiffness = min(
        24.0 * YOUNG * own / (panel**2 * (1.0 + 2.0 * own / (planes * batten) * gap / panel)),
        2.0 * pi**2 * YOUNG * own / panel**2,
    )

    euler_force = pi**2 * YOUNG * inertia / length**2 / 1.0e3
    left = 1.0 - force / euler_force - force * 1.0e3 / stiffness
    if left <= 0.0:
        raise outside(
            CALC_ID,
            "the member is not stable under this force.",
            "Use a larger chord distance, stiffer connections or larger chords.",
        )
    moment = (force * length / 500.0 / 1.0e3 + v["first_moment"]) / left
    chord = 0.5 * force + moment * 1.0e6 * gap * area / (2.0 * inertia) / 1.0e3
    shear = pi * moment * 1.0e3 / length
    out = {
        "chord_force": chord,
        "chord_moment": shear * panel / 4.0e3,
        "shear_force": shear,
        "batten_shear": shear * panel / gap / planes,
        "batten_moment": shear * panel / 2.0e3 / planes,
        "second_moment_effect": moment,
        "amplification": 1.0 / left,
        "critical_force": euler_force,
        "shear_stiffness": stiffness / 1.0e3,
        "effective_inertia": inertia,
        "efficiency_factor": share,
        "slenderness": slender,
    }
    if v["chord_resistance"] is not None:
        out["utilization"] = chord / v["chord_resistance"]
        passes(ctx, out["utilization"], "The chord at mid-length")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Battened built-up aluminium columns (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Forces and moments in the chords and battens of a built-up aluminium column with two chords by "
            "Eurocode 9, with the initial bow, second-order effects and the bending of the panels."
        ),
        keywords=(
            "battened column aluminium Eurocode 9",
            "built-up strut batten plates aluminum",
            "batten shear and moment EN 1999 6.4.3",
            "铝合金 缀板 组合柱",
            "欧标 铝合金 缀板柱 内力",
        ),
        inputs=(
            load("force", "Design compression force.", "kN", "N_Ed"),
            load(
                "first_moment",
                "Design moment at mid-length by first-order theory.",
                "kN*m",
                "M_I",
                default=0.0,
                default_reason="Compression only.",
            ),
            positive("length", "Length between the pinned ends.", "mm", "L"),
            positive("chord_distance", "Distance between the centroids of the chords.", "mm", "h_0"),
            positive("chord_area", "Area of one chord.", "mm**2", "A_ch"),
            positive(
                "chord_inertia", "Second moment of area of one chord in the plane of the battens.", "mm**4", "I_ch"
            ),
            positive("panel_length", "Distance between the centres of the battens.", "mm", "a"),
            positive("batten_inertia", "Second moment of area of one batten in its plane.", "mm**4", "I_b"),
            positive(
                "planes",
                "Number of parallel planes of battens.",
                "1",
                "n",
                whole=True,
                default=2.0,
                default_reason="Battens on two faces.",
            ),
            positive(
                "chord_resistance",
                "Buckling resistance of one chord over one panel (A-2203).",
                "kN",
                "N_b,Rd",
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Chord force over its resistance.", "1", "U"),
            Output("chord_force", "Force in one chord at mid-length.", "kN", "N_ch"),
            Output("chord_moment", "Moment in one chord at a batten of the end panel.", "kN*m", "M_ch"),
            Output("batten_shear", "Shear force in one batten.", "kN", "V_b"),
            Output("batten_moment", "Moment at the end of one batten.", "kN*m", "M_b"),
            Output("shear_force", "Shear force in the end panel.", "kN", "V_Ed"),
            Output("second_moment_effect", "Moment at mid-length with second-order effects.", "kN*m", "M_Ed"),
            Output("amplification", "Growth of the moment.", "1", "k_II"),
            Output("critical_force", "Euler force without shear.", "kN", "N_cr"),
            Output("shear_stiffness", "Shear stiffness of the panels.", "kN", "S_v"),
            Output("effective_inertia", "Second moment of area.", "mm**4", "I_eff"),
            Output("efficiency_factor", "Share of the chords' own stiffness.", "1", "μ"),
            Output("slenderness", "Slenderness of the whole member.", "1", "λ", intermediate=True),
        ),
        formulas=(
            "I_1 = 0.5·h_0²·A_ch + 2·I_ch, λ = L/√(I_1/(2·A_ch))",
            "μ = 1 (λ ≤ 75), 2 − λ/75, 0 (λ ≥ 150)",
            "I_eff = 0.5·h_0²·A_ch + 2·μ·I_ch, N_cr = π²·E·I_eff/L²",
            "S_v = 24·E·I_ch/(a²·(1 + 2·I_ch·h_0/(n·I_b·a))), at most 2·π²·E·I_ch/a²",
            "M_Ed = (N_Ed·L/500 + M_I)·k_II, k_II = 1/(1 − N_Ed/N_cr − N_Ed/S_v)",
            "N_ch = 0.5·N_Ed + M_Ed·h_0·A_ch/(2·I_eff), V_Ed = π·M_Ed/L, U = N_ch/N_b,Rd",
            "M_ch = V_Ed·a/4, V_b = V_Ed·a/(n·h_0), M_b = V_Ed·a/(2·n)",
        ),
        assumptions=(
            ("Two equal chords, equal panels, both ends pinned and held sideways, with battens at both ends."),
        ),
        limitations=(
            EN_NOTE,
            ("Table 6.9 prints the last limit as 150; the straight line between the limits shows that 75 is meant."),
            (
                "Also check the chord in the end panel under half the force with the moment M_ch (A-4101), and "
                "the joints of the battens."
            ),
        ),
        sources=(en1999("6.4.1 and 6.4.3", "Battened compression members."),),
        related=(
            "mechanical/A-2501",
            "mechanical/A-2203",
            "mechanical/A-4101",
        ),
        formula=_formula,
    )
)
