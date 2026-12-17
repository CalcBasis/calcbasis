"""mechanical/V-6308 — deflection at the top of a vertical vessel under lateral load, by sections."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p231_fill_pressurizing_volume import ELASTIC_MODULUS

CALC_ID = "mechanical/V-6308"

BEAM = Source(
    title="Deflection of a cantilever of stepped section by the unit-load (virtual work) method (strength of "
    "materials)",
    license_status="public_domain",
    note="δ_top = ∫ M(z)·(H − z)/(E·I(z)) dz over the height, with M(z) the bending moment of the loads above "
    "z and I = π·(D_o⁴ − D_i⁴)/64 of each section. Within a section M is a parabola, so the integral is "
    "evaluated exactly. For one uniform section it gives the textbook values q·H⁴/(8·E·I) and "
    "P·H³/(3·E·I), which the unit tests check together with a stepped tower integrated numerically. Many "
    "project specifications limit the wind deflection of towers to about H/200 (6 inches per 100 feet); "
    "that figure is quoted from memory of common practice and is not a code requirement.",
)

_GAUSS = (0.5 - 0.5 / math.sqrt(3.0), 0.5 + 0.5 / math.sqrt(3.0))


def top_deflection(sections: list[tuple[float, float, float]], e_mod: float, top_force: float) -> tuple[float, float]:
    """Deflection at the top (m) and base moment (N·m) for sections (height m, I m⁴, load N/m) from the base
    upwards, modulus in Pa and a horizontal force at the top in N."""
    levels = [0.0]
    for height, _, _ in sections:
        levels.append(levels[-1] + height)
    total = levels[-1]

    def moment(z: float) -> float:
        m = top_force * (total - z)
        for (_, _, load), low, high in zip(sections, levels, levels[1:], strict=False):
            if high > z:
                bottom = max(low, z)
                m += load * (high - bottom) * ((high + bottom) / 2.0 - z)
        return m

    deflection = 0.0
    for (height, inertia, _), low in zip(sections, levels, strict=False):
        for g in _GAUSS:
            z = low + g * height
            deflection += 0.5 * height * moment(z) * (total - z) / (e_mod * inertia)
    return deflection, moment(0.0)


def _formula(v, ctx):
    sections = []
    for i, row in enumerate(v["sections"], start=1):
        d_out, t = row["outside_diameter"], row["thickness"]
        if 2.0 * t >= d_out:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: section {i} has a wall of {t:g} mm on {d_out:g} mm outside diameter.",
                hint="Thickness is one wall.",
            )
        inertia = math.pi / 64.0 * (d_out**4 - (d_out - 2.0 * t) ** 4) / 1e12  # m⁴
        sections.append((row["height"], inertia, row["lateral_load"]))
    top_force = (v["top_force"] or 0.0) * 1e3
    if top_force == 0.0 and all(load == 0.0 for _, _, load in sections):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there is no lateral load.",
            hint="Give a lateral load on at least one section, or a force at the top.",
        )
    deflection, base_moment = top_deflection(sections, v["elastic_modulus"] * 1e9, top_force)
    total = sum(height for height, _, _ in sections)
    ratio = total / deflection
    if ratio < 200.0:
        ctx.warn(
            "large_deflection",
            f"The deflection is H/{ratio:.0f}, more than the H/200 that project specifications commonly allow "
            "for towers.",
        )
    return {
        "top_deflection": deflection * 1e3,
        "height_to_deflection": ratio,
        "base_moment": base_moment / 1e3,
        "total_height": total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Top deflection of a vertical vessel under wind",
        version="1.0.0",
        summary=(
            "Static deflection at the top of a tower or column fixed at its base, under a lateral load per "
            "unit height on each section and an optional force at the top, with shell sections of different "
            "diameter and thickness, and the ratio of height to deflection."
        ),
        keywords=(
            "tower deflection",
            "column deflection",
            "top deflection",
            "wind deflection",
            "cantilever stepped section",
            "sway",
            "塔顶挠度",
            "塔器挠度",
            "风载挠度",
            "塔顶位移",
        ),
        inputs=(
            Param(
                "sections",
                "Shell sections listed from the base upwards (the skirt is the first section).",
                kind="table",
                fields=(
                    Param("height", "Height of the section.", unit="m", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "outside_diameter",
                        "Outside diameter of the shell.",
                        unit="mm",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "thickness",
                        "Shell thickness that resists bending (corroded, without lining or cladding).",
                        unit="mm",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "lateral_load",
                        "Lateral load per unit height on the section: wind pressure times effective width "
                        "(mechanical/V-6304), or the equivalent static seismic load.",
                        unit="N/m",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=30,
            ),
            ELASTIC_MODULUS,
            Param(
                "top_force",
                "Horizontal force at the top, for example from a platform, piping or a top condenser (optional).",
                unit="kN",
                symbol="P",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("top_deflection", "Horizontal deflection at the top.", "mm", "δ"),
            Output("height_to_deflection", "Total height over the deflection.", "", "H/δ"),
            Output("base_moment", "Bending moment at the base.", "kN*m", "M_0"),
            Output("total_height", "Sum of the section heights.", "m", "H", intermediate=True),
        ),
        formulas=(
            "δ = Σ over sections of ∫ M(z)·(H − z)/(E·I) dz",
            "M(z) = P·(H − z) + Σ q_i·(length of section i above z)·(lever arm to z)",
            "I = π·(D_o⁴ − (D_o − 2·t)⁴)/64",
            "one uniform section: δ = q·H⁴/(8·E·I) + P·H³/(3·E·I)",
        ),
        assumptions=(
            "The vessel is a slender elastic cantilever rigidly fixed at the base; only bending deflection is counted.",
            "Loads are static and act in one direction; each section has a uniform load and a uniform shell.",
        ),
        limitations=(
            "Rotation of the foundation, flexibility of the base ring and anchor bolts, and shear deflection "
            "are not included; they add to the result.",
            "Static only: gust response and vortex shedding need the natural period (mechanical/V-6305) and "
            "a dynamic check.",
            "The H/200 guide is common practice quoted from memory, not a code limit.",
        ),
        sources=(BEAM,),
        related=("mechanical/V-6304", "mechanical/V-6305", "mechanical/V-6101"),
        formula=_formula,
    )
)
