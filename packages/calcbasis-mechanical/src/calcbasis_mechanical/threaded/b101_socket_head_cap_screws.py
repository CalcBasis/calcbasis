"""mechanical/B-101 — ISO 4762 hexagon socket head cap screws: head and socket dimensions."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/B-101"

ISO_4762 = Source(
    title="ISO 4762:2004 Hexagon socket head cap screws, dimensions",
    publisher="ISO",
    year=2004,
    license_status="method_cited",
    note="Individual dimensions entered as data in our own layout. M1.6 to M12 were compared with the free "
    "preview pages of ISO 4762:2004; all sizes with the DIN EN ISO 4762 table on fasten.it; head diameter, head "
    "height and socket size of M16 to M36 also with the table of engineersedge.com, and the socket sizes of M42 "
    "to M64 with the Wikipedia article ISO metric screw thread. The socket depth t of M14 and larger has one "
    "public source only (fasten.it).",
)

# d: (pitch P, head diameter dk max (plain head), head height k max, socket size s nominal, socket depth t min)
TABLE: dict[float, tuple[float, float, float, float, float]] = {
    1.6: (0.35, 3.0, 1.6, 1.5, 0.7),
    2.0: (0.4, 3.8, 2.0, 1.5, 1.0),
    2.5: (0.45, 4.5, 2.5, 2.0, 1.1),
    3.0: (0.5, 5.5, 3.0, 2.5, 1.3),
    4.0: (0.7, 7.0, 4.0, 3.0, 2.0),
    5.0: (0.8, 8.5, 5.0, 4.0, 2.5),
    6.0: (1.0, 10.0, 6.0, 5.0, 3.0),
    8.0: (1.25, 13.0, 8.0, 6.0, 4.0),
    10.0: (1.5, 16.0, 10.0, 8.0, 5.0),
    12.0: (1.75, 18.0, 12.0, 10.0, 6.0),
    14.0: (2.0, 21.0, 14.0, 12.0, 7.0),
    16.0: (2.0, 24.0, 16.0, 14.0, 8.0),
    20.0: (2.5, 30.0, 20.0, 17.0, 10.0),
    24.0: (3.0, 36.0, 24.0, 19.0, 12.0),
    30.0: (3.5, 45.0, 30.0, 22.0, 15.5),
    36.0: (4.0, 54.0, 36.0, 27.0, 19.0),
    42.0: (4.5, 63.0, 42.0, 32.0, 24.0),
    48.0: (5.0, 72.0, 48.0, 36.0, 28.0),
    56.0: (5.5, 84.0, 56.0, 41.0, 34.0),
    64.0: (6.0, 96.0, 64.0, 46.0, 38.0),
}


def _formula(v, ctx):
    d = v["nominal_diameter"]
    row = next((r for size, r in TABLE.items() if abs(size - d) <= 1.0e-6), None)
    if row is None:
        sizes = ", ".join(f"M{size:g}" for size in TABLE)
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: M{d:g} is not an ISO 4762 size ({sizes}).",
            hint="Use one of the listed sizes; M18, M22, M27 and M33 are not in ISO 4762.",
        )
    p, dk, k, s, t = row
    if d >= 14.0:
        ctx.warn(
            "socket_depth_one_source",
            "The socket depth t of M14 and larger was compared with one public source only.",
        )
    return {
        "pitch": p,
        "head_diameter": dk,
        "head_height": k,
        "socket_size": s,
        "socket_depth": t,
        "counterbore_depth": k,
    }


register(
    Calculation(
        id=CALC_ID,
        name="ISO 4762 socket head cap screw dimensions",
        version="1.0.0",
        summary=(
            "Gives the dimensions of an ISO 4762 hexagon socket head cap screw (M1.6 to M64): pitch, head "
            "diameter, head height, hexagon socket size (key size) and minimum socket depth. The bearing "
            "diameter for a joint calculation is about the head diameter; the head height is the least "
            "counterbore depth for a flush head."
        ),
        keywords=(
            "ISO 4762",
            "DIN 912",
            "socket head cap screw",
            "SHCS",
            "Allen key size",
            "hex key",
            "head diameter",
            "内六角圆柱头螺钉",
            "扳手尺寸",
            "沉头孔",
        ),
        inputs=(
            Param(
                "nominal_diameter",
                "Nominal thread diameter d, for example 8 mm for M8.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pitch", "Coarse thread pitch P.", "mm", "P"),
            Output("head_diameter", "Head diameter dk, maximum, plain head.", "mm", "d_k"),
            Output("head_height", "Head height k, maximum.", "mm", "k"),
            Output("socket_size", "Hexagon socket size s, nominal (key size).", "mm", "s"),
            Output("socket_depth", "Socket depth t, minimum.", "mm", "t"),
            Output(
                "counterbore_depth",
                "Least counterbore depth for a flush head: the maximum head height.",
                "mm",
                "k_{max}",
                intermediate=True,
            ),
        ),
        formulas=("table look-up by nominal diameter",),
        assumptions=("Steel screws to ISO 4762:2004, coarse thread, plain (not knurled) head.",),
        limitations=(
            "No lengths, thread lengths, under-head fillet or tolerances other than the listed maximum and minimum.",
            "Counterbore diameter and clearance holes are not given; see ISO 273 or mechanical/B-11 for holes.",
        ),
        sources=(ISO_4762,),
        related=("mechanical/B-11", "mechanical/B-17", "mechanical/B-01"),
        formula=_formula,
    )
)
