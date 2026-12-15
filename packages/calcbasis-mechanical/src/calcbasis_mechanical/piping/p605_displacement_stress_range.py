"""mechanical/P-605 — ASME B31.3 displacement stress range S_E from moments."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p603_pressure_stresses import OUTSIDE_DIAMETER, section

CALC_ID = "mechanical/P-605"

B313_319 = Source(
    title="ASME B31.3, Process Piping, para. 319.4.4, flexibility stresses",
    license_status="method_cited",
    note="S_E = √((|S_a| + S_b)² + 4·S_t²) with S_b = √((i_i·M_i)² + (i_o·M_o)²)/Z, S_t = i_t·M_t/(2·Z) and "
    "S_a = i_a·F_a/A, on the nominal section. Editions before 2010 omit the axial term. Restated from general "
    "knowledge of the code, not read against the current edition.",
)

NOMINAL_WALL = Param(
    "nominal_thickness",
    "Nominal wall thickness of the pipe.",
    unit="mm",
    symbol="T",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def moment(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="N*m", symbol=symbol, default=0.0, default_reason="no moment in this direction")


def sif(name: str, text: str, symbol: str) -> Param:
    return Param(
        name,
        text,
        symbol=symbol,
        default=1.0,
        default_reason="1.0 is the value for straight pipe; components come from mechanical/P-607",
        hard_min=1.0,
    )


MOMENTS = (
    moment("in_plane_moment", "In-plane bending moment range.", "M_i"),
    moment("out_plane_moment", "Out-of-plane bending moment range.", "M_o"),
    moment("torsional_moment", "Torsional moment range.", "M_t"),
)
SIFS = (
    sif("in_plane_sif", "In-plane stress intensification factor.", "i_i"),
    sif("out_plane_sif", "Out-of-plane stress intensification factor.", "i_o"),
)


def _formula(v, ctx):
    sec = section(v["outside_diameter"], v["nominal_thickness"], CALC_ID)
    z = sec["modulus"]  # mm³; N·m × 1000 / mm³ = MPa
    sb = math.hypot(v["in_plane_sif"] * v["in_plane_moment"], v["out_plane_sif"] * v["out_plane_moment"]) * 1e3 / z
    st = v["torsional_sif"] * abs(v["torsional_moment"]) * 1e3 / (2.0 * z)
    sa = v["axial_sif"] * abs(v["axial_force"]) / sec["metal_area"]
    se = math.sqrt((sa + sb) ** 2 + 4.0 * st**2)
    out = {
        "displacement_stress_range": se,
        "bending_stress": sb,
        "torsional_stress": st,
        "axial_stress": sa,
        "section_modulus": z / 1e3,
    }
    allow = v["allowable_stress_range"]
    if allow is not None:
        out["stress_ratio"] = se / allow
        if se > allow:
            ctx.warn(
                "exceeds_allowable",
                f"S_E ({se:.1f} MPa) exceeds S_A ({allow:.1f} MPa): the line needs more flexibility.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 displacement stress range from moments",
        version="1.0.0",
        summary=(
            "Displacement (expansion) stress range S_E of ASME B31.3 at one point of a piping system from the "
            "moment ranges a flexibility analysis gives there: bending with the in-plane and out-of-plane "
            "stress intensification factors, torsion, and the axial term, combined as "
            "√((|S_a| + S_b)² + 4·S_t²)."
        ),
        keywords=(
            "expansion stress",
            "displacement stress range",
            "SE B31.3",
            "flexibility stress",
            "stress intensification",
            "位移应力范围",
            "二次应力",
            "柔性分析应力",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            NOMINAL_WALL,
            *MOMENTS,
            *SIFS,
            Param(
                "torsional_sif",
                "Torsional stress intensification factor.",
                symbol="i_t",
                default=1.0,
                default_reason="1.0 unless the code table gives a torsional factor for the component",
                hard_min=1.0,
            ),
            Param(
                "axial_force",
                "Axial force range from displacement.",
                unit="N",
                symbol="F_a",
                default=0.0,
                default_reason="the axial term is usually small; give it for stiff, straight layouts",
            ),
            Param(
                "axial_sif",
                "Axial stress intensification factor.",
                symbol="i_a",
                default=1.0,
                default_reason="1.0 for straight pipe; the code uses the out-of-plane factor for elbows and bends",
                hard_min=1.0,
            ),
            Param(
                "allowable_stress_range",
                "Allowable displacement stress range S_A (mechanical/P-604), to get the ratio. Optional.",
                unit="MPa",
                symbol="S_A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("displacement_stress_range", "Computed displacement stress range.", "MPa", "S_E"),
            Output("stress_ratio", "S_E/S_A, when S_A is given.", "1"),
            Output("bending_stress", "Resultant bending stress range.", "MPa", "S_b", intermediate=True),
            Output("torsional_stress", "Torsional stress range.", "MPa", "S_t", intermediate=True),
            Output("axial_stress", "Axial stress range.", "MPa", "S_a", intermediate=True),
            Output("section_modulus", "Section modulus of the nominal pipe.", "cm**3", "Z", intermediate=True),
        ),
        formulas=(
            "S_b = √((i_i·M_i)² + (i_o·M_o)²)/Z",
            "S_t = i_t·M_t/(2·Z)",
            "S_a = i_a·F_a/A",
            "S_E = √((|S_a| + S_b)² + 4·S_t²)",
        ),
        assumptions=(
            "Moments are ranges between the two extreme temperature states, from an analysis with the code's "
            "modulus rules.",
            "Nominal dimensions are used, without corrosion allowance or mill tolerance.",
        ),
        limitations=(
            "For reducing branch connections the code uses an effective section modulus for the branch; give "
            "the equivalent dimensions yourself.",
            "It evaluates one point; it does not do the flexibility analysis.",
            "Restated from general knowledge of the code; confirm against the governing edition.",
        ),
        sources=(B313_319,),
        related=("mechanical/P-604", "mechanical/P-607", "mechanical/P-606", "mechanical/P-105"),
        formula=_formula,
    )
)
