"""mechanical/Q-7004 — polytropic work of a real gas (Schultz)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SCHULTZ, ordered, scope_error

CALC_ID = "mechanical/Q-7004"


def _path(p1, p2, v1, v2):
    """Exponent n of p·v^n and the integral of v dp along it, in kJ/kg; the integral is safe near n = 1."""
    pressures, volumes = math.log(p2 / p1), math.log(v1 / v2)
    lift = pressures - volumes  # ln of p2·v2 over p1·v1
    mean = p1 * v1 * (math.expm1(lift) / lift if abs(lift) > 1e-12 else 1.0)
    return pressures / volumes, mean * pressures


def _formula(v, ctx):
    p1, p2, v1, v2, v2s = (
        v[k]
        for k in ("suction_pressure", "discharge_pressure", "suction_volume", "discharge_volume", "isentropic_volume")
    )
    ordered(CALC_ID, p1, p2)
    if p2 < 1.001 * p1:
        raise scope_error(CALC_ID, "the pressures are almost equal.", "Use the mean volume times the pressure rise.")
    if v2 >= v1 * (1.0 - 1e-9) or v2s >= v1 * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the volume must fall during compression.", hint="Check the volumes."
        )
    if v2 < v2s * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the volume at the discharge must not be below that of the isentropic end.",
            hint="With losses the gas leaves hotter and wider.",
        )
    work, ideal = v["discharge_enthalpy"] - v["suction_enthalpy"], v["isentropic_enthalpy"] - v["suction_enthalpy"]
    if ideal <= 0.0 or work < ideal * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the enthalpies must rise as h_1 < h_2s ≤ h_2.",
            hint="Use one table for all three.",
        )
    n, along = _path(p1, p2, v1, v2)
    ns, isentropic = _path(p1, p2, v1, v2s)
    factor = ideal / isentropic
    if not 0.9 < factor < 1.1:
        raise scope_error(
            CALC_ID,
            f"the factor of Schultz is {factor:.3g}, so volumes and enthalpies do not fit together.",
            "Check their units.",
        )
    if abs(factor - 1.0) > 0.02:
        ctx.warn(
            "far_from_one",
            "The factor of Schultz differs from 1 by more than 2 %: check the gas data or use more steps.",
        )
    out = {
        "polytropic_work": factor * along,
        "polytropic_efficiency": factor * along / work,
        "isentropic_efficiency": ideal / work,
        "gas_work": work,
        "schultz_factor": factor,
        "volume_exponent": n,
        "isentropic_volume_exponent": ns,
    }
    if v["mass_flow"] is not None:
        out["gas_power"] = v["mass_flow"] / 3600.0 * work
    if out["polytropic_efficiency"] > 1.0:
        ctx.warn("above_one", "The polytropic efficiency exceeds 1: the measured states do not fit together.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Polytropic work of a real gas (Schultz)",
        version="1.0.0",
        summary="Polytropic work, polytropic and isentropic efficiency and gas power of a compressor for a real gas from the specific volumes and enthalpies at suction, discharge and the isentropic end point, with the factor of Schultz.",
        keywords=(
            "Schultz",
            "polytropic head",
            "real gas",
            "polytropic efficiency",
            "performance test",
            "多变压头",
            "真实气体",
            "多变效率",
            "性能试验",
        ),
        inputs=(
            Param(
                "suction_pressure",
                "Absolute suction pressure.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Absolute discharge pressure.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_volume",
                "Specific volume at the suction.",
                unit="m**3/kg",
                symbol="v_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_volume",
                "Specific volume at the discharge.",
                unit="m**3/kg",
                symbol="v_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "isentropic_volume",
                "Specific volume at the discharge pressure and the entropy of the suction.",
                unit="m**3/kg",
                symbol="v_2s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("suction_enthalpy", "Specific enthalpy at the suction.", unit="kJ/kg", symbol="h_1"),
            Param("discharge_enthalpy", "Specific enthalpy at the discharge.", unit="kJ/kg", symbol="h_2"),
            Param(
                "isentropic_enthalpy",
                "Specific enthalpy at the discharge pressure and the entropy of the suction.",
                unit="kJ/kg",
                symbol="h_2s",
            ),
            Param(
                "mass_flow",
                "Mass flow.",
                unit="kg/hour",
                symbol="m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("polytropic_work", "Polytropic work.", "kJ/kg", "w_p"),
            Output("polytropic_efficiency", "Polytropic efficiency.", "1", "η_p"),
            Output("isentropic_efficiency", "Isentropic efficiency.", "1", "η_s"),
            Output("gas_work", "Work given to the gas.", "kJ/kg", "w_i"),
            Output("schultz_factor", "Factor of Schultz.", "1", "f"),
            Output("volume_exponent", "Exponent of the real path, p·v^n.", "1", "n"),
            Output("isentropic_volume_exponent", "Exponent of the isentropic path.", "1", "n_s"),
            Output("gas_power", "Power given to the gas.", "kW", "P"),
        ),
        formulas=(
            "n = ln(p_2/p_1)/ln(v_1/v_2), n_s = ln(p_2/p_1)/ln(v_1/v_2s)",
            "f = (h_2s − h_1)/[n_s/(n_s − 1)·(p_2·v_2s − p_1·v_1)]",
            "w_p = f·n/(n − 1)·(p_2·v_2 − p_1·v_1)",
            "η_p = w_p/(h_2 − h_1), η_s = (h_2s − h_1)/(h_2 − h_1)",
        ),
        assumptions=(
            "The exponent of the path is constant between the two end points.",
            "Enthalpies are total enthalpies, or the velocities at both flanges are nearly equal.",
            "The casing gives no heat to the air.",
        ),
        limitations=(
            "The factor is exact only for the isentropic path. For high pressure ratios near the critical point split the path into steps.",
            "Volumes and enthalpies must come from one equation of state.",
        ),
        sources=(SCHULTZ,),
        related=(
            "mechanical/Q-7001",
            "mechanical/Q-7103",
            "mechanical/Q-7008",
        ),
        formula=_formula,
    )
)
