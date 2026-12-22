"""mechanical/F-5011 — distance between the clamps of a hydraulic tube."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

STAUFF_SPACING = Source(
    title="Clamp spacing",
    publisher="STAUFF UK",
    license_status="method_cited",
    url="https://stauff.co.uk/en/landing-page/clamp-spacing",
    note="Read for the advised distances as a comparison: 1.0 m for tubes up to 12.7 mm, 1.2 m up to 22 mm, 1.5 m up to "
    "32 mm, 2.0 m up to 38 mm and 2.7 m up to 57 mm, and for the advice to set clamps next to bends, fittings and valves.",
)
BEAM = Source(
    title="CalcBasis derivation: Euler-Bernoulli beam hinged at both clamps",
    license_status="own_derivation",
    note="A tube that runs on over equal spans vibrates in its lowest mode as if each span were hinged. No empirical "
    "coefficient is involved.",
)
GRAVITY = 9.80665

CALC_ID = "mechanical/F-5011"


def _formula(v, ctx):
    outer, inner = v["outside_diameter"], v["outside_diameter"] - 2.0 * v["wall_thickness"]
    if inner <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the walls fill the whole tube. No result is returned.",
            hint="Check the wall thickness.",
        )
    if v["spacing"] is None and v["wanted_frequency"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give the distance between the clamps, the lowest natural frequency you want, or both.",
            hint="wanted_frequency returns the largest distance; spacing returns the natural frequency.",
        )
    second = math.pi * (outer**4 - inner**4) / 64.0  # mm⁴
    mass = math.pi / 4.0 * ((outer**2 - inner**2) * v["tube_density"] + inner**2 * v["density"]) / 1e6  # kg/m
    mass += v["added_mass"]
    stiffness = v["elastic_modulus"] * second / 1e3  # GPa·mm⁴ to N·m²
    out = {"mass_per_length": mass}
    spans = []
    if v["wanted_frequency"] is not None:
        by_frequency = math.sqrt(math.pi / (2.0 * v["wanted_frequency"]) * math.sqrt(stiffness / mass))
        out["largest_spacing"] = by_frequency
        spans.append(by_frequency)
    if v["spacing"] is not None:
        spans.append(v["spacing"])
    span = spans[-1]
    load = mass * GRAVITY
    out["natural_frequency"] = math.pi / (2.0 * span**2) * math.sqrt(stiffness / mass)
    out["sag"] = 5.0 * load * span**4 / (384.0 * stiffness) * 1000.0
    out["bending_stress"] = load * span**2 / 8.0 * 1000.0 * outer / 2.0 / second
    if v["wanted_frequency"] is not None and out["natural_frequency"] < v["wanted_frequency"] * (1.0 - 1e-9):
        ctx.warn(
            "spacing_too_large", "The clamps are too far apart: the tube can swing at a frequency below the wanted one."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Clamp spacing of a hydraulic tube against vibration",
        version="1.0.0",
        summary=(
            "Largest distance between the clamps of a straight hydraulic tube that keeps its lowest natural "
            "frequency above the frequency of the pump or the machine, or the frequency, sag and bending stress "
            "for a given distance, with the tube full of oil."
        ),
        keywords=(
            "tube clamp spacing",
            "pipe clamp distance hydraulic",
            "tube swings between clamps",
            "tube vibration clamp",
            "hydraulic line support distance",
            "管夹间距",
            "液压硬管 支撑间距",
            "油管 振动 管夹",
            "钢管 固有频率",
            "管夹 距离",
        ),
        inputs=(
            positive("outside_diameter", "Outside diameter of the tube.", "mm", "D"),
            positive("wall_thickness", "Wall thickness of the tube.", "mm", "s"),
            positive("spacing", "Distance between two clamps.", "m", "L", required=False),
            positive(
                "wanted_frequency",
                "Lowest natural frequency you want: above the frequency that shakes the tube, for "
                "example shaft speed times the number of pistons.",
                "Hz",
                "f_w",
                required=False,
            ),
            positive(
                "density",
                "Density of the oil in the tube.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
            positive(
                "tube_density",
                "Density of the tube.",
                "kg/m**3",
                "ρ_t",
                required=False,
                default=7850.0,
                default_reason="steel",
            ),
            positive(
                "elastic_modulus",
                "Modulus of elasticity of the tube.",
                "GPa",
                "E",
                required=False,
                default=210.0,
                default_reason="steel",
                soft_min=50.0,
                soft_max=250.0,
                range_reason="steel 210 GPa, aluminium 70 GPa",
            ),
            Param(
                "added_mass",
                "Mass of insulation or cables on the tube.",
                unit="kg/m",
                symbol="m_x",
                required=False,
                default=0.0,
                default_reason="bare tube",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("largest_spacing", "Largest distance between the clamps for the wanted frequency.", "m", "L_max"),
            Output("natural_frequency", "Lowest natural frequency at the distance used.", "Hz", "f_1"),
            Output("mass_per_length", "Mass of tube and oil per metre.", "kg/m", "m"),
            Output("sag", "Sag in the middle under the own weight.", "mm", "y"),
            Output("bending_stress", "Bending stress from the own weight.", "MPa", "σ_b"),
        ),
        formulas=(
            "I = π·(D⁴ − d⁴)/64, d = D − 2·s",
            "m = π/4·[(D² − d²)·ρ_t + d²·ρ] + m_x",
            "f_1 = π/(2·L²)·√(E·I/m)",
            "L_max = √[π/(2·f_w)·√(E·I/m)]",
            "y = 5·m·g·L⁴/(384·E·I)",
            "σ_b = m·g·L²·D/(16·I)",
        ),
        assumptions=(
            (
                "The tube is straight and the clamps hold it still. It hangs hinged between two clamps, so the "
                "sag and the stress are on the safe side."
            ),
            ("Without a distance the results belong to the largest one."),
        ),
        limitations=(
            ("The oil under pressure and its flow lower the frequency a little; both are left out."),
            ("Bends, valves and fittings need clamps right beside them. Clamps on a thin sheet are not still."),
            ("Higher modes can also be shaken: the second one lies at four times the lowest frequency."),
        ),
        sources=(
            BEAM,
            STAUFF_SPACING,
        ),
        related=(
            "mechanical/F-5002",
            "mechanical/F-8307",
            "mechanical/P-701",
        ),
        formula=_formula,
    )
)
