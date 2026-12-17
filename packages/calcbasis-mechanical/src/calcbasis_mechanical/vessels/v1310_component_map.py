"""mechanical/V-1310 — maximum allowable pressure of a vessel component, new and cold, ASME VIII-1."""

from __future__ import annotations

from calcbasis import Calculation, Param, Source, register

from .v1011_head_geometry import INSIDE_DIAMETER
from .v1309_component_mawp import (
    COMPONENTS,
    FACTOR,
    FORMULAS,
    NOMINAL,
    PRESSURE,
    SHAPE_INPUTS,
    allowable_pressure,
)
from .v2002_cylinder_thickness import ALLOWABLE, JOINT_EFFICIENCY

CALC_ID = "mechanical/V-1310"

UG99C = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-99(c) (test pressure based on the "
    "calculated pressure of the new and cold vessel), with the shell and head formulas of UG-27, UG-32 and "
    "Appendix 1-4",
    license_status="method_cited",
    note="The maximum allowable pressure new and cold (MAP) is the pressure the nominal thickness allows "
    "with no corrosion allowance taken off and the allowable stress at the test (ambient) temperature. "
    "UG-99(c) lets the hydrostatic test be based on it. The formulas are those of mechanical/V-2002 to V-2201 "
    "solved for pressure. Restated from general knowledge of the code; the code text was not read against "
    "the current edition.",
)


def _formula(v, ctx):
    p, factor = allowable_pressure(v, ctx, CALC_ID, v["nominal_thickness"], 0.0)
    return {"allowable_pressure": p, "shape_factor": factor}


register(
    Calculation(
        id=CALC_ID,
        name="MAP of a vessel component, new and cold (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Maximum allowable pressure of a cylinder, sphere, ellipsoidal or torispherical head or conical "
            "shell in the new and cold condition by ASME VIII-1: full nominal thickness, no corrosion "
            "allowance, allowable stress at ambient temperature."
        ),
        keywords=(
            "MAP",
            "maximum allowable pressure",
            "new and cold",
            "UG-99(c)",
            "ASME VIII-1",
            "test pressure basis",
            "新且冷",
            "最大允许压力",
            "MAP 新冷状态",
            "试验压力基准",
        ),
        inputs=(
            Param("component", "Component to rate.", kind="choice", choices=COMPONENTS),
            INSIDE_DIAMETER,
            NOMINAL,
            ALLOWABLE,
            JOINT_EFFICIENCY,
            *SHAPE_INPUTS,
        ),
        outputs=(PRESSURE, FACTOR),
        formulas=FORMULAS,
        assumptions=(
            "Inside dimensions and nominal thickness as built, nothing taken off for corrosion.",
            "Allowable stress at the test (ambient) temperature: enter that value as the allowable stress.",
            "For the cylinder only the circumferential stress (long seam) is rated.",
        ),
        limitations=(
            "The MAP of the vessel is the lowest value over all its components, including flanges and nozzles, "
            "which need their own calculations; static head is not subtracted here.",
        ),
        sources=(UG99C,),
        formula=_formula,
    )
)
