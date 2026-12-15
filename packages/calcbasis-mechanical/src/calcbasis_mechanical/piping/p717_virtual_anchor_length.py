"""mechanical/P-717 — soil friction on a buried pipe and the virtual anchor length."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p601_thermal_expansion import ALPHA, INSTALLATION_TEMPERATURE, OPERATING_TEMPERATURE
from .p713_buried_pipe_soil_load import COVER_DEPTH

CALC_ID = "mechanical/P-717"

PENG = Source(
    title="Peng, L. C., 'Stress Analysis Methods for Underground Pipe Lines', Pipe Line Industry, April and May 1978",
    license_status="method_cited",
    note="Axial soil friction per unit length f = μ·(2·γ·D·H + w_p): soil pressure γ·H on the top and bottom of "
    "the pipe plus the pipe weight on the bottom. Quoted from memory; the article and ASME B31.1 "
    "Nonmandatory Appendix VII, which treats the same problem, were not consulted.",
)
EQUILIBRIUM = Source(
    title="Force needed to hold a pipe end fully restrained, and the length of friction that supplies it",
    license_status="own_derivation",
    note="A fully restrained pipe has axial stress ν·σ_h − E·α·ΔT; a free capped end has σ_h/2. The difference "
    "times the metal area is F = A·(E·α·ΔT + (0.5 − ν)·σ_h). Friction builds this force up over L = F/f, and "
    "with the force varying linearly the free end moves δ = F·L/(2·A·E). σ_h is taken as p·D/(2t).",
)


def _formula(v, ctx):
    d = v["outside_diameter"] * 1e-3
    t = v["wall_thickness"] * 1e-3
    if 2.0 * t >= d:
        raise CalcError(
            "invalid_value",
            "The wall thickness must be less than half the outside diameter.",
            hint="Check the units of wall_thickness and outside_diameter.",
        )
    area = math.pi * (d - t) * t
    e = v["elastic_modulus"] * 1e9
    dt = v["operating_temperature"] - v["installation_temperature"]
    hoop = v["pressure"] * 1e3 * d / (2.0 * t)
    force = area * (e * v["mean_expansion_coefficient"] * dt + (0.5 - v["poisson_ratio"]) * hoop)
    friction = v["friction_coefficient"] * (2.0 * v["soil_unit_weight"] * 1e3 * d * v["cover_depth"] + v["pipe_weight"])
    if force < 0.0:
        ctx.warn(
            "pipe_contracts",
            "The line runs colder than it was installed and the end pulls in: the force is tensile. Lengths and "
            "movement are given as magnitudes.",
        )
    length = abs(force) / friction
    return {
        "friction_force": friction / 1e3,
        "restraint_force": force / 1e3,
        "virtual_anchor_length": length,
        "end_movement": abs(force) * length / (2.0 * area * e) * 1e3,
        "hoop_stress": hoop / 1e6,
        "metal_area": area * 1e6,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Buried pipe soil friction and virtual anchor length",
        version="1.0.0",
        summary=(
            "Axial soil friction on a buried pipe, f = μ·(2·γ·D·H + w_p), the force that fully restrains the "
            "line against temperature and pressure, F = A·(E·α·ΔT + (0.5 − ν)·σ_h), the length of pipe over "
            "which friction builds that force (virtual anchor length) and the movement of the free end."
        ),
        keywords=(
            "virtual anchor length",
            "buried pipe soil friction",
            "underground pipeline expansion",
            "restrained pipeline end movement",
            "active length buried pipe",
            "埋地管虚拟固定点",
            "土壤摩擦力",
            "埋地管道热伸长",
        ),
        inputs=(
            Param(
                "outside_diameter",
                "Outside diameter of the pipe (over the coating for the friction surface, if it differs little).",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wall_thickness", "Wall thickness.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "elastic_modulus",
                "Young's modulus of the pipe material, about 200 to 207 GPa for carbon steel. No default.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ALPHA,
            OPERATING_TEMPERATURE,
            INSTALLATION_TEMPERATURE,
            Param(
                "pressure",
                "Internal gauge pressure.",
                unit="kPa",
                symbol="p",
                hard_min=0.0,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the pipe material.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            COVER_DEPTH,
            Param(
                "soil_unit_weight",
                "Unit weight of the backfill. No default.",
                unit="kN/m**3",
                symbol="γ",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=14.0,
                soft_max=23.0,
                range_reason="compacted mineral backfill lies between about 16 and 22 kN/m³.",
            ),
            Param(
                "pipe_weight",
                "Weight of the pipe with its contents per unit length (mechanical/P-105).",
                unit="N/m",
                symbol="w_p",
                hard_min=0.0,
            ),
            Param(
                "friction_coefficient",
                "Coefficient of friction between the pipe coating and the soil. It depends on coating and "
                "soil: roughly 0.3 for clay or smooth coatings up to 0.5 for sand and 0.6 or more for rough "
                "coatings in gravel. Take it from the geotechnical report. No default.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("virtual_anchor_length", "Length from the free end to the fully restrained pipe.", "m", "L_a"),
            Output("end_movement", "Axial movement of the free end.", "mm", "δ"),
            Output("restraint_force", "Axial force in the fully restrained pipe relative to a free end.", "kN", "F"),
            Output("friction_force", "Axial soil friction per unit length.", "kN/m", "f"),
            Output("hoop_stress", "Hoop stress p·D/(2t).", "MPa", "σ_h", intermediate=True),
            Output("metal_area", "Cross-section of the pipe wall.", "mm**2", "A", intermediate=True),
        ),
        formulas=(
            "f = μ·(2·γ·D·H + w_p)",
            "F = A·(E·α·ΔT + (0.5 − ν)·σ_h),   σ_h = p·D/(2t)",
            "L_a = F/f",
            "δ = F·L_a/(2·A·E)",
        ),
        assumptions=(
            "The pipe is straight, and friction is fully mobilised and uniform along the moving length.",
            "The end is free to move (it joins an above-ground section or a flexible bend) and carries the "
            "pressure end load.",
            "The soil above and below presses on the pipe with γ·H; side pressure and adhesion are ignored.",
        ),
        limitations=(
            "Any resistance at the end (a bend bearing on the soil, an above-ground anchor) shortens the "
            "length and the movement; bends need a beam-on-elastic-foundation analysis.",
            "Friction coefficients are uncertain by a factor of two; check the movement with a low value and "
            "the anchor force with a high one.",
            "If the line between two free ends is shorter than twice the virtual anchor length, no part is "
            "fully restrained and the movement is smaller than given here.",
        ),
        sources=(PENG, EQUILIBRIUM),
        related=("mechanical/P-601", "mechanical/P-602", "mechanical/P-603", "mechanical/P-713"),
        formula=_formula,
    )
)
