"""mechanical/V-4004 — nozzle reinforcement under external pressure (ASME VIII-1 UG-37(d))."""

from __future__ import annotations

from calcbasis import Calculation, Source, register

from .v4002_nozzle_reinforcement import AREA_FORMULAS, AREA_LIMITATIONS, AREA_OUTPUTS, areas, geometry_inputs

CALC_ID = "mechanical/V-4004"

UG37D = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UG-37(d): reinforcement required for "
    "external pressure",
    license_status="method_cited",
    note="Under external pressure the required area is half of that for internal pressure, with t_r the "
    "thickness the wall needs for the external pressure and F = 1; the available areas use the same formulas "
    "with that t_r. The code text was not read. The rule was checked against the external pressure part of a "
    "published fabricator's calculation (Paget Equipment, 'Engineering example calculation', 5 in. nozzle "
    "with pad, 15 psi external), whose required area 0.5389 in² and available areas are reproduced in the "
    "verification cases; the example does not print its t_r, which was recovered from its A1.",
)


def _formula(v, ctx):
    return areas(v, ctx, CALC_ID, 0.5, 1.0)


register(
    Calculation(
        id=CALC_ID,
        name="Nozzle reinforcement under external pressure (ASME VIII-1 UG-37(d))",
        version="1.0.0",
        summary=(
            "Area replacement for a nozzle in a shell under external pressure by ASME VIII-1 UG-37(d): half the "
            "internal-pressure area, based on the wall thickness required for the external pressure."
        ),
        keywords=(
            "nozzle reinforcement external pressure",
            "UG-37(d)",
            "vacuum nozzle reinforcement",
            "area replacement",
            "外压开孔补强",
            "真空开孔补强",
            "等面积补强",
        ),
        inputs=geometry_inputs(
            "Thickness the vessel wall needs for the external pressure by the external pressure rules, without "
            "corrosion allowance."
        ),
        outputs=AREA_OUTPUTS,
        formulas=("A = 0.5·[d·t_r + 2·t_n·t_r·(1 − f_r1)], F = 1", *AREA_FORMULAS),
        assumptions=(
            "All dimensions are in the corroded condition.",
            "A vessel that sees internal and external pressure is checked for each; the larger demand governs.",
        ),
        limitations=AREA_LIMITATIONS,
        sources=(UG37D,),
        related=("mechanical/V-4002", "mechanical/V-3003", "mechanical/V-3014", "mechanical/V-4006"),
        formula=_formula,
    )
)
