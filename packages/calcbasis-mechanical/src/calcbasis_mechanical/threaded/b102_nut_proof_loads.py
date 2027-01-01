"""mechanical/B-102 — proof loads of steel nuts with coarse thread by ISO 898-2 property class (data)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import H_OVER_P

CALC_ID = "mechanical/B-102"

ISO_898_2 = Source(
    title="ISO 898-2:2012 Mechanical properties of fasteners made of carbon steel and alloy steel, part 2: nuts "
    "with specified property classes, coarse thread and fine pitch thread (table of proof loads, coarse thread)",
    publisher="ISO",
    year=2012,
    license_status="method_cited",
    note="Individual proof loads entered as data in our own layout; no text is reproduced. All values were "
    "compared with the metric nut proof load table of The Engineering ToolBox, classes 8, 10 and 12 also with "
    "the nut table of SLS Bearings, and twelve values of classes 6, 8 and 10 with a public copy of the 2012 "
    "edition. The 2022 edition deleted class 9 (not included here) and raised the proof loads of classes 6 "
    "and 8 for M27 to M39; those new values were not found in a public source.",
)

CLASSES = ("04", "05", "5", "6", "8", "10", "12")
# d: (pitch, proof load [N] for classes 04, 05, 5, 6, 8, 10, 12)
TABLE: dict[float, tuple[float, tuple[float, ...]]] = {
    5.0: (0.8, (5400, 7100, 8250, 9500, 12140, 14800, 16300)),
    6.0: (1.0, (7640, 10000, 11700, 13500, 17200, 20900, 23100)),
    8.0: (1.25, (13900, 18300, 21600, 24900, 31800, 38100, 42500)),
    10.0: (1.5, (22000, 29000, 34200, 39400, 50500, 60300, 67300)),
    12.0: (1.75, (32000, 42200, 51400, 59000, 74200, 88500, 100300)),
    14.0: (2.0, (43700, 57500, 70200, 80500, 101200, 120800, 136900)),
    16.0: (2.0, (59700, 78500, 95800, 109900, 138200, 164900, 186800)),
    18.0: (2.5, (73000, 96000, 121000, 138200, 176600, 203500, 230400)),
    20.0: (2.5, (93100, 122500, 154400, 176400, 225400, 259700, 294000)),
    22.0: (2.5, (115000, 151500, 190900, 218200, 278800, 321200, 363600)),
    24.0: (3.0, (134100, 176500, 222400, 254200, 324800, 374200, 423600)),
    27.0: (3.0, (174400, 229500, 289200, 330500, 422300, 486500, 550800)),
    30.0: (3.5, (213200, 280500, 353400, 403900, 516100, 594700, 673200)),
    33.0: (3.5, (263700, 347000, 437200, 499700, 638500, 735600, 832800)),
    36.0: (4.0, (310500, 408500, 514700, 588200, 751600, 866000, 980400)),
    39.0: (4.0, (370900, 488000, 614900, 702700, 897900, 1035000, 1171000)),
}


def stress_area(d: float, p: float) -> float:
    d2 = d - 0.75 * H_OVER_P * p
    d3 = d - 1.25 * H_OVER_P * p - H_OVER_P * p / 6.0
    return math.pi / 4.0 * ((d2 + d3) / 2.0) ** 2


def _formula(v, ctx):
    d, cls = v["nominal_diameter"], v["property_class"]
    row = next((r for size, r in TABLE.items() if abs(size - d) <= 1.0e-6), None)
    if row is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: M{d:g} is not a coarse thread size from M5 to M39 in the table.",
            hint="Use a size from M5 to M39 (M5, M6, M8, M10, M12, M14, M16, M18, M20, M22, M24, M27, M30, M33, M36, M39).",
        )
    pitch, loads = row
    load = loads[CLASSES.index(cls)]
    area = stress_area(d, pitch)
    if cls in ("6", "8") and d >= 27.0:
        ctx.warn(
            "edition_2022_higher",
            "ISO 898-2:2022 raised the proof loads of classes 6 and 8 for M27 to M39; the 2012 value is returned "
            "and is on the safe side for checking a nut against a load.",
        )
    if cls in ("04", "05"):
        ctx.warn(
            "thin_nut", "Classes 04 and 05 are thin nuts (style 0); they are not meant to carry the full bolt load."
        )
    out = {"proof_load": load / 1000.0, "proof_stress": load / area, "stress_area": area, "pitch": pitch}
    f = v["bolt_load"]
    if f is not None:
        out["utilization"] = f * 1000.0 / load
        if f * 1000.0 > load:
            ctx.warn("above_proof_load", "The load is above the proof load of the nut.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Proof load of steel nuts by property class (ISO 898-2 data)",
        version="1.0.0",
        summary=(
            "Gives the ISO 898-2 proof load of a carbon or alloy steel nut with coarse thread, M5 to M39, for "
            "property classes 04, 05, 5, 6, 8, 10 and 12, the matching proof stress over the stress area of the "
            "mating bolt, and optionally how much of the proof load a given bolt load uses. A nut of class 8 "
            "goes with bolts up to 8.8, class 10 with 10.9, class 12 with 12.9."
        ),
        keywords=(
            "nut proof load",
            "ISO 898-2",
            "螺母保证载荷",
            "螺母性能等级",
            "property class 8 nut",
            "class 10 nut",
        ),
        inputs=(
            Param(
                "nominal_diameter",
                "Nominal thread diameter D (M5 to M39).",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "property_class",
                "Nut property class: 04 or 05 (thin nuts), 5, 6, 8, 10 or 12.",
                kind="choice",
                choices=CLASSES,
            ),
            Param(
                "bolt_load",
                "Tensile load in the bolt, to compare with the proof load. Optional.",
                unit="kN",
                symbol="F",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("proof_load", "Proof load of the nut.", "kN", "F_p"),
            Output("proof_stress", "Proof load divided by the stress area of the mating bolt.", "MPa", "S_p"),
            Output("stress_area", "Stress area A_s of the mating bolt thread.", "mm**2", "A_s", intermediate=True),
            Output("pitch", "Coarse pitch P.", "mm", "P", intermediate=True),
            Output("utilization", "Bolt load / proof load.", "1", "F/F_p"),
        ),
        formulas=("S_p = F_p / A_s, A_s = π/4 ((d_2 + d_3)/2)²", "F / F_p"),
        assumptions=("Nut tested on a hardened mandrel as in the standard; coarse thread only.",),
        limitations=(
            "Fine pitch nuts, class 9 and nuts below M5 or above M39 are not covered.",
            "Values of the 2012 edition; the 2022 edition raised classes 6 and 8 for M27 to M39.",
        ),
        sources=(ISO_898_2,),
        related=("mechanical/B-56", "mechanical/B-07", "mechanical/B-11", "mechanical/B-27"),
        formula=_formula,
    )
)
