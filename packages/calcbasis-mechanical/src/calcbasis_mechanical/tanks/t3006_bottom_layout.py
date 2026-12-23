"""mechanical/T-3006 — plates and welds of a lap-welded tank bottom."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import DIAMETER, optional_zero, positive

CALC_ID = "mechanical/T-3006"


def _formula(v, ctx):
    lap = v["lap"] / 1000.0
    wide, long = v["plate_width"] - lap, v["plate_length"] - lap
    if min(wide, long) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the lap is wider than the plate.",
            hint="Check the units of lap and plate size.",
        )
    d = v["diameter"] + 2.0 * v["projection"] / 1000.0
    radius = d / 2.0
    # Strips of width w - lap lie side by side, symmetric to the middle of the tank.
    strips = max(1, math.ceil((d - lap) / wide - 1e-9))
    if strips * max(1, math.ceil((d - lap) / long)) > 200000:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: this needs more than 200,000 plates.",
            hint="Check the units of the plate size.",
        )
    edges = [(-strips / 2.0 + k) * wide for k in range(strips + 1)]

    def chord(y):
        return 2.0 * math.sqrt(max(radius**2 - y**2, 0.0))

    plates, short, seams = 0, 0.0, 0.0
    for low, high in zip(edges, edges[1:], strict=False):
        widest = chord(0.0 if low <= 0.0 <= high else min(abs(low), abs(high)))
        count = max(1, math.ceil((widest - lap) / long - 1e-9))
        plates += count
        short += (count - 1) * v["plate_width"]
    seams = sum(chord(y) for y in edges[1:-1])
    area = math.pi * radius**2
    bought = plates * v["plate_width"] * v["plate_length"]
    return {
        "plates": float(plates),
        "strips": float(strips),
        "bottom_diameter": d,
        "bottom_area": area,
        "long_seams": seams,
        "short_seams": short,
        "total_weld": seams + short,
        "lap_area": (seams + short) * lap,
        "net_mass": 7.85 * v["thickness"] * (area + (seams + short) * lap) / 1000.0,
        "bought_mass": 7.85 * v["thickness"] * bought / 1000.0,
        "centre_height": v["diameter"] / 2.0 * v["slope"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bottom plate layout of a storage tank",
        version="1.0.0",
        summary="Number of strips and plates, length of the lap welds, mass of steel and height of the centre for the lap-welded bottom of an upright storage tank.",
        keywords=(
            "tank bottom plate layout",
            "number of bottom plates tank",
            "weld length of tank bottom",
            "lap-welded tank bottom",
            "罐底排板",
            "罐底板张数",
            "罐底焊缝长度",
        ),
        inputs=(
            DIAMETER,
            optional_zero(
                "projection", "Width of the bottom outside the shell.", "mm", "a", "bottom ends at the shell"
            ),
            positive("plate_width", "Width of a plate.", "m", "w_p"),
            positive("plate_length", "Length of a plate.", "m", "l_p"),
            optional_zero("lap", "Width of the lap.", "mm", "c", "butt welds on backing strips"),
            positive("thickness", "Thickness of the bottom plates.", "mm", "t_b"),
            optional_zero(
                "slope", "Rise of the bottom over its run, to the centre.", None, "s", "flat bottom", hard_max=0.5
            ),
        ),
        outputs=(
            Output("plates", "Plates to buy, with one plate size.", "1", "N"),
            Output("strips", "Strips side by side.", "1", "n_s"),
            Output("bottom_diameter", "Diameter of the bottom.", "m", "D_b"),
            Output("bottom_area", "Area of the bottom.", "m**2", "A_b"),
            Output("long_seams", "Length of the welds between the strips.", "m", "L_1"),
            Output("short_seams", "Length of the welds inside the strips, at most.", "m", "L_2"),
            Output("total_weld", "Length of all these welds.", "m", "L"),
            Output("lap_area", "Area where plates lie on each other.", "m**2", "A_l"),
            Output("net_mass", "Mass of the finished bottom.", "t", "m_n"),
            Output("bought_mass", "Mass of the plates to buy.", "t", "m_p"),
            Output("centre_height", "Height of the centre above the edge.", "m", "h_c"),
        ),
        formulas=(
            "D_b = D + 2·a, n_s = (D_b − c)/(w_p − c) rounded up, strips symmetric to the middle",
            "N = sum over the strips of (B_i − c)/(l_p − c) rounded up, B_i = widest chord of strip i",
            "L_1 = sum of √(D_b² − 4·y²) over the seams at y, L_2 = Σ (N_i − 1)·w_p, L = L_1 + L_2",
            "A_b = π/4·D_b², A_l = L·c, m_n = ρ·t_b·(A_b + A_l), m_p = ρ·t_b·N·w_p·l_p, ρ = 7850 kg/m³",
            "h_c = s·D/2",
        ),
        assumptions=(
            "All plates have one size and the strips run straight across the tank.",
            "Cut pieces are not used a second time. A plan by hand can save some plates.",
        ),
        limitations=(
            "A first list for buying and pricing, not a cutting plan. Annular plates under the shell are not included.",
            "Tank codes ask for a smallest lap and a smallest distance between places where three plates meet.",
        ),
        sources=(
            Source(
                title="Strips across a circle: chords, seams and number of plates",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Plain geometry, checked against a count on a fine grid.",
            ),
        ),
        related=("mechanical/T-3001", "mechanical/T-1005", "mechanical/T-1006"),
        formula=_formula,
    )
)
