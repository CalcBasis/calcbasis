"""mechanical/C-4407 — Column load shared by two crossing strip footings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._gb import not_negative, positive

CALC_ID = "mechanical/C-4407"
SCOPE = "Theory of beams on springs. It is not tied to one code. Regional codes may set other rules."
_THEORY = Source(
    title="Theory of the beam on independent springs (E. Winkler 1867; M. Hetényi, Beams on Elastic Foundation, 1946)",
    license_status="public_domain",
    note="Settlement and moment below a point load on an endless beam and on a beam with one end, derived here.",
)


def _beam(width: float, stiffness: float, springs: float, end: float | None) -> tuple[float, float, float]:
    """λ, settlement and moment below a load of 1. end is the distance of the load from the free end."""
    lam = (springs * width / (4.0 * stiffness)) ** 0.25
    settles = bends = 1.0
    if end is not None:
        u = lam * end
        fade = math.exp(-2.0 * u)
        settles += fade * (2.0 + math.cos(2.0 * u) - math.sin(2.0 * u))
        bends -= fade * (math.cos(2.0 * u) + math.sin(2.0 * u))
    return lam, settles * lam / (2.0 * springs * width), bends / (4.0 * lam)


def _formula(v, ctx):
    node, load, k = v["node"], v["column_load"], v["subgrade_modulus"]
    ends = {"inner": (False, False), "edge": (False, True), "corner": (True, True)}[node]
    result, beams = {}, []
    for name, ending in zip("xy", ends, strict=True):
        over = v[f"overhang_{name}"]
        if ending and over is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: strip {name} ends at this node and needs overhang_{name}.",
                hint="Give the length beyond the middle of the column.",
            )
        if not ending and over is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: strip {name} runs through this node, so overhang_{name} does not apply.",
                hint="At an edge node strip x runs along the edge and strip y ends.",
            )
        beams.append(_beam(v[f"width_{name}"], v[f"bending_stiffness_{name}"] * 1000.0, k * 1000.0, over))
    (lam_x, soft_x, bend_x), (lam_y, soft_y, bend_y) = beams
    share = soft_y / (soft_x + soft_y)
    settlement = load * share * soft_x
    result = {
        "load_x": load * share,
        "load_y": load * (1.0 - share),
        "share_x": 100.0 * share,
        "settlement": 1000.0 * settlement,
        "node_pressure": 1000.0 * k * settlement,
        "moment_x": load * share * bend_x,
        "moment_y": load * (1.0 - share) * bend_y,
        "characteristic_x": 1.0 / lam_x,
        "characteristic_y": 1.0 / lam_y,
        "double_area": v["width_x"] * v["width_y"],
    }
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column load shared by two crossing strip footings",
        version="1.0.0",
        summary="Share of a column load that each of two crossing strip footings takes at an inner, edge or corner node, with the settlement and the moments there, from beams on springs.",
        keywords=(
            "crossing strip footings",
            "grid foundation",
            "load distribution",
            "node",
            "beam on elastic foundation",
            "Winkler",
            "grillage",
            "十字交叉条形基础",
            "柱下交叉条形基础",
            "节点荷载分配",
            "交叉基础梁",
            "弹性地基梁",
            "井格基础",
        ),
        inputs=(
            Param(
                "node",
                "Where the column stands. inner: both strips run through. edge: strip x runs along the edge and strip y ends. corner: both strips end.",
                kind="choice",
                choices=("inner", "edge", "corner"),
            ),
            positive("column_load", "Load of the column.", "kN", "N"),
            positive(
                "subgrade_modulus",
                "Modulus of subgrade reaction of the ground below the strips (C-5001 to C-5003).",
                "MN/m**3",
                "k",
            ),
            positive("width_x", "Width of the base of strip x.", "m", "b_x"),
            positive("bending_stiffness_x", "Bending stiffness E·I of strip x.", "MN*m**2", "EI_x"),
            positive("width_y", "Width of the base of strip y.", "m", "b_y"),
            positive("bending_stiffness_y", "Bending stiffness E·I of strip y.", "MN*m**2", "EI_y"),
            not_negative(
                "overhang_x", "Length of strip x beyond the middle of the column, for a corner.", "m", "a_x", False
            ),
            not_negative(
                "overhang_y",
                "Length of strip y beyond the middle of the column, for an edge or a corner.",
                "m",
                "a_y",
                False,
            ),
        ),
        outputs=(
            Output("load_x", "Load that strip x takes.", "kN", "N_x"),
            Output("load_y", "Load that strip y takes.", "kN", "N_y"),
            Output("share_x", "Share of strip x.", "percent", "η_x"),
            Output("settlement", "Settlement of the node.", "mm", "y"),
            Output("node_pressure", "Pressure below the node.", "kPa", "p"),
            Output("moment_x", "Moment of strip x below its load.", "kN*m", "M_x"),
            Output("moment_y", "Moment of strip y below its load.", "kN*m", "M_y"),
            Output("characteristic_x", "Characteristic length of strip x.", "m", "S_x"),
            Output("characteristic_y", "Characteristic length of strip y.", "m", "S_y"),
            Output("double_area", "Area of the crossing, which both strips count.", "m**2", "ΔA"),
        ),
        formulas=(
            "λ = (k·b/(4·EI))^(1/4), S = 1/λ",
            "Z = 1 through; Z = 1 + e^(−2u)·(2 + cos 2u − sin 2u) at an end, u = λ·a",
            "y = N_x·λ_x·Z_x/(2·k·b_x) = N_y·λ_y·Z_y/(2·k·b_y), N_x + N_y = N",
            "M = N_i/(4·λ)·Y; Y = 1 through, 1 − e^(−2u)·(cos 2u + sin 2u) at an end",
            "p = k·y",
        ),
        assumptions=(
            "The ground acts as separate springs.",
            "Both strips settle by the same amount at the node. Their resistance to twisting is left out.",
            "The far ends of the strips and the other columns are more than about 3 characteristic lengths away.",
            "A moment of the column goes to the strip in its own direction.",
        ),
        limitations=(
            SCOPE,
            "Closer columns change the settlement and the moments. Then use the shares here and calculate each strip with all its loads (mechanical/C-5004).",
            "The area below the crossing counts for both strips. For narrow spacing add its pressure to the loads.",
            "The soil pressure must stay within the bearing capacity.",
        ),
        sources=(_THEORY,),
        related=(
            "mechanical/C-5004",
            "mechanical/C-4404",
            "mechanical/C-5001",
            "mechanical/C-2101",
        ),
        formula=_formula,
    )
)
