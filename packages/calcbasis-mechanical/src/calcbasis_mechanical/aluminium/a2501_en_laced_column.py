"""mechanical/A-2501 — laced built-up aluminium columns (EN 1999-1-1)."""

from __future__ import annotations

from math import hypot, pi

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, YOUNG, choice, en1999, load, need, outside, passes, positive

CALC_ID = "mechanical/A-2501"


def _formula(v, ctx):
    force, length, gap, area = v["force"], v["length"], v["chord_distance"], v["chord_area"]
    panel, brace, planes = v["panel_length"], v["diagonal_area"], v["planes"]
    if length < 3.0 * panel * (1.0 - EPS):
        raise outside(CALC_ID, "the member has fewer than three panels.", "The rule needs at least three equal panels.")
    system = v["lacing"]
    diagonal = hypot(gap, panel / 2.0 if system == "zigzag" else panel)
    stiffness = planes * YOUNG * brace * panel * gap**2 / diagonal**3
    if system == "zigzag":
        stiffness /= 2.0
    elif system == "n_lacing":
        post = need(v, "post_area", "Lacing with loaded posts")
        stiffness /= 1.0 + brace * gap**3 / (post * diagonal**3)
    inertia = 0.5 * gap**2 * area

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
        "second_moment_effect": moment,
        "shear_force": shear,
        "diagonal_force": shear * diagonal / (planes * gap),
        "amplification": 1.0 / left,
        "critical_force": euler_force,
        "shear_stiffness": stiffness / 1.0e3,
        "effective_inertia": inertia,
        "diagonal_length": diagonal,
    }
    if system == "n_lacing":
        out["post_force"] = shear / planes
    if v["chord_resistance"] is not None:
        out["utilization"] = chord / v["chord_resistance"]
        passes(ctx, out["utilization"], "The chord")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Laced built-up aluminium columns (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Forces in the chords and lacing of a built-up aluminium column with two chords by Eurocode 9, "
            "with the initial bow, second-order effects and the shear stiffness of the lacing."
        ),
        keywords=(
            "laced column aluminium Eurocode 9",
            "built-up strut lacing shear stiffness aluminum",
            "chord force laced compression member EN 1999",
            "铝合金 缀条 组合柱",
            "欧标 铝合金 格构柱 缀条内力",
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
            choice(
                "lacing",
                (
                    "zigzag: diagonals only; zigzag_with_posts: diagonals with posts that carry no shear; n_lacing: "
                    "all diagonals one way, with loaded posts."
                ),
                "zigzag",
                "zigzag_with_posts",
                "n_lacing",
            ),
            positive(
                "panel_length",
                "Panel length along the chord; two diagonals of a zigzag, one diagonal otherwise.",
                "mm",
                "a",
            ),
            positive("diagonal_area", "Area of one diagonal in one plane.", "mm**2", "A_d"),
            positive("post_area", "Area of one post in one plane.", "mm**2", "A_v", required=False),
            positive(
                "planes",
                "Number of parallel lacing planes.",
                "1",
                "n",
                whole=True,
                default=2.0,
                default_reason="Lacing on two faces.",
            ),
            positive(
                "chord_resistance",
                "Buckling resistance of one chord over its own length (A-2203).",
                "kN",
                "N_b,Rd",
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Chord force over its resistance.", "1", "U"),
            Output("chord_force", "Largest force in one chord.", "kN", "N_ch"),
            Output("second_moment_effect", "Moment at mid-length with second-order effects.", "kN*m", "M_Ed"),
            Output("shear_force", "Shear force in the end panel.", "kN", "V_Ed"),
            Output("diagonal_force", "Force in one diagonal.", "kN", "N_d"),
            Output("post_force", "Force in one loaded post.", "kN", "N_v"),
            Output("amplification", "Growth of the moment.", "1", "k_II"),
            Output("critical_force", "Euler force without shear.", "kN", "N_cr"),
            Output("shear_stiffness", "Shear stiffness of the lacing.", "kN", "S_v"),
            Output("effective_inertia", "Second moment of area.", "mm**4", "I_eff"),
            Output("diagonal_length", "Length of one diagonal.", "mm", "d", intermediate=True),
        ),
        formulas=(
            "I_eff = 0.5·h_0²·A_ch, N_cr = π²·E·I_eff/L², e_0 = L/500",
            "zigzag: S_v = n·E·A_d·a·h_0²/(2·d³), d = √(h_0² + (a/2)²)",
            "with posts: S_v = n·E·A_d·a·h_0²/d³, d = √(h_0² + a²)",
            "n_lacing: S_v = n·E·A_d·a·h_0²/(d³·(1 + A_d·h_0³/(A_v·d³)))",
            "M_Ed = (N_Ed·e_0 + M_I)·k_II, k_II = 1/(1 − N_Ed/N_cr − N_Ed/S_v)",
            "N_ch = 0.5·N_Ed + M_Ed·h_0·A_ch/(2·I_eff), V_Ed = π·M_Ed/L",
            "N_d = V_Ed·d/(n·h_0), N_v = V_Ed/n, U = N_ch/N_b,Rd",
        ),
        assumptions=(
            "Two equal chords, equal panels, both ends pinned and held sideways.",
            "The centre lines of chords and lacing meet in one point.",
        ),
        limitations=(
            EN_NOTE,
            "Check the chord over one panel, the lacing in compression, and its joints.",
            ("Lacings on opposite faces should be the shadow of each other; otherwise the column twists."),
        ),
        sources=(en1999("6.4.1 and 6.4.2", "Laced compression members."),),
        related=(
            "mechanical/A-2502",
            "mechanical/A-2203",
            "mechanical/A-6101",
        ),
        formula=_formula,
    )
)
