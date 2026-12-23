"""mechanical/G-9606 — strain, yield radius and least radius of cold-bent or damaged steel members."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9606"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
FHWA = Source(
    title="FHWA, Guide for Heat-Straightening of Damaged Steel Bridge Members",
    publisher="Federal Highway Administration",
    url="https://www.fhwa.dot.gov/bridge/steel/heat_guide.pdf",
    license_status="public_domain",
    section="equations 3.5 to 3.8 and 3.11; strain limit of 100 times yield",
    note="Read as extracted text on 2026-12-22. FHWA replaced this guide in March 2023 by its manual for heat "
    "straightening, heat curving and cold bending, whose limits were not read.",
)
GEOMETRY = Source(
    title="Radius of an arc from its chord and offset, geometry",
    license_status="own_derivation",
    note="R = c²/(8·d) + d/2 for a circular arc.",
)


def _formula(v, ctx):
    fy, e, y = v["yield_strength"], v["elastic_modulus"], v["extreme_fibre_distance"]
    yield_strain = fy / e
    out = {
        "yield_radius": y / yield_strain,
        "least_radius": y / (v["strain_ratio_limit"] * yield_strain),
        "yield_strain": yield_strain,
    }
    chord, offset = v["chord"], v["offset"]
    radius = v["radius"]
    if radius is None and chord is not None and offset is not None:
        if offset > chord / 2.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the offset is more than half of the chord.",
                hint="Measure on a shorter chord inside the bent zone.",
            )
        radius = chord**2 / (8.0 * offset) + offset / 2.0
    if radius is None:
        ctx.warn("no_bend_given", "No radius or chord with offset: only the limits are given.")
        return out
    if radius <= y:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the radius is not larger than the distance to the extreme fibre.",
            hint="Enter the radius to the neutral axis of the member.",
        )
    strain = y / radius
    ratio = strain / yield_strain
    out |= {"bend_radius": radius, "strain": strain, "strain_ratio": ratio}
    if ratio <= 1.0:
        ctx.warn("elastic", "The strain is below yield: the member springs back.")
    if ratio > v["strain_ratio_limit"] * (1.0 + 1e-9):
        ctx.warn("limit_exceeded", "The strain is above the limit. Do not straighten or bend without expert advice.")
    return out


def _mm(name, text, symbol, **extra):
    return Param(name, text, unit="mm", symbol=symbol, **_POS, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Bent steel member: strain, yield radius and least radius (cold bending, heat straightening)",
        version="1.0.0",
        summary=(
            "Extreme fibre strain of a bent or damaged steel member from its radius or from a chord and offset, compared "
            "with yield, and the least radius for a limit of the strain ratio."
        ),
        keywords=(
            "cold bending radius steel beam",
            "heat straightening strain limit",
            "yield radius of curvature",
            "damaged steel member strain ratio",
            "minimum radius curved steel beam",
            "chord offset radius",
            "火焰矫正 应变",
            "冷弯 最小弯曲半径 钢梁",
            "钢构件 弯曲变形 矫正",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Yield strength of the steel.",
                unit="MPa",
                symbol="F_y",
                hard_min=150.0,
                hard_max=960.0,
            ),
            _mm(
                "extreme_fibre_distance",
                "Distance from the neutral axis to the extreme fibre in the plane of bending: half the plate thickness, "
                "flange width or depth.",
                "y_max",
            ),
            _mm("radius", "Radius of the bend to the neutral axis.", "R", required=False),
            _mm("chord", "Chord measured in the bent zone, used without radius.", "c", required=False),
            _mm("offset", "Offset at the middle of the chord.", "d", required=False),
            Param(
                "strain_ratio_limit",
                "Greatest strain as a multiple of the yield strain.",
                symbol="μ_lim",
                default=100.0,
                default_reason="Limit of the FHWA guide for heat straightening without special study.",
                hard_min=1.0,
                hard_max=200.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi.",
                hard_min=150000.0,
                hard_max=250000.0,
            ),
        ),
        outputs=(
            Output("least_radius", "Least radius for the strain limit.", "mm", "R_min"),
            Output("yield_radius", "Radius at which the extreme fibre starts to yield.", "mm", "R_y"),
            Output("bend_radius", "Radius of the bend.", "mm", "R_b"),
            Output("strain", "Extreme fibre strain.", "1", "ε_max"),
            Output("strain_ratio", "Strain over yield strain.", "1", "μ"),
            Output("yield_strain", "Yield strain.", "1", "ε_y", intermediate=True),
        ),
        formulas=(
            "R_y = E·y_max/F_y",
            "R_b = c²/(8·d) + d/2",
            "ε_max = y_max/R_b, ε_y = F_y/E",
            "μ = ε_max/ε_y",
            "R_min = E·y_max/(μ_lim·F_y)",
        ),
        assumptions=(
            "Plane sections remain plane. If you enter a radius, R_b is that radius.",
            "The bend is a circular arc over the measured chord.",
        ),
        limitations=(
            "Contract rules may ask for a larger radius, above all in fracture-critical members and thick plates.",
            "Local buckling of flange and web during bending is not covered.",
            "For the inside radius of cold-formed sheet use mechanical/G-9605.",
        ),
        sources=(FHWA, GEOMETRY),
        related=("mechanical/G-9605", "mechanical/G-9610"),
        formula=_formula,
    )
)
