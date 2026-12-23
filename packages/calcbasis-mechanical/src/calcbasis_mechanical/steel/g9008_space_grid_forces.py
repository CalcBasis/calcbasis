"""mechanical/G-9008 — member forces of a flat double-layer grid roof as a plate without twisting stiffness."""

from __future__ import annotations

from math import cos, cosh, pi, sin, sinh, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9008"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def bending(span, other, own, cross, load, place):
    """Moment along span on the centre line, at a distance from the middle, per unit width."""
    total = 0.0
    for n in range(1, 100, 2):
        rate = (cross / (4.0 * own)) ** 0.25 * n * pi / other
        half, here = rate * span / 2.0, rate * place
        if half > 300.0:
            break
        base = cosh(2.0 * half) + cos(2.0 * half)
        part = sinh(half) * sin(half) * cosh(here) * cos(here) - cosh(half) * cos(half) * sinh(here) * sin(here)
        total += (1.0 if n % 4 == 1 else -1.0) * 4.0 * load / (n * pi) * part / (rate**2 * base)
    return total


def largest(span, other, own, cross, load):
    """Largest moment along span on the centre line."""
    step = span / 80.0
    values = [bending(span, other, own, cross, load, step * i) for i in range(41)]
    best = values.index(max(values))
    low, high = step * max(best - 1, 0), step * min(best + 1, 40)
    for _ in range(40):
        left, right = low + (high - low) * 0.382, low + (high - low) * 0.618
        if bending(span, other, own, cross, load, left) >= bending(span, other, own, cross, load, right):
            high = right
        else:
            low = left
    return bending(span, other, own, cross, load, (low + high) / 2.0)


def support(span, other, own, cross, load):
    """Shear at the middle of the edge and deflection at the centre, per unit width."""
    shear = sag = 0.0
    for n in range(1, 400, 2):
        part = (1.0 if n % 4 == 1 else -1.0) * 4.0 * load / (n * pi)
        rate = (cross / (4.0 * own)) ** 0.25 * n * pi / other
        half = rate * span / 2.0
        slide, rest = 1.0, 0.0
        if half < 300.0:
            base = cosh(2.0 * half) + cos(2.0 * half)
            slide = (sinh(2.0 * half) + sin(2.0 * half)) / base
            rest = 2.0 * cosh(half) * cos(half) / base
        shear += part / (2.0 * rate) * slide
        sag += part / (4.0 * own * rate**4) * (1.0 - rest)
    return shear, sag


def _formula(v, ctx):
    first, second, depth, cell = v["span_x"], v["span_y"], v["grid_depth"], v["module_size"]
    load, ratio = v["load"], v["stiffness_ratio"]
    if cell > min(first, second) / 4.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the grid has fewer than four modules across a span, too few to act as a plate. No result is returned.",
            hint="Use a smaller module, or analyse the bars one by one.",
        )
    top, bottom = v["top_chord_area"], v["bottom_chord_area"]
    if (top is None) != (bottom is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the deflection needs both chord areas. No result is returned.",
            hint="Enter top_chord_area and bottom_chord_area, or neither.",
        )
    mx, my = largest(first, second, 1.0, ratio, load), largest(second, first, ratio, 1.0, load)
    qx, sag = support(first, second, 1.0, ratio, load)
    qy, _ = support(second, first, ratio, 1.0, load)
    out = {"chord_force_x": mx * cell / depth, "chord_force_y": my * cell / depth}
    if v["grid_type"] == "square_pyramids":
        long, count = sqrt(depth**2 + cell**2 / 2.0), 2.0
    else:
        long, count = sqrt(depth**2 + cell**2), 1.0
    out["diagonal_force_x"] = qx * cell * long / depth / count
    out["diagonal_force_y"] = qy * cell * long / depth / count
    out |= {"moment_x": mx, "moment_y": my, "reaction_x": qx * cell, "reaction_y": qy * cell, "diagonal_length": long}
    if top is not None:
        rigid = v["elastic_modulus"] * top * bottom / (top + bottom) / 1e3 * depth**2 / cell  # kN m2 per m
        out["deflection"] = sag / rigid * 1e3
        out["deflection_ratio"] = min(first, second) * 1e3 / out["deflection"]
    if max(first, second) > 1.5 * min(first, second):
        ctx.warn(
            "one_way",
            "The plan is long. The short direction carries most of the load, so a grid gains little over parallel trusses.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Space grid roof: member forces of a flat double-layer grid",
        version="1.0.0",
        summary="First estimate of the chord and diagonal forces, edge reactions and deflection of a flat double-layer grid that is simply supported on all four sides under uniform load, from a plate without twisting stiffness.",
        keywords=(
            "space frame roof member forces",
            "double layer grid roof",
            "space truss preliminary design",
            "two-way truss grid",
            "square pyramid grid chord force",
            "grid roof equivalent plate",
            "网架 杆件内力 估算",
            "网架 弦杆 腹杆 内力",
            "拟夹层板法",
            "正放四角锥网架",
            "两向正交正放网架",
            "空间网格结构",
        ),
        inputs=(
            Param(
                "grid_type",
                "square_pyramids: square pyramids, chords parallel to the edges, four diagonals at each node. crossed_trusses: two sets of vertical trusses at right angles, one diagonal per module.",
                kind="choice",
                choices=("square_pyramids", "crossed_trusses"),
            ),
            Param("span_x", "Span in the x direction, between supports.", unit="m", symbol="a", **_POS),
            Param("span_y", "Span in the y direction, between supports.", unit="m", symbol="b", **_POS),
            Param(
                "grid_depth", "Distance between the axes of the top and bottom chords.", unit="m", symbol="h", **_POS
            ),
            Param(
                "module_size",
                "Size of one square module, the distance between parallel chords.",
                unit="m",
                symbol="s",
                **_POS,
            ),
            Param("load", "Uniform load on the roof, own weight included.", unit="kPa", symbol="q", **_POS),
            Param(
                "stiffness_ratio",
                "Bending stiffness of the y direction over that of the x direction. 1 for equal chords.",
                unit="1",
                symbol="k",
                default=1.0,
                default_reason="Equal chords in both directions.",
                **_POS,
            ),
            Param(
                "top_chord_area",
                "Mean area of a top chord bar, for the deflection.",
                unit="mm^2",
                symbol="A_t",
                required=False,
                **_POS,
            ),
            Param(
                "bottom_chord_area",
                "Mean area of a bottom chord bar, for the deflection.",
                unit="mm^2",
                symbol="A_b",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the bars.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="Steel.",
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "chord_force_x",
                "Largest force of a chord bar along x, on the centre line. Compression in the top chord, tension in the bottom chord.",
                "kN",
                "N_x",
            ),
            Output("chord_force_y", "Largest force of a chord bar along y, on the centre line.", "kN", "N_y"),
            Output(
                "diagonal_force_x",
                "Largest force of a diagonal at the middle of an edge that supports the x direction.",
                "kN",
                "D_x",
            ),
            Output(
                "diagonal_force_y",
                "Largest force of a diagonal at the middle of an edge that supports the y direction.",
                "kN",
                "D_y",
            ),
            Output("deflection", "Deflection at the centre from the chords alone.", "mm", "w"),
            Output("deflection_ratio", "Shorter span over deflection.", "1", "L_w"),
            Output(
                "moment_x",
                "Largest moment along x on the centre line, per metre of width.",
                "kN*m/m",
                "m_x",
                intermediate=True,
            ),
            Output(
                "moment_y",
                "Largest moment along y on the centre line, per metre of width.",
                "kN*m/m",
                "m_y",
                intermediate=True,
            ),
            Output(
                "reaction_x",
                "Largest reaction of one edge node that supports the x direction.",
                "kN",
                "R_x",
                intermediate=True,
            ),
            Output(
                "reaction_y",
                "Largest reaction of one edge node that supports the y direction.",
                "kN",
                "R_y",
                intermediate=True,
            ),
            Output("diagonal_length", "Length of a diagonal.", "m", "l_d", intermediate=True),
        ),
        formulas=(
            "K·∂⁴w/∂x⁴ + k·K·∂⁴w/∂y⁴ = q, edges held and free to turn",
            "w = Σ X_n(x)·sin(n·π·y/b), n = 1, 3, 5, ...",
            "K·d⁴X_n/dx⁴ + k·K·(n·π/b)⁴·X_n = 4·q/(n·π)",
            "N_x = m_x·s/h, N_y = m_y·s/h",
            "l_d = √(h² + s²/2) pyramids, √(h² + s²) crossed trusses",
            "D = R·l_d/(2·h) pyramids, R·l_d/h crossed trusses",
            "K = E·A_t·A_b/(A_t + A_b)·h²/s",
        ),
        assumptions=(
            "Pinned bars, loads at the nodes, vertical supports at all edge nodes and no horizontal restraint.",
            "The chords run parallel to the edges and have no diagonal bars between them, so the grid has no twisting stiffness.",
            "The bars of one direction have the same stiffness everywhere.",
            "In the long direction of a long plan the largest moment is not at the middle. The centre line is searched for it.",
            "The edge shear counts the load right up to the support, which is a little too much for the first diagonal.",
        ),
        limitations=(
            "For the first sizes of the bars only. The final design needs an analysis of the real bars.",
            "Grids on columns, diagonal grids, triangular grids and curved shells are not covered.",
            "The deflection leaves out the diagonals, so the real one is larger.",
            "Buckling of the bars, the nodes, temperature and earthquake are not covered.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="Statics of a rectangular plate without twisting stiffness, solved by a series of beams on an elastic support",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Own derivation. The strips along one direction rest on the strips of the other direction, term by term of a sine series.",
            ),
        ),
        related=(
            "mechanical/G-9002",
            "mechanical/G-9001",
        ),
        formula=_formula,
    )
)
