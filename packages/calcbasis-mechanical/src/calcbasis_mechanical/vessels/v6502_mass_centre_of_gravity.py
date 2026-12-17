"""mechanical/V-6502 — total mass and centre of gravity of a vessel from a list of parts."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6502"
G = 9.80665

STATICS = Source(
    title="Centre of gravity of a system of masses (statics)",
    license_status="public_domain",
    note="Total mass Σm_i, centre of gravity at Σm_i·z_i/Σm_i along the axis and Σm_i·e_i/Σm_i off the axis. "
    "A mass off the centre line gives the moment m·g·e on the support, which adds to wind or earthquake "
    "moments in the plane of the offset.",
)


def _formula(v, ctx):
    rows = v["parts"]
    total = sum(row["mass"] for row in rows)
    if total <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the total mass is zero.",
            hint="Give the mass of at least one part.",
        )
    height = sum(row["mass"] * row["elevation"] for row in rows) / total
    offset = sum(row["mass"] * row["offset"] for row in rows) / total
    out = {
        "total_mass": total,
        "weight": total * G / 1e3,
        "centre_of_gravity_elevation": height,
        "centre_of_gravity_offset": offset,
        "eccentric_moment": total * G * offset / 1e6,
        "first_moment_about_base": total * G * height / 1e6,
    }
    if any(row["offset"] != 0.0 for row in rows) and offset == 0.0:
        ctx.warn("offsets_cancel", "The offsets of the parts cancel: the centre of gravity is on the centre line.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vessel mass summary and centre of gravity",
        version="1.0.0",
        summary=(
            "Total mass, weight and centre of gravity of a vessel or column from a list of parts with their "
            "masses, elevations and offsets from the centre line, and the moment on the support from the "
            "eccentric masses."
        ),
        keywords=(
            "centre of gravity",
            "center of gravity",
            "mass summary",
            "weight summary",
            "eccentric load",
            "erection weight",
            "operating weight",
            "重心",
            "质量汇总",
            "分段质量",
            "重量统计",
            "偏心载荷",
        ),
        inputs=(
            Param(
                "parts",
                "Parts of the vessel for one load case (empty, operating or test): shell courses, heads, "
                "skirt, internals, contents, insulation, platforms, piping.",
                kind="table",
                fields=(
                    Param("mass", "Mass of the part.", unit="kg", hard_min=0.0),
                    Param(
                        "elevation",
                        "Height of the part's centre of gravity above the reference level (base of the skirt, "
                        "or one tangent line of a horizontal vessel).",
                        unit="mm",
                        hard_min=-1e6,
                        hard_max=1e6,
                    ),
                    Param(
                        "offset",
                        "Horizontal distance of the part's centre of gravity from the vessel centre line in "
                        "the plane considered; 0 for parts on the axis, negative on the other side.",
                        unit="mm",
                        hard_min=-1e5,
                        hard_max=1e5,
                    ),
                ),
                min_rows=1,
                max_rows=60,
            ),
        ),
        outputs=(
            Output("total_mass", "Total mass.", "kg", "m"),
            Output("weight", "Total weight.", "kN", "W"),
            Output("centre_of_gravity_elevation", "Elevation of the centre of gravity.", "mm", "z_G"),
            Output("centre_of_gravity_offset", "Offset of the centre of gravity from the centre line.", "mm", "e_G"),
            Output("eccentric_moment", "Moment on the support from the offset, W·e_G.", "kN*m", "M_e"),
            Output(
                "first_moment_about_base",
                "W·z_G, for seismic and lifting calculations.",
                "kN*m",
                "W·z_G",
                intermediate=True,
            ),
        ),
        formulas=(
            "m = Σm_i;  W = m·g",
            "z_G = Σm_i·z_i/m;  e_G = Σm_i·e_i/m",
            "M_e = W·e_G",
        ),
        assumptions=("Each part is a point mass at its own centre of gravity; offsets in one vertical plane.",),
        limitations=(
            "The masses themselves come from other calculations (mechanical/V-1015 for shells and heads) or "
            "from vendor data; nothing is estimated here.",
            "For offsets in two planes run the calculation once per plane.",
        ),
        sources=(STATICS,),
        related=("mechanical/V-1015", "mechanical/V-6305", "mechanical/V-6201"),
        formula=_formula,
    )
)
