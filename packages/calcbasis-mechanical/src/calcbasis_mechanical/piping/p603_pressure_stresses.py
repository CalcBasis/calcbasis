"""mechanical/P-603 — hoop and longitudinal stress and end thrust from internal pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-603"

MEMBRANE = Source(
    title="Membrane stresses in a closed thin cylinder under internal pressure, and the pressure end force",
    license_status="public_domain",
    note="Hoop stress P·(D − t)/(2·t) on the mean diameter; longitudinal stress P·d²/(D² − d²) from axial "
    "equilibrium (exact for closed ends); end force P·π·d²/4. Elementary mechanics of materials.",
)

OUTSIDE_DIAMETER = Param(
    "outside_diameter", "Outside diameter of the pipe.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
)
WALL = Param(
    "wall_thickness", "Wall thickness of the pipe.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
)
PRESSURE = Param("pressure", "Internal gauge pressure.", unit="MPa", symbol="P", hard_min=0.0)


def section(od: float, wall: float, calc_id: str) -> dict:
    """Bore, metal area, bore area, moment of inertia and section modulus of a pipe (mm units)."""
    if 2.0 * wall >= od:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: twice the wall ({2 * wall:g} mm) is not smaller than the "
            f"outside diameter ({od:g} mm). No result is returned.",
            hint="Check the wall thickness and its unit.",
        )
    bore = od - 2.0 * wall
    inertia = math.pi / 64.0 * (od**4 - bore**4)
    return {
        "bore": bore,
        "metal_area": math.pi / 4.0 * (od**2 - bore**2),
        "bore_area": math.pi / 4.0 * bore**2,
        "inertia": inertia,
        "modulus": inertia / (od / 2.0),
    }


def _formula(v, ctx):
    od, wall, p = v["outside_diameter"], v["wall_thickness"], v["pressure"]
    sec = section(od, wall, CALC_ID)
    if od / wall < 10.0:
        ctx.warn(
            "thick_wall",
            f"D/t = {od / wall:.1f} is below 10; the membrane hoop stress misses the gradient through a thick "
            "wall. Use mechanical/P-209 (Lamé).",
        )
    return {
        "hoop_stress": p * (od - wall) / (2.0 * wall),
        "longitudinal_stress": p * sec["bore"] ** 2 / (od**2 - sec["bore"] ** 2),
        "end_thrust": p * sec["bore_area"] / 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure stresses and end thrust in a pipe",
        version="1.0.0",
        summary=(
            "Hoop stress, longitudinal stress and end thrust of a pipe under internal pressure. The "
            "longitudinal stress is the pressure term of the sustained stress; the end thrust is the force an "
            "anchor, a blind flange or the tie rods of an expansion joint must carry."
        ),
        keywords=(
            "longitudinal pressure stress",
            "hoop stress",
            "pressure thrust",
            "end cap force",
            "anchor load from pressure",
            "环向应力",
            "轴向应力",
            "内压推力",
            "盲板力",
        ),
        inputs=(PRESSURE, OUTSIDE_DIAMETER, WALL),
        outputs=(
            Output("hoop_stress", "Membrane hoop stress on the mean diameter.", "MPa", "σ_h"),
            Output("longitudinal_stress", "Longitudinal stress with closed ends.", "MPa", "σ_L"),
            Output("end_thrust", "Pressure force on the bore area.", "kN", "F_p"),
        ),
        formulas=(
            "σ_h = P·(D − t)/(2·t)",
            "σ_L = P·d²/(D² − d²)",
            "F_p = P·π·d²/4",
        ),
        assumptions=(
            "Thin-walled pipe with closed ends, so the wall carries the pressure end force.",
            "d = D − 2·t.",
        ),
        limitations=(
            "At an unrestrained bellows expansion joint the thrust acts on the bellows effective area, which "
            "is larger than the bore area; use the maker's value.",
            "No code allowable is applied; see mechanical/P-201 and mechanical/P-606.",
        ),
        sources=(MEMBRANE,),
        related=("mechanical/P-208", "mechanical/P-606", "mechanical/P-602", "mechanical/P-209"),
        formula=_formula,
    )
)
