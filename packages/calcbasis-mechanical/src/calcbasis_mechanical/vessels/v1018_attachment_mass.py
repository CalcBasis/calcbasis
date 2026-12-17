"""mechanical/V-1018 — mass of insulation, cladding, platforms and ladders on a vessel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1018"

GEOMETRY = Source(
    title="Geometry of an insulation layer on a cylinder; unit masses as inputs",
    license_status="public_domain",
    note="Insulation on the shell is the annulus π/4·[(D + 2s)² − D²]·L times the density; on the heads the "
    "surface times the thickness. Cladding is its sheet thickness times the surface outside the insulation. "
    "Platforms and ladders are area or length times a unit mass. The typical unit masses quoted in the input "
    "descriptions are general experience values restated from memory, not taken from a named source; use the "
    "fabricator's figures when they are known.",
)


def _pair(v, first: str, second: str) -> bool:
    """True when both of an optional pair are given; an error when only one is."""
    if (v[first] is None) != (v[second] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {first} and {second} go together.",
            hint="Give both, or neither to leave that item out.",
        )
    return v[first] is not None


def _formula(v, ctx):
    d, s = v["shell_outside_diameter"] / 1e3, v["insulation_thickness"] / 1e3
    length = v["insulated_length"]
    heads = 0.0 if v["head_surface_area"] is None else v["head_surface_area"]
    outer = d + 2.0 * s
    shell_volume = math.pi / 4.0 * (outer * outer - d * d) * length
    insulation = (shell_volume + heads * s) * v["insulation_density"]
    cladding = 0.0
    if _pair(v, "cladding_thickness", "cladding_density"):
        surface = math.pi * outer * length + heads * (outer / d) ** 2
        cladding = surface * v["cladding_thickness"] / 1e3 * v["cladding_density"]
    platforms = v["platform_area"] * v["platform_unit_mass"] if _pair(v, "platform_area", "platform_unit_mass") else 0.0
    ladders = v["ladder_length"] * v["ladder_unit_mass"] if _pair(v, "ladder_length", "ladder_unit_mass") else 0.0
    if s > 0.25 * d:
        ctx.warn(
            "thick_insulation_on_heads",
            "The insulation is thick compared with the diameter; the head insulation, taken as surface times "
            "thickness, is underestimated.",
        )
    return {
        "total_mass": insulation + cladding + platforms + ladders,
        "insulation_mass": insulation,
        "cladding_mass": cladding,
        "platform_mass": platforms,
        "ladder_mass": ladders,
        "insulation_volume": shell_volume + heads * s,
    }


def _positive(name: str, text: str, unit: str, symbol: str, required: bool = True, **more) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, required=required, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Mass of insulation, cladding, platforms and ladders",
        version="1.0.0",
        summary=(
            "Mass of the insulation and its cladding on the shell and heads of a vessel, and of platforms and "
            "ladders from their size and unit mass, for the weight summary of the vessel."
        ),
        keywords=(
            "insulation mass",
            "insulation weight",
            "cladding weight",
            "platform weight",
            "ladder weight",
            "attachment weight",
            "保温质量",
            "保温层重量",
            "平台梯子重量",
            "附件质量",
            "外保护层",
        ),
        inputs=(
            _positive("shell_outside_diameter", "Outside diameter of the shell.", "mm", "D"),
            _positive("insulated_length", "Length of shell insulated, tangent to tangent.", "m", "L"),
            _positive("insulation_thickness", "Thickness of the insulation.", "mm", "s"),
            _positive(
                "insulation_density",
                "Installed density of the insulation (mineral wool about 80 to 150 kg/m³, calcium silicate about "
                "240, cellular glass about 120). No default.",
                "kg/m**3",
                "ρ_i",
                soft_min=20.0,
                soft_max=400.0,
                range_reason="insulation materials lie between about 30 and 300 kg/m³; check the unit.",
            ),
            _positive(
                "head_surface_area",
                "Outside surface of the insulated heads together (optional; from mechanical/V-1011).",
                "m**2",
                "A_h",
                False,
            ),
            _positive("cladding_thickness", "Thickness of the cladding sheet (optional).", "mm", "s_c", False),
            _positive(
                "cladding_density",
                "Density of the cladding (aluminium about 2700, steel 7850 kg/m³); needed with the thickness.",
                "kg/m**3",
                "ρ_c",
                False,
            ),
            _positive("platform_area", "Plan area of the platforms (optional).", "m**2", "A_p", False),
            _positive(
                "platform_unit_mass",
                "Mass of platform per plan area with grating, framing and handrail (commonly about 150 to 250 "
                "kg/m²); needed with the area.",
                "kg/m**2",
                "m_p",
                False,
            ),
            _positive("ladder_length", "Length of the ladders (optional).", "m", "L_l", False),
            _positive(
                "ladder_unit_mass",
                "Mass of ladder per length (about 15 to 20 kg/m plain, 35 to 45 kg/m caged); needed with the length.",
                "kg/m",
                "m_l",
                False,
            ),
        ),
        outputs=(
            Output("total_mass", "Mass of the items given.", "kg", "m"),
            Output("insulation_mass", "Mass of the insulation.", "kg", "m_i"),
            Output("cladding_mass", "Mass of the cladding.", "kg", "m_c"),
            Output("platform_mass", "Mass of the platforms.", "kg", "m_pl"),
            Output("ladder_mass", "Mass of the ladders.", "kg", "m_la"),
            Output("insulation_volume", "Volume of the insulation.", "m**3", "V_i", intermediate=True),
        ),
        formulas=(
            "m_i = ρ_i·{π/4·[(D + 2·s)² − D²]·L + A_h·s}",
            "m_c = ρ_c·s_c·[π·(D + 2·s)·L + A_h·((D + 2·s)/D)²]",
            "m_pl = A_p·m_p, m_la = L_l·m_l",
        ),
        assumptions=(
            "Insulation of uniform thickness; on the heads its volume is surface times thickness, and the "
            "cladding surface of the heads is scaled with the square of the diameter ratio.",
        ),
        limitations=(
            "No support rings, pins, bands, sealant or laps; add about 10 % to the cladding for laps and "
            "fixings when it matters.",
            "Internals, piping and the vessel itself are separate items of the weight summary "
            "(mechanical/V-1017, V-1015).",
        ),
        sources=(GEOMETRY,),
        related=("mechanical/V-1017", "mechanical/V-1015", "mechanical/V-1011", "mechanical/V-6502"),
        formula=_formula,
    )
)
