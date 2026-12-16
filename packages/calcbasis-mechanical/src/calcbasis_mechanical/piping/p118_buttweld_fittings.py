"""mechanical/P-118 — dimensions of ASME B16.9 butt-welding fittings."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-118"
INCH = 25.4

B16_9 = Source(
    title="ASME B16.9, Factory-Made Wrought Buttwelding Fittings: centre-to-end and end-to-end dimensions, as "
    "tabulated by Texas Flange (butt weld fitting dimension charts) and ProjectMaterials (ASME B16.9 fittings "
    "dimensions)",
    license_status="method_cited",
    note="Read on 2026-12-16. Elbows (90° long radius, 45° long radius, 90° short radius), straight tees and "
    "reducers were compared size by size, NPS 1/2 to 24, between the Texas Flange inch charts and the "
    "ProjectMaterials millimetre tables. They agree everywhere except NPS 3/4 elbows, where ProjectMaterials "
    "gives the older 1.12 in (90°) and 0.44 in (45°) and Texas Flange the 1.50 in and 0.75 in of current "
    "editions; the current values are used and flagged. Cap lengths come from ProjectMaterials alone; its NPS 16 "
    "value (178.8 mm) is not a whole fraction of an inch and is taken as 7.00 in (177.8 mm). The standard itself "
    "was not read.",
    url="https://texasflange.com/butt-weld-fittings/",
)

SIZES = (
    "1/2", "3/4", "1", "1-1/4", "1-1/2", "2", "2-1/2", "3", "4", "5", "6", "8", "10", "12", "14", "16", "18", "20",
    "24",
)  # fmt: skip
# dimensions in inches, in the order of SIZES; None where the fitting is not tabulated in that size
DIMENSIONS_IN = {
    "elbow_90_long_radius": (
        1.5, 1.5, 1.5, 1.88, 2.25, 3.0, 3.75, 4.5, 6.0, 7.5, 9.0, 12.0, 15.0, 18.0, 21.0, 24.0, 27.0, 30.0, 36.0,
    ),
    "elbow_45_long_radius": (
        0.62, 0.75, 0.88, 1.0, 1.12, 1.38, 1.75, 2.0, 2.5, 3.12, 3.75, 5.0, 6.25, 7.5, 8.75, 10.0, 11.25, 12.5, 15.0,
    ),
    "elbow_90_short_radius": (
        None, None, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 24.0,
    ),
    "tee": (
        1.0, 1.12, 1.5, 1.88, 2.25, 2.5, 3.0, 3.38, 4.12, 4.88, 5.62, 7.0, 8.5, 10.0, 11.0, 12.0, 13.5, 15.0, 17.0,
    ),
    "reducer": (
        None, 1.5, 2.0, 2.0, 2.5, 3.0, 3.5, 3.5, 4.0, 5.0, 5.5, 6.0, 7.0, 8.0, 13.0, 14.0, 15.0, 20.0, 20.0,
    ),
    "cap": (
        None, None, 1.5, 1.5, 1.5, 1.5, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 6.5, 7.0, 8.0, 9.0, 10.5,
    ),
}  # fmt: skip
FITTINGS = tuple(DIMENSIONS_IN)
_CENTRE_TO_END = ("elbow_90_long_radius", "elbow_45_long_radius", "elbow_90_short_radius", "tee")


def dimension_in(fitting: str, size: str, calc_id: str = CALC_ID) -> float:
    value = DIMENSIONS_IN[fitting][SIZES.index(size)]
    if value is None:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: {fitting} is not tabulated in NPS {size}. No result is "
            "returned.",
            hint="Short radius elbows and caps start at NPS 1; reducers at NPS 3/4 (large end).",
        )
    return value


def _formula(v, ctx):
    fitting, size = v["fitting"], v["nominal_size"]
    value = dimension_in(fitting, size)
    out = {}
    if fitting in _CENTRE_TO_END:
        out["centre_to_end"] = value * INCH
    else:
        out["end_to_end_length"] = value * INCH
    if fitting in ("elbow_90_long_radius", "elbow_90_short_radius"):
        out["bend_radius"] = value * INCH
    if size == "3/4" and fitting in ("elbow_90_long_radius", "elbow_45_long_radius"):
        ctx.warn(
            "edition_dependent",
            "NPS 3/4 long radius elbows were shorter in older editions (1.12 in for 90°, 0.44 in for 45°); "
            "existing fittings may have those dimensions.",
        )
    if fitting == "cap":
        ctx.warn(
            "cap_wall_limit",
            "The cap length applies up to a limiting wall thickness; heavier caps are longer. Confirm heavy-wall "
            "caps with the supplier.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Butt-welding fitting dimensions (ASME B16.9)",
        version="1.0.0",
        summary=(
            "Looks up the centre-to-end dimension of ASME B16.9 long radius 90° and 45° elbows, short radius 90° "
            "elbows and straight tees, and the end-to-end length of reducers and caps, for NPS 1/2 to 24."
        ),
        keywords=(
            "butt weld fitting dimensions",
            "ASME B16.9",
            "long radius elbow centre to end",
            "short radius elbow dimension",
            "tee centre to end",
            "reducer length",
            "pipe cap length",
            "对焊管件尺寸",
            "弯头中心至端面",
            "三通尺寸",
            "异径管长度",
        ),
        inputs=(
            Param(
                "fitting",
                "Fitting type. For a reducer the nominal size is that of the large end.",
                kind="choice",
                choices=FITTINGS,
            ),
            Param(
                "nominal_size",
                'Nominal pipe size as text, for example "3/4", "1-1/2", "8", "24".',
                kind="choice",
                choices=SIZES,
            ),
        ),
        outputs=(
            Output("centre_to_end", "Centre-to-end dimension (elbows and tees).", "mm", "A"),
            Output("end_to_end_length", "End-to-end length (reducers and caps).", "mm", "H"),
            Output("bend_radius", "Centreline bend radius of a 90° elbow.", "mm", "R"),
        ),
        formulas=("R = A",),
        assumptions=(
            "Dimensions do not depend on schedule; they are the same for all wall thicknesses, except heavy-wall caps.",
            "For a straight tee the run and outlet centre-to-end dimensions are equal up to NPS 24.",
            "Inch dimensions converted at 25.4 mm per inch; the standard's metric table rounds to 1 mm.",
        ),
        limitations=(
            "Reducing tees, reducing elbows, 180° returns, 3D elbows, lap joint stub ends and sizes above NPS 24 "
            "are not included.",
            "Nominal dimensions; manufacturing tolerances are not given.",
        ),
        sources=(B16_9,),
        related=("mechanical/P-101", "mechanical/P-119", "mechanical/P-211", "mechanical/P-312"),
        formula=_formula,
    )
)
