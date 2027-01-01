"""mechanical/B-100 — ISO 262 fine pitch metric threads: selected pitches, basic diameters and stress area."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/B-100"

ISO_262 = Source(
    title="ISO 262:1998 ISO general purpose metric screw threads, selected sizes for screws, bolts and nuts; "
    "ISO 68-1 basic profile; ISO 898-1 stress area",
    publisher="ISO",
    year=1998,
    license_status="method_cited",
    note="Coarse and fine pitches of the selected sizes M1 to M64 entered as data. They were compared with "
    "the table of ISO 262 selected sizes in the Wikipedia article ISO metric screw thread (wikitext of December "
    "2026). Basic diameters and the stress area follow from the ISO 68-1 profile and the ISO 898-1 formula.",
)

# d: (coarse pitch, fine pitches in ISO 262 order)   [mm]
SIZES: dict[float, tuple[float, tuple[float, ...]]] = {
    1.0: (0.25, (0.2,)),
    1.2: (0.25, (0.2,)),
    1.4: (0.3, (0.2,)),
    1.6: (0.35, (0.2,)),
    1.8: (0.35, (0.2,)),
    2.0: (0.4, (0.25,)),
    2.5: (0.45, (0.35,)),
    3.0: (0.5, (0.35,)),
    3.5: (0.6, (0.35,)),
    4.0: (0.7, (0.5,)),
    5.0: (0.8, (0.5,)),
    6.0: (1.0, (0.75,)),
    7.0: (1.0, (0.75,)),
    8.0: (1.25, (1.0, 0.75)),
    10.0: (1.5, (1.25, 1.0)),
    12.0: (1.75, (1.5, 1.25)),
    14.0: (2.0, (1.5,)),
    16.0: (2.0, (1.5,)),
    18.0: (2.5, (2.0, 1.5)),
    20.0: (2.5, (2.0, 1.5)),
    22.0: (2.5, (2.0, 1.5)),
    24.0: (3.0, (2.0,)),
    27.0: (3.0, (2.0,)),
    30.0: (3.5, (2.0,)),
    33.0: (3.5, (2.0,)),
    36.0: (4.0, (3.0,)),
    39.0: (4.0, (3.0,)),
    42.0: (4.5, (3.0,)),
    45.0: (4.5, (3.0,)),
    48.0: (5.0, (3.0,)),
    52.0: (5.0, (4.0,)),
    56.0: (5.5, (4.0,)),
    60.0: (5.5, (4.0,)),
    64.0: (6.0, (4.0,)),
}
H = math.sqrt(3.0) / 2.0  # fundamental triangle height per unit pitch


def basic(d: float, p: float) -> tuple[float, float, float, float]:
    """(pitch diameter d2, minor diameter d3 of the bolt, stress diameter, stress area) in mm and mm²."""
    d2 = d - 0.75 * H * p
    d3 = d - 2.0 * (17.0 / 24.0) * H * p
    ds = (d2 + d3) / 2.0
    return d2, d3, ds, math.pi / 4.0 * ds**2


def _formula(v, ctx):
    d = v["nominal_diameter"]
    row = next((r for size, r in SIZES.items() if abs(size - d) <= 1.0e-6), None)
    if row is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: M{d:g} is not one of the ISO 262 selected sizes (M1 to M64).",
            hint="Use a selected size, or give the pitch directly to the thread geometry calculation mechanical/B-01.",
        )
    coarse, fines = row
    choice = v["fine_pitch"]
    index = 0 if choice == "first" else 1
    if index >= len(fines):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: ISO 262 gives only one fine pitch ({fines[0]:g} mm) for M{d:g}.",
            hint='Use fine_pitch "first".',
        )
    p = fines[index]
    d2, d3, _, a_s = basic(d, p)
    *_, a_s_coarse = basic(d, coarse)
    return {
        "pitch": p,
        "coarse_pitch": coarse,
        "pitch_diameter": d2,
        "minor_diameter": d3,
        "stress_area": a_s,
        "coarse_stress_area": a_s_coarse,
        "area_ratio": a_s / a_s_coarse,
    }


register(
    Calculation(
        id=CALC_ID,
        name="ISO 262 fine pitch metric threads",
        version="1.0.0",
        summary=(
            "Gives the fine pitch of an ISO 262 selected metric size (M1 to M64), with the coarse pitch for "
            "comparison, the basic pitch and minor diameters, the tensile stress area of the fine and coarse "
            "thread, and how much larger the fine thread area is. For sizes with two fine pitches (M8, M10, M12, "
            "M18, M20, M22) choose the first or the second."
        ),
        keywords=(
            "fine pitch",
            "fine thread",
            "ISO 262",
            "ISO 261",
            "M10x1.25",
            "M12x1.5",
            "stress area",
            "细牙螺纹",
            "螺距",
            "应力截面积",
        ),
        inputs=(
            Param(
                "nominal_diameter",
                "Nominal thread diameter d, for example 12 mm for M12.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "fine_pitch",
                "first: the first fine pitch listed in ISO 262 (for example 1.25 mm for M10); second: the second "
                "one where ISO 262 lists two (1 mm for M10).",
                kind="choice",
                choices=("first", "second"),
                default="first",
                default_reason="The first fine pitch is the usual one.",
            ),
        ),
        outputs=(
            Output("pitch", "Fine pitch P.", "mm", "P"),
            Output("coarse_pitch", "Coarse pitch of the same size.", "mm", "P_c"),
            Output("pitch_diameter", "Basic pitch diameter d2 = d - 0.649519 P.", "mm", "d_2"),
            Output(
                "minor_diameter",
                "Minor (root) diameter of the bolt thread d3 = d - 1.226869 P. This is root_diameter in mechanical/B-01, "
                "not its minor_diameter (d1 = D1, which is larger).",
                "mm",
                "d_3",
            ),
            Output("stress_area", "Tensile stress area of the fine thread.", "mm**2", "A_s"),
            Output(
                "coarse_stress_area", "Tensile stress area of the coarse thread.", "mm**2", "A_s,c", intermediate=True
            ),
            Output("area_ratio", "Fine thread stress area over coarse thread stress area.", "1", "A_s/A_s,c"),
        ),
        formulas=(
            "d2 = d - 0.649519 P",
            "d3 = d - 1.226869 P",
            "A_s = π/4 ((d2 + d3)/2)²",
        ),
        assumptions=("Basic profile of ISO 68-1; the stress area formula of ISO 898-1.",),
        limitations=(
            "Only the ISO 262 selected sizes and their fine pitches. Other ISO 261 combinations (for example "
            "M16x1) can be computed with mechanical/B-01.",
            "Fine threads strip more easily in soft nut materials; check the engagement length (mechanical/B-07).",
        ),
        sources=(ISO_262,),
        related=("mechanical/B-01", "mechanical/B-57", "mechanical/B-56", "mechanical/B-07"),
        formula=_formula,
    )
)
