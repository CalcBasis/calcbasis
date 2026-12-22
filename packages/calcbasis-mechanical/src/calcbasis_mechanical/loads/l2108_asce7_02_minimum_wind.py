"""mechanical/L-2108 — minimum design wind loads, ASCE 7-02 6.1.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import PSF, asce7_02, warn_edition

CALC_ID = "mechanical/L-2108"

MINIMUM = 10.0 * PSF  # 6.1.4.1 and 6.1.4.2


def _formula(v, ctx):
    warn_edition(ctx)
    calculated = v["calculated_load"]
    if v["part"] == "cladding":
        design = max(abs(calculated), MINIMUM)
        out = {"minimum_pressure": MINIMUM, "design_pressure": design, "utilization": abs(calculated) / MINIMUM}
    else:
        low = MINIMUM * v["area"]
        force = calculated * v["area"]
        design = max(abs(force), low)
        out = {
            "minimum_pressure": MINIMUM,
            "design_pressure": design / v["area"],
            "minimum_force": low,
            "design_force": design,
            "utilization": abs(calculated) / MINIMUM,
        }
    if out["utilization"] < 1.0:
        ctx.warn("minimum_governs", "The minimum design wind load of 10 lb/ft² governs.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Minimum design wind load (ASCE 7-02)",
        version="1.0.0",
        summary="Minimum design wind load of 10 lb/ft² for the main frame of buildings, for open and other structures and for cladding to ASCE 7-02 6.1.4, compared with the calculated load.",
        keywords=(
            "ASCE 7-02",
            "minimum design wind load",
            "10 psf",
            "projected area",
            "minimum cladding pressure",
            "other structures",
            "美标风荷载",
            "最小风荷载",
            "最小设计风压",
            "投影面积",
        ),
        inputs=(
            Param(
                "part",
                "What the load acts on: main frame of a building, open or other structure, or cladding.",
                kind="choice",
                choices=("building_main_frame", "open_or_other_structure", "cladding"),
            ),
            Param(
                "calculated_load",
                "Calculated wind load per area: force over the area below, or the net cladding pressure.",
                unit="kN/m^2",
                symbol="p",
            ),
            Param(
                "area",
                "Building: area projected on a vertical plane normal to the wind. Open or other structure: area A_f of the force coefficient. Not used for cladding.",
                unit="m^2",
                symbol="A",
                default=1.0,
                default_reason="Result per square metre.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_pressure", "Wind load per area to design for, without sign.", "kN/m^2", "p_d"),
            Output("design_force", "Wind force to design for.", "kN", "F_d"),
            Output("minimum_force", "Smallest permitted wind force.", "kN", "F_min"),
            Output("minimum_pressure", "Smallest permitted wind load per area.", "kN/m^2", "p_min"),
            Output("utilization", "Calculated load over the minimum.", "1", "p/p_min"),
        ),
        formulas=(
            "p_min = 10 lb/ft² = 0.479 kN/m²",
            "F_d = max(|p| A, p_min A)",
            "cladding: p_d = max(|p|, p_min), in either direction normal to the surface",
        ),
        assumptions=("The calculated load follows Method 1, 2 or 3 of ASCE 7-02.",),
        limitations=(
            "The minimum is a separate check; it does not replace the load cases of mechanical/L-2105.",
            "The standard prints 0.48 kN/m² as the rounded metric value.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.1.4.1, 6.1.4.2",
                "Minimum design wind loads of the main wind force-resisting system, other structures and cladding.",
            ),
        ),
        related=(
            "mechanical/L-2101",
            "mechanical/L-2105",
        ),
        formula=_formula,
    )
)
