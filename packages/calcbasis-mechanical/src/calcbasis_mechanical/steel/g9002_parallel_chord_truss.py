"""mechanical/G-9002 — parallel-chord Pratt, Howe and Warren trusses under equal panel loads."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g9001_plane_truss_forces import read_truss, solve

CALC_ID = "mechanical/G-9002"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STATICS = Source(
    title="Member forces of parallel-chord trusses by the methods of joints and sections (Timoshenko & Young, "
    "Theory of Structures; Hibbeler, Structural Analysis)",
    license_status="public_domain",
    note="A section through a panel gives the chord forces as the bending moment at the opposite joint "
    "divided by the depth, and the diagonal force as the panel shear divided by the sine of its slope. The "
    "forces here are found by joint equilibrium of the whole truss and agree with those expressions.",
)


def build(kind: str, panels: int, panel: float, depth: float) -> tuple[list[dict], list[dict], dict[str, range]]:
    """Joint and member tables in the form used by G-9001, and the member index ranges by type.

    Bottom joints are rows 1..n+1 from left to right, top joints rows n+2..2n+2."""
    n = panels
    nodes = []
    for level in (0.0, depth):
        for j in range(n + 1):
            nodes.append(
                {"x": j * panel, "y": level, "load_x": 0.0, "load_y": 0.0, "restraint_x": 0.0, "restraint_y": 0.0}
            )
    nodes[0]["restraint_x"] = nodes[0]["restraint_y"] = 1.0
    nodes[n]["restraint_y"] = 1.0

    def bottom(j):
        return j + 1

    def top(j):
        return n + 2 + j

    members = [{"start": bottom(j), "end": bottom(j + 1)} for j in range(n)]
    members += [{"start": top(j), "end": top(j + 1)} for j in range(n)]
    members += [{"start": bottom(j), "end": top(j)} for j in range(n + 1)]
    for k in range(1, n + 1):
        left_half = k <= n // 2
        if kind == "pratt":
            falling = left_half
        elif kind == "howe":
            falling = not left_half
        else:
            falling = k % 2 == 0
        members.append({"start": top(k - 1), "end": bottom(k)} if falling else {"start": bottom(k - 1), "end": top(k)})
    groups = {
        "bottom": range(0, n),
        "top": range(n, 2 * n),
        "vertical": range(2 * n, 3 * n + 1),
        "diagonal": range(3 * n + 1, 4 * n + 1),
    }
    return nodes, members, groups


def member_forces(
    kind: str, panels: int, panel: float, depth: float, load: float, loaded: str
) -> dict[str, list[float]]:
    """Forces by member type (tension positive) for a load on every interior joint of one chord."""
    nodes, members, groups = build(kind, panels, panel, depth)
    offset = panels + 1 if loaded == "top" else 0
    for j in range(1, panels):
        nodes[offset + j]["load_y"] = -load
    truss = read_truss(nodes, members, CALC_ID)
    forces, _ = solve(truss, [row[name] for row in nodes for name in ("load_x", "load_y")])
    scale = max(abs(f) for f in forces) or 1.0
    forces = [0.0 if abs(f) < 1e-9 * scale else f for f in forces]
    return {name: [forces[i] for i in index] for name, index in groups.items()}


def _formula(v, ctx):
    n = round(v["panels"])
    if n % 2:
        raise CalcError(
            "invalid_value",
            f"{n} panels given; the number of panels must be even.",
            hint="These symmetric layouts have a vertical at midspan, so use 2, 4, 6, ... panels.",
        )
    panel = v["panel_length"]
    depth = v["depth"]
    load = v["panel_load"]
    forces = member_forces(v["truss_type"], n, panel, depth, load, v["loaded_chord"])
    angle = math.degrees(math.atan2(depth, panel))
    if not 30.0 <= angle <= 60.0:
        ctx.warn(
            "diagonal_slope_unusual",
            f"The diagonals slope at {angle:.0f}° to the chords. Slopes between about 30° and 60° keep the "
            "diagonal forces and the joint details reasonable.",
        )
    return {
        "top_chord_force": max(0.0, -min(forces["top"])),
        "bottom_chord_force": max(0.0, max(forces["bottom"])),
        "diagonal_tension": max(0.0, max(forces["diagonal"])),
        "diagonal_compression": max(0.0, -min(forces["diagonal"])),
        "vertical_compression": max(0.0, -min(forces["vertical"])),
        "vertical_tension": max(0.0, max(forces["vertical"])),
        "reaction": (n - 1) * load / 2.0,
        "midspan_moment": load * panel * n**2 / 8.0,
        "diagonal_angle": angle,
        "diagonal_length": math.hypot(panel, depth),
        "span": n * panel,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Parallel-chord truss forces: Pratt, Howe and Warren",
        version="1.0.0",
        summary=(
            "Largest member forces of a simply supported parallel-chord truss with equal panels and an equal "
            "load on every interior joint of the top or bottom chord. Covers the Pratt and Howe layouts and "
            "the Warren layout with verticals, and returns the largest top and bottom chord forces, the "
            "largest diagonal tension and compression, and the largest forces in the verticals."
        ),
        keywords=(
            "Pratt truss",
            "Howe truss",
            "Warren truss",
            "parallel chord truss",
            "truss member forces",
            "truss force coefficients",
            "lattice girder",
            "平行弦桁架",
            "桁架内力系数",
            "普拉特桁架",
            "豪式桁架",
            "华伦桁架",
            "桁架杆件内力",
        ),
        inputs=(
            Param(
                "truss_type",
                "Layout of the diagonals. Pratt: diagonals fall towards midspan. Howe: diagonals rise towards "
                "midspan. Warren: diagonals alternate, starting upward from the support, with verticals at "
                "every joint.",
                kind="choice",
                choices=("pratt", "howe", "warren"),
            ),
            Param(
                "panels", "Number of equal panels (even).", unit="1", symbol="n", whole=True, hard_min=2, hard_max=18
            ),
            Param("panel_length", "Length of one panel.", unit="m", symbol="p", **_POS),
            Param("depth", "Depth between the chord centre lines.", unit="m", symbol="h", **_POS),
            Param(
                "panel_load", "Downward load on each interior joint of the loaded chord.", unit="kN", symbol="P", **_POS
            ),
            Param(
                "loaded_chord",
                "Chord whose joints carry the loads.",
                kind="choice",
                choices=("top", "bottom"),
            ),
        ),
        outputs=(
            Output("top_chord_force", "Largest compression in the top chord.", "kN", "N_t"),
            Output("bottom_chord_force", "Largest tension in the bottom chord.", "kN", "N_b"),
            Output("diagonal_tension", "Largest tension in a diagonal (zero if none is in tension).", "kN", "D_t"),
            Output("diagonal_compression", "Largest compression in a diagonal (zero if none).", "kN", "D_c"),
            Output("vertical_compression", "Largest compression in a vertical, end posts included.", "kN", "V_c"),
            Output("vertical_tension", "Largest tension in a vertical (zero if none).", "kN", "V_t"),
            Output("reaction", "Reaction at each support.", "kN", "R"),
            Output(
                "midspan_moment", "Bending moment of the equivalent beam at midspan.", "kN*m", "M_0", intermediate=True
            ),
            Output("diagonal_angle", "Slope of the diagonals to the chords.", "deg", "θ", intermediate=True),
            Output("diagonal_length", "Length of a diagonal.", "m", "l_d", intermediate=True),
            Output("span", "Span of the truss.", "m", "L", intermediate=True),
        ),
        formulas=(
            "R = (n − 1)·P/2",
            "M_j = P·p·j·(n − j)/2 at joint j",
            "chord force = M_j/h at the joint opposite the panel",
            "V_k = P·(n + 1 − 2·k)/2 in panel k",
            "diagonal force = V_k/sin θ",
            "tan θ = h/p",
        ),
        assumptions=(
            "Pin-jointed members, loads at the joints only, supports at the ends of the bottom chord.",
            "Every interior joint of the loaded chord carries the same load. Loads on the end joints go "
            "straight to the supports (through the end posts if on the top chord) and are not included.",
            "The Warren layout has verticals at every joint; those not needed to carry a load are zero-force members.",
        ),
        limitations=(
            "Only gravity loading with equal panel loads. Unequal or partial loading, which can reverse the "
            "force in the diagonals near midspan, needs the general plane truss calculation.",
            "Pitched, bowstring and fink trusses are not covered.",
            "Member resistance, buckling lengths and self-weight are not considered.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-9001", "mechanical/G-9003"),
        formula=_formula,
    )
)
