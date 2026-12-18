"""mechanical/G-9006 — approximate analysis of a parallel-chord Vierendeel girder."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9006"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STATICS = Source(
    title="Approximate analysis of Vierendeel girders with points of contraflexure at the middle of the chords "
    "and posts (structural analysis texts, e.g. Norris, Wilbur & Utku, Elementary Structural Analysis)",
    license_status="public_domain",
    note="With equal chords, the panel shear divides equally between them and each chord segment bends in "
    "double curvature about its midpoint. The chord axial force is the girder moment at the middle of the "
    "panel divided by the depth, and each post balances the chord moments at its joint.",
)


def panel_shears(panels: int, load: float) -> list[float]:
    """Signed shear in panels 1..n for a load on every interior joint."""
    return [load * (panels + 1 - 2 * k) / 2.0 for k in range(1, panels + 1)]


def panel_mid_moments(panels: int, panel: float, load: float) -> list[float]:
    """Girder bending moment at the middle of panels 1..n."""
    reaction = (panels - 1) * load / 2.0
    return [
        reaction * (k - 0.5) * panel - load * panel * sum(k - 0.5 - j for j in range(1, k))
        for k in range(1, panels + 1)
    ]


def post_moments(panels: int, panel: float, load: float) -> list[float]:
    """End moment of the posts at joints 0..n (one chord's unbalanced moment at the joint)."""
    shears = [0.0, *panel_shears(panels, load), 0.0]
    return [(shears[j] + shears[j + 1]) * panel / 4.0 for j in range(panels + 1)]


def _formula(v, ctx):
    n = round(v["panels"])
    if n % 2:
        raise CalcError(
            "invalid_value",
            f"{n} panels given; the number of panels must be even.",
            hint="Use 2, 4, 6, ... panels so that the girder and its loading are symmetric.",
        )
    panel = v["panel_length"]
    depth = v["depth"]
    load = v["joint_load"]
    shears = panel_shears(n, load)
    mids = panel_mid_moments(n, panel, load)
    posts = post_moments(n, panel, load)
    post = max(abs(m) for m in posts)
    return {
        "chord_moment": shears[0] * panel / 4.0,
        "chord_axial_force": max(mids) / depth,
        "chord_axial_end_panel": mids[0] / depth,
        "chord_shear": shears[0] / 2.0,
        "post_moment": post,
        "post_shear": 2.0 * post / depth,
        "end_post_moment": posts[0],
        "reaction": (n - 1) * load / 2.0,
        "midspan_moment": load * panel * n**2 / 8.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vierendeel girder: approximate analysis",
        version="1.0.0",
        summary=(
            "Approximate chord and post forces of a simply supported Vierendeel girder with parallel chords of "
            "equal stiffness, equal panels and an equal load on every interior joint, taking points of "
            "contraflexure at the middle of every chord segment and post. Returns the largest chord moment, "
            "chord axial force and chord shear, and the largest post moment and shear."
        ),
        keywords=(
            "Vierendeel girder",
            "Vierendeel truss",
            "open web girder",
            "rigid jointed frame girder",
            "contraflexure",
            "空腹桁架",
            "空腹梁",
            "费伦迪尔桁架",
            "反弯点法",
            "弦杆弯矩",
        ),
        inputs=(
            Param(
                "panels", "Number of equal panels (even).", unit="1", symbol="n", whole=True, hard_min=2, hard_max=40
            ),
            Param("panel_length", "Length of one panel.", unit="m", symbol="p", **_POS),
            Param("depth", "Depth between the chord centre lines.", unit="m", symbol="h", **_POS),
            Param("joint_load", "Downward load on each interior joint.", unit="kN", symbol="P", **_POS),
        ),
        outputs=(
            Output("chord_moment", "Largest bending moment in a chord, at the ends of the end panel.", "kN*m", "M_c"),
            Output("chord_axial_force", "Largest chord axial force, in the panels next to midspan.", "kN", "N_c"),
            Output("chord_shear", "Largest shear in one chord, in the end panel.", "kN", "V_c"),
            Output("post_moment", "Largest end moment in a post.", "kN*m", "M_p"),
            Output("post_shear", "Shear in that post.", "kN", "V_p"),
            Output(
                "chord_axial_end_panel",
                "Chord axial force in the end panel, which acts with the largest chord moment.",
                "kN",
                "N_c1",
                intermediate=True,
            ),
            Output("end_post_moment", "End moment of the post over the support.", "kN*m", "M_p0", intermediate=True),
            Output("reaction", "Reaction at each support.", "kN", "R", intermediate=True),
            Output(
                "midspan_moment", "Bending moment of the equivalent beam at midspan.", "kN*m", "M_0", intermediate=True
            ),
        ),
        formulas=(
            "V_k = P·(n + 1 − 2·k)/2 in panel k",
            "chord moment = V_k·p/4",
            "chord shear = V_k/2",
            "chord axial force = M at the middle of the panel / h",
            "post moment at joint j = (V_j + V_j+1)·p/4",
            "post shear = 2 × post moment / h",
        ),
        assumptions=(
            "Top and bottom chords have the same stiffness, so each takes half of the panel shear.",
            "Points of contraflexure lie at the middle of every chord segment and every post.",
            "Loads act at the interior joints; half goes to each chord through the posts, and the axial "
            "forces in the posts are not reported.",
        ),
        limitations=(
            "The method is a preliminary sizing tool. With chords of different stiffness, stiff or slender "
            "posts, or unequal panels the contraflexure points move and a frame analysis is needed.",
            "Deflection, which is often what governs a Vierendeel girder, is not calculated.",
            "Joint design for the post-to-chord moments is a separate check.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-9103", "mechanical/G-9002", "mechanical/G-9101"),
        formula=_formula,
    )
)
