"""mechanical/P-610 — hoop, longitudinal and combined stress in restrained and unrestrained pipelines."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p601_thermal_expansion import ALPHA, INSTALLATION_TEMPERATURE, OPERATING_TEMPERATURE
from .p602_restrained_thermal_stress import ELASTIC_MODULUS
from .p603_pressure_stresses import OUTSIDE_DIAMETER, PRESSURE, WALL, section

CALC_ID = "mechanical/P-610"

RESTRAINTS = ("restrained", "unrestrained")

MECHANICS = Source(
    title="Stresses in a pressurised pipe with and without axial restraint",
    license_status="own_derivation",
    note="Hoop stress σ_h = P·D/(2·t). A fully restrained (buried, anchored) pipe cannot strain axially, so "
    "σ_L = ν·σ_h − E·α·(T_2 − T_1) plus any axial and bending stress. An unrestrained pipe carries the "
    "pressure end load, σ_L = P·D/(4·t), plus axial and bending stress. Combined stress by Tresca and von "
    "Mises for the biaxial state.",
)
PIPELINE_CODES = Source(
    title="ASME B31.4 para. 402 and 403.3, and ASME B31.8 para. 833",
    license_status="method_cited",
    note="Source of the limits commonly applied: hoop stress to the design factor times SMYS; for restrained "
    "pipe, longitudinal and combined stress to 0.9·SMYS; for unrestrained pipe, longitudinal stress to "
    "0.75·SMYS. Quoted from general knowledge of the codes, not read; the limits differ between editions, "
    "services and load cases, so confirm them in the governing code.",
)


def _formula(v, ctx):
    od, t = v["outside_diameter"], v["wall_thickness"]
    sec = section(od, t, CALC_ID)
    smys = v["specified_minimum_yield"]
    hoop = v["pressure"] * od / (2.0 * t)
    axial = v["axial_force"] / sec["metal_area"]
    bending = v["stress_intensification_factor"] * v["bending_moment"] * 1e3 / sec["modulus"]
    restrained = v["restraint"] == "restrained"
    out = {"hoop_stress": hoop, "hoop_ratio": hoop / (v["hoop_design_factor"] * smys), "bending_stress": bending}
    if restrained:
        thermal = (
            -v["elastic_modulus"]
            * 1e3
            * v["mean_expansion_coefficient"]
            * (v["operating_temperature"] - v["installation_temperature"])
        )
        poisson = v["poisson_ratio"] * hoop
        base = poisson + thermal + axial
        out["thermal_stress"] = thermal
        out["poisson_stress"] = poisson
    else:
        base = v["pressure"] * od / (4.0 * t) + axial
    candidates = (base + bending, base - bending)
    long = max(candidates, key=abs)
    limit = v["longitudinal_limit_factor"]
    if limit is None:
        limit = 0.9 if restrained else 0.75
    out["longitudinal_stress"] = long
    out["longitudinal_ratio"] = abs(long) / (limit * smys)
    tresca = max(max(abs(hoop - s), abs(hoop), abs(s)) for s in candidates)
    mises = max(math.sqrt(hoop**2 - hoop * s + s**2) for s in candidates)
    out["combined_stress_tresca"] = tresca
    out["combined_stress_von_mises"] = mises
    out["combined_ratio"] = tresca / (v["combined_limit_factor"] * smys)
    for name, label in (
        ("hoop_ratio", "Hoop stress"),
        ("longitudinal_ratio", "Longitudinal stress"),
        ("combined_ratio", "Combined stress"),
    ):
        if out[name] > 1.0:
            ctx.warn(f"{name}_above_one", f"{label} is {out[name]:.2f} times its limit.")
    if restrained and long < 0.0:
        ctx.warn(
            "net_compression",
            "The restrained pipe is in axial compression; check exposed or shallow sections for upheaval "
            "or lateral buckling.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pipeline hoop, longitudinal and combined stress",
        version="1.0.0",
        summary=(
            "Stresses in a liquid or gas transmission pipeline in the manner of ASME B31.4 and B31.8: hoop "
            "stress, longitudinal stress for fully restrained pipe (Poisson and thermal terms) or unrestrained "
            "pipe (pressure end load), and combined Tresca and von Mises stress, each against a fraction of "
            "SMYS."
        ),
        keywords=(
            "restrained pipeline stress",
            "buried pipeline longitudinal stress",
            "B31.4 402",
            "B31.8 833",
            "combined equivalent stress SMYS",
            "长输管道应力",
            "埋地管道轴向应力",
            "当量应力",
        ),
        inputs=(
            PRESSURE,
            OUTSIDE_DIAMETER,
            WALL,
            Param(
                "restraint",
                "restrained: buried or anchored pipe that cannot move axially. unrestrained: above-ground pipe "
                "free to expand. No default.",
                kind="choice",
                choices=RESTRAINTS,
            ),
            Param(
                "specified_minimum_yield",
                "Specified minimum yield strength of the pipe (API 5L X52 is 359 MPa, X65 448 MPa). No default.",
                unit="MPa",
                symbol="SMYS",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hoop_design_factor",
                "Design factor F on SMYS for hoop stress: 0.72 for liquid pipelines to B31.4; 0.72, 0.60, 0.50 "
                "or 0.40 for B31.8 location classes 1 to 4. No default.",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            ELASTIC_MODULUS,
            ALPHA,
            OPERATING_TEMPERATURE,
            INSTALLATION_TEMPERATURE,
            Param(
                "poisson_ratio",
                "Poisson's ratio of the pipe material.",
                symbol="ν",
                default=0.3,
                default_reason="0.3 is the value the pipeline codes give for steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "axial_force",
                "External axial force on the section, tension positive, other than pressure and thermal effects.",
                unit="N",
                symbol="F_a",
                default=0.0,
                default_reason="no external axial force",
            ),
            Param(
                "bending_moment",
                "Bending moment on the section from spans, settlement or elastic bends.",
                unit="N*m",
                symbol="M",
                default=0.0,
                default_reason="no bending",
                hard_min=0.0,
            ),
            Param(
                "stress_intensification_factor",
                "Stress intensification factor applied to the bending moment.",
                symbol="i",
                default=1.0,
                default_reason="1.0 for straight pipe",
                hard_min=1.0,
            ),
            Param(
                "longitudinal_limit_factor",
                "Limit on longitudinal stress as a fraction of SMYS. Optional: 0.9 is used for restrained and "
                "0.75 for unrestrained pipe when omitted.",
                symbol="k_L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "combined_limit_factor",
                "Limit on combined stress as a fraction of SMYS.",
                symbol="k_c",
                default=0.9,
                default_reason="0.9 is the usual limit for restrained pipe in B31.4 and B31.8",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("hoop_stress", "Hoop stress.", "MPa", "σ_h"),
            Output("hoop_ratio", "Hoop stress divided by F·SMYS.", "", "U_h"),
            Output("longitudinal_stress", "Governing longitudinal stress, tension positive.", "MPa", "σ_L"),
            Output("longitudinal_ratio", "|σ_L| divided by k_L·SMYS.", "", "U_L"),
            Output("combined_stress_tresca", "Combined stress, maximum shear theory.", "MPa", "σ_eq"),
            Output("combined_stress_von_mises", "Combined stress, distortion energy theory.", "MPa", "σ_vM"),
            Output("combined_ratio", "Tresca combined stress divided by k_c·SMYS.", "", "U_c"),
            Output("thermal_stress", "−E·α·ΔT in restrained pipe.", "MPa", "σ_T", intermediate=True),
            Output("poisson_stress", "ν·σ_h in restrained pipe.", "MPa", "σ_ν", intermediate=True),
            Output("bending_stress", "Bending stress amplitude.", "MPa", "σ_b", intermediate=True),
        ),
        formulas=(
            "σ_h = P·D/(2·t)",
            "σ_L = ν·σ_h − E·α·(T_2 − T_1) + F_a/A ± i·M/Z",
            "σ_L = P·D/(4·t) + F_a/A ± i·M/Z",
            "σ_eq = max(|σ_h − σ_L|, |σ_h|, |σ_L|)",
            "σ_vM = √(σ_h² − σ_h·σ_L + σ_L²)",
        ),
        assumptions=(
            "The second formula is for restrained pipe, the third for unrestrained pipe.",
            "Bending acts with either sign; the sign giving the larger longitudinal and combined stress is used.",
            "Thin-wall hoop stress on the outside diameter, as the pipeline codes use; radial stress is neglected.",
        ),
        limitations=(
            "The limits are fractions of SMYS without the temperature derating factor, which applies above "
            "about 120 °C, and without a weld joint factor.",
            "Partly restrained pipe near bends and risers, where soil friction builds up over the virtual "
            "anchor length (mechanical/P-717), lies between the two cases.",
            "Buckling, fatigue, strain-based design, and external loads from soil and traffic "
            "(mechanical/P-713, mechanical/P-714) are not covered.",
            "Code limits vary by edition and load case; confirm the factors used.",
        ),
        sources=(MECHANICS, PIPELINE_CODES),
        related=("mechanical/P-204", "mechanical/P-205", "mechanical/P-602", "mechanical/P-717"),
        formula=_formula,
    )
)
