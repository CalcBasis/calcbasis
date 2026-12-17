"""mechanical/V-8314 — characteristics of a heat exchanger tube from its diameter and wall or BWG gauge."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9102_tube_side_coefficient import TUBE_OD

CALC_ID = "mechanical/V-8314"

# Birmingham wire gauge: wall thickness in inches.
BWG = {
    "7": 0.180,
    "8": 0.165,
    "9": 0.148,
    "10": 0.134,
    "11": 0.120,
    "12": 0.109,
    "13": 0.095,
    "14": 0.083,
    "15": 0.072,
    "16": 0.065,
    "17": 0.058,
    "18": 0.049,
    "19": 0.042,
    "20": 0.035,
    "22": 0.028,
    "24": 0.022,
}

GAUGE = Source(
    title="Birmingham wire gauge (BWG) thicknesses used for heat exchanger tubes; tube characteristics as "
    "tabulated in TEMA Standards, section 9, table D-7",
    license_status="facts_restated",
    note="The gauge thicknesses (7 BWG = 0.180 in to 24 BWG = 0.022 in) were read on 2026-12-17 in the public "
    "BWG table of The Engineering ToolBox. Everything else is geometry of a round tube: bore, flow area, "
    "outside and inside surface per length, metal area, mass per length for the density given, second moment "
    "of area and radius of gyration. The TEMA table was not read; its values for carbon steel correspond to "
    "a density of about 7850 kg/m³ (from memory).",
    url="https://www.engineeringtoolbox.com/BWG-wire-gage-d_508.html",
)


def _formula(v, ctx):
    d_o = v["tube_outside_diameter"]
    wall, gauge = v["wall_thickness"], v["bwg_gauge"]
    if (wall is None) == (gauge is None):
        raise CalcError(
            "missing_input" if wall is None else "invalid_value",
            f"{CALC_ID}: give either wall_thickness or bwg_gauge.",
            hint="bwg_gauge is the Birmingham wire gauge number, for example 16 for 0.065 in (1.651 mm).",
        )
    if wall is None:
        wall = BWG[gauge] * 25.4
    d_i = d_o - 2.0 * wall
    if d_i <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a wall of {wall:g} mm leaves no bore in a tube of {d_o:g} mm.",
            hint="wall_thickness is one wall, not twice the wall.",
        )
    metal = math.pi / 4.0 * (d_o * d_o - d_i * d_i)
    inertia = math.pi / 64.0 * (d_o**4 - d_i**4)
    out = {
        "inside_diameter": d_i,
        "flow_area": math.pi / 4.0 * d_i * d_i,
        "outside_surface_per_length": math.pi * d_o / 1e3,
        "inside_surface_per_length": math.pi * d_i / 1e3,
        "metal_area": metal,
        "moment_of_inertia": inertia,
        "radius_of_gyration": math.sqrt(inertia / metal),
        "diameter_ratio": d_o / d_i,
        "wall_thickness_used": wall,
    }
    if v["metal_density"] is not None:
        out["mass_per_length"] = metal * 1e-6 * v["metal_density"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat exchanger tube characteristics (bore, areas, surface, mass, moment of inertia)",
        version="1.0.0",
        summary=(
            "Characteristics of a plain heat exchanger tube from its outside diameter and its wall thickness "
            "or BWG gauge: bore, flow area, outside and inside surface per metre, metal area, mass per metre, "
            "second moment of area and radius of gyration."
        ),
        keywords=(
            "tube data",
            "tube characteristics",
            "BWG",
            "Birmingham wire gauge",
            "tube flow area",
            "tube surface per metre",
            "tube weight per metre",
            "换热管特性",
            "换热管规格",
            "管子截面积",
            "每米换热面积",
            "换热管重量",
        ),
        inputs=(
            TUBE_OD,
            Param(
                "wall_thickness",
                "Wall thickness of the tube (give this or bwg_gauge).",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bwg_gauge",
                "Birmingham wire gauge of the wall, 7 (thick) to 24 (thin) (give this or wall_thickness).",
                kind="choice",
                choices=tuple(BWG),
                required=False,
            ),
            Param(
                "metal_density",
                "Density of the tube material (optional; gives the mass per metre). Carbon steel about 7850, "
                "austenitic stainless steel 7900 to 8000, copper alloys 8400 to 8900, titanium 4500 kg/m³.",
                unit="kg/m**3",
                symbol="ρ_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("inside_diameter", "Bore of the tube.", "mm", "d_i"),
            Output("flow_area", "Cross section of the bore.", "mm**2", "A_i"),
            Output("outside_surface_per_length", "Outside surface per metre of tube.", "m**2/m", "a_o"),
            Output("inside_surface_per_length", "Inside surface per metre of tube.", "m**2/m", "a_i"),
            Output("metal_area", "Cross section of the tube wall.", "mm**2", "A_m"),
            Output("mass_per_length", "Mass of the empty tube per metre.", "kg/m", "m'"),
            Output("moment_of_inertia", "Second moment of area of the tube section.", "mm**4", "I"),
            Output("radius_of_gyration", "√(I/A_m).", "mm", "r"),
            Output("diameter_ratio", "Outside over inside diameter.", "1", "d_o/d_i", intermediate=True),
            Output("wall_thickness_used", "Wall thickness used.", "mm", "s", intermediate=True),
        ),
        formulas=(
            "d_i = d_o − 2·s, A_i = π·d_i²/4, A_m = π·(d_o² − d_i²)/4",
            "a_o = π·d_o, a_i = π·d_i, m' = ρ_m·A_m",
            "I = π·(d_o⁴ − d_i⁴)/64, r = √(I/A_m)",
        ),
        assumptions=("Plain round tube with the nominal wall; tolerances on diameter and wall are not applied.",),
        limitations=(
            "Minimum-wall tubes have a larger average wall than the nominal value used here.",
            "No finned, corrugated or bimetallic tubes (mechanical/V-8504 for fins).",
        ),
        sources=(GAUGE,),
        related=("mechanical/V-9101", "mechanical/V-8112", "mechanical/V-8401", "mechanical/V-8504"),
        formula=_formula,
    )
)
