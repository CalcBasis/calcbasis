"""mechanical/V-6304 — wind force and moment of a vertical vessel summed over its sections."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6304"

THEORY = Source(
    title="Wind shear and overturning moment of a tower summed over height sections (statics), as set out in "
    "the vessel design texts (Moss, Pressure Vessel Design Manual; Bednar) and in NB/T 47041",
    license_status="public_domain",
    note="The tower is cut into sections; each has a design wind pressure (with the height, gust and shape "
    "factors of the wind code already applied) and an effective diameter that includes insulation and an "
    "allowance for ladders, platforms and piping. The force on a section is pressure × effective diameter × "
    "height and acts at its mid-height; shear and moment at any level are the sums over the sections above. "
    "This is statics; the wind pressures come from the wind code (ASCE 7, EN 1991-1-4, GB 50009) and "
    "the effective diameters from the designer. The texts were not read.",
)


def _formula(v, ctx):
    level = 0.0 if v["elevation"] is None else v["elevation"]
    base = 0.0
    shear = moment = total_shear = total_moment = 0.0
    lines = []
    for i, row in enumerate(v["sections"], start=1):
        height, diameter, pressure = row["height"], row["effective_diameter"] / 1e3, row["wind_pressure"]
        top = base + height
        force = pressure * diameter * height  # N
        total_shear += force
        total_moment += force * (base + height / 2.0)
        if top > level:
            low = max(base, level)
            part = pressure * diameter * (top - low)
            shear += part
            moment += part * ((top + low) / 2.0 - level)
        lines.append(f"section {i} ({base:g} to {top:g} m): {force / 1e3:.4g} kN")
        base = top
    if level >= base:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the elevation of {level:g} m is not below the top of the vessel at {base:g} m.",
            hint="elevation is the level above the base at which shear and moment are wanted.",
        )
    if len(lines) > 1:
        ctx.warn("section_forces", "Wind force on each section: " + "; ".join(lines) + ".")
    return {
        "moment": moment / 1e3,
        "shear": shear / 1e3,
        "base_moment": total_moment / 1e3,
        "base_shear": total_shear / 1e3,
        "total_height": base,
        "force_height": total_moment / total_shear if total_shear > 0.0 else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind force and overturning moment of a vertical vessel by sections",
        version="1.0.0",
        summary=(
            "Wind force on each height section of a tower or vertical vessel from its design wind pressure "
            "and effective diameter (with insulation, ladders, platforms and piping), summed to the shear and "
            "overturning moment at the base or at any elevation."
        ),
        keywords=(
            "wind load tower",
            "wind moment",
            "wind shear",
            "overturning moment",
            "effective diameter",
            "column wind load",
            "塔器风载荷",
            "风弯矩",
            "逐段风力",
            "当量直径",
            "风载",
        ),
        inputs=(
            Param(
                "sections",
                "Height sections listed from the base upwards.",
                kind="table",
                fields=(
                    Param("height", "Height of the section.", unit="m", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "effective_diameter",
                        "Width exposed to the wind: outside diameter with insulation, plus the allowance for "
                        "ladders, platforms and piping.",
                        unit="mm",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "wind_pressure",
                        "Design wind pressure on the projected area of the section, with the height, gust and "
                        "shape (force) coefficients of the wind code applied.",
                        unit="Pa",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "elevation",
                "Level above the base at which shear and moment are wanted (optional; the base without it).",
                unit="m",
                symbol="z",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("moment", "Wind moment at the elevation asked for.", "kN*m", "M"),
            Output("shear", "Wind shear at the elevation asked for.", "kN", "V"),
            Output("base_moment", "Wind moment at the base.", "kN*m", "M_0"),
            Output("base_shear", "Total wind force.", "kN", "V_0"),
            Output("total_height", "Height of all sections.", "m", "H", intermediate=True),
            Output("force_height", "Height of the resultant wind force above the base.", "m", "z_F", intermediate=True),
        ),
        formulas=(
            "F_i = p_i·D_e,i·h_i, acting at the mid-height of section i",
            "V(z) = Σ F_i, M(z) = Σ F_i·(z_i − z)   (sections, or parts of sections, above z)",
        ),
        assumptions=(
            "The wind pressure is uniform over each section; choose the sections so that it changes little within one.",
            "Static wind load in one direction; the pressures already hold every factor of the wind code.",
        ),
        limitations=(
            "No wind code is applied here and no dynamic response: gust factors for flexible towers and "
            "vortex shedding need the natural period (mechanical/V-6305).",
            "Eccentric loads, piping forces and earthquake are separate load cases to combine by the code.",
        ),
        sources=(THEORY,),
        related=("mechanical/V-6305", "mechanical/V-6101", "mechanical/V-6104"),
        formula=_formula,
    )
)
