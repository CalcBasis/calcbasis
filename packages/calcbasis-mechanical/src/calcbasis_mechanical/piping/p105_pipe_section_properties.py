"""mechanical/P-105 — section properties and mass per length of a round pipe."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-105"
G = 9.80665  # m/s², standard gravity

GEOMETRY = Source(
    title="Section properties of a circular annulus (elementary geometry and beam theory)",
    license_status="public_domain",
    note="I = π(D⁴ − d⁴)/64, Z = 2I/D, r = √(I/A). Found in any strength of materials text.",
)


def section(od: float, wall: float) -> dict[str, float]:
    """Section properties of a pipe from outside diameter and wall thickness, lengths in mm."""
    bore = od - 2.0 * wall
    metal = math.pi / 4.0 * (od**2 - bore**2)
    inertia = math.pi / 64.0 * (od**4 - bore**4)
    return {
        "inside_diameter": bore,
        "flow_area": math.pi / 4.0 * bore**2,
        "metal_area": metal,
        "moment_of_inertia": inertia,
        "section_modulus": 2.0 * inertia / od,
        "radius_of_gyration": math.sqrt(inertia / metal),
        "polar_moment_of_inertia": 2.0 * inertia,
    }


def _formula(v, ctx):
    od, wall = v["outside_diameter"], v["wall_thickness"]
    if 2.0 * wall >= od:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: twice the wall thickness ({2.0 * wall:g} mm) is not "
            f"smaller than the outside diameter ({od:g} mm), so there is no bore. No result is returned.",
            hint="Check that wall_thickness is the wall, not the diameter, and that both use the right unit.",
        )
    out = section(od, wall)
    pipe = out["metal_area"] * v["pipe_density"] * 1.0e-6  # mm² · kg/m³ → kg/m
    total = pipe
    out["pipe_mass_per_length"] = pipe
    if v["fluid_density"] is not None:
        contents = out["flow_area"] * v["fluid_density"] * 1.0e-6
        out["contents_mass_per_length"] = contents
        total += contents
    ins_t, ins_rho = v["insulation_thickness"], v["insulation_density"]
    if (ins_t is None) != (ins_rho is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: insulation_thickness and insulation_density must be given together.",
            hint="Give both, for example 50 mm and 120 kg/m**3, or neither.",
        )
    outer = od
    if ins_t is not None:
        outer = od + 2.0 * ins_t
        insulation = math.pi / 4.0 * (outer**2 - od**2) * ins_rho * 1.0e-6
        out["insulation_mass_per_length"] = insulation
        total += insulation
    out["total_mass_per_length"] = total
    out["weight_per_length"] = total * G
    out["volume_per_length"] = out["flow_area"] * 1.0e-3  # mm² → litres per metre
    out["outside_surface_per_length"] = math.pi * outer * 1.0e-3  # m² per metre
    if od / wall > 100.0:
        ctx.warn(
            "thin_wall",
            f"D/t = {od / wall:.0f} is above 100. The beam section properties hold, but such a pipe ovalises and "
            "buckles locally before the beam stress governs.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pipe section properties and mass per length",
        version="1.0.0",
        summary=(
            "Section properties of a round pipe from its outside diameter and wall thickness: bore, flow area, "
            "metal area, moment of inertia, section modulus and radius of gyration, with the mass per unit "
            "length of the pipe, of its contents and of its insulation, and the total weight per length used "
            "for spans and support loads. Dimensions for a nominal size come from mechanical/P-101 or P-102."
        ),
        keywords=(
            "pipe section modulus",
            "pipe moment of inertia",
            "pipe weight per metre",
            "water filled pipe weight",
            "metal area",
            "flow area",
            "radius of gyration",
            "insulated pipe weight",
            "管子截面模量",
            "惯性矩",
            "管道单重",
            "充水重量",
            "流通面积",
        ),
        inputs=(
            Param(
                "outside_diameter",
                "Outside diameter of the pipe.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Wall thickness. Use the nominal wall for weight and stiffness; subtract "
                "corrosion and mill tolerance yourself where a check asks for the reduced section.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pipe_density",
                "Density of the pipe material.",
                unit="kg/m**3",
                symbol="ρ_p",
                default=7850.0,
                default_reason="carbon steel, the density behind the mass formula of ASME B36.10M; give about "
                "8000 kg/m³ for austenitic stainless steel.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fluid_density",
                "Density of the contents. Optional: if given, the contents are added to the "
                "total mass (use 1000 kg/m**3 for a water-filled or hydrotest condition).",
                unit="kg/m**3",
                symbol="ρ_f",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "insulation_thickness",
                "Thickness of insulation on the pipe. Optional, with insulation_density.",
                unit="mm",
                symbol="t_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "insulation_density",
                "Bulk density of the insulation, including an allowance for cladding if "
                "wanted. Optional, with insulation_thickness.",
                unit="kg/m**3",
                symbol="ρ_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=10.0,
                soft_max=400.0,
                range_reason="common pipe insulation lies between about 10 kg/m³ (foams) and 300 kg/m³ "
                "(calcium silicate).",
            ),
        ),
        outputs=(
            Output("inside_diameter", "Bore, D − 2t.", "mm", "d"),
            Output("flow_area", "Cross-sectional area of the bore.", "mm**2", "A_f"),
            Output("metal_area", "Cross-sectional area of the pipe wall.", "mm**2", "A_m"),
            Output("moment_of_inertia", "Second moment of area about a diameter.", "mm**4", "I"),
            Output("section_modulus", "Elastic section modulus, 2I/D.", "mm**3", "Z"),
            Output("radius_of_gyration", "√(I/A_m).", "mm", "r"),
            Output("total_mass_per_length", "Pipe plus contents plus insulation, as far as given.", "kg/m", "m"),
            Output("weight_per_length", "Total mass per length times standard gravity.", "N/m", "w"),
            Output("pipe_mass_per_length", "Mass of the bare pipe per length.", "kg/m", intermediate=True),
            Output(
                "contents_mass_per_length",
                "Mass of the contents per length (when fluid_density is given).",
                "kg/m",
                intermediate=True,
            ),
            Output(
                "insulation_mass_per_length",
                "Mass of the insulation per length (when insulation is given).",
                "kg/m",
                intermediate=True,
            ),
            Output("polar_moment_of_inertia", "Polar second moment of area, 2I.", "mm**4", intermediate=True),
            Output("volume_per_length", "Internal volume per length.", "L/m", intermediate=True),
            Output(
                "outside_surface_per_length",
                "Outside surface per length, over the insulation if given.",
                "m**2/m",
                intermediate=True,
            ),
        ),
        formulas=(
            "d = D − 2·t",
            "A_f = π·d²/4",
            "A_m = π·(D² − d²)/4",
            "I = π·(D⁴ − d⁴)/64",
            "Z = 2·I/D",
            "r = √(I/A_m)",
            "m = ρ_p·A_m + ρ_f·A_f + ρ_i·π·((D + 2·t_i)² − D²)/4",
            "w = m·g",
        ),
        assumptions=(
            "Concentric round pipe of uniform wall.",
            "Standard gravity 9.80665 m/s².",
        ),
        limitations=(
            "No allowance for flanges, valves, fittings, weld metal, cladding or lining unless included in the "
            "densities.",
            "Section properties are elastic and for the gross wall; corrosion allowance and mill tolerance are "
            "not subtracted.",
        ),
        sources=(GEOMETRY,),
        related=("mechanical/P-101", "mechanical/P-102"),
        formula=_formula,
    )
)
