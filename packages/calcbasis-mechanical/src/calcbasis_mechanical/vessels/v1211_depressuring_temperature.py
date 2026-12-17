"""mechanical/V-1211 — lowest gas temperature on depressuring (isentropic and isenthalpic expansion)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1211"

THERMODYNAMICS = Source(
    title="Thermodynamics of an ideal gas: reversible adiabatic expansion; Joule-Thomson (throttling) expansion",
    license_status="public_domain_theory",
    note="Gas that stays in a vessel while the rest escapes expands almost reversibly and adiabatically: "
    "T2 = T1·(P2/P1)^((k−1)/k) with absolute temperatures and pressures. Gas passing a valve expands at constant "
    "enthalpy: ΔT = μ_JT·ΔP with the Joule-Thomson coefficient of the gas, zero for an ideal gas. Textbook "
    "results; the first is the lowest temperature the gas can reach, and the wall stays warmer because of its "
    "heat capacity and the heat flowing in.",
)


def _formula(v, ctx):
    p1, p2 = v["initial_pressure"], v["final_pressure"]
    if p2 > p1:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the final pressure ({p2:g} MPa) is above the initial "
            f"pressure ({p1:g} MPa).",
            hint="Give absolute pressures before and after the depressuring.",
        )
    k = v["heat_capacity_ratio"]
    t1 = v["initial_temperature"] + 273.15
    t2 = t1 * (p2 / p1) ** ((k - 1.0) / k)
    out = {"isentropic_temperature": t2 - 273.15, "isentropic_temperature_drop": t1 - t2}
    mu = v["joule_thomson_coefficient"]
    if mu is not None:
        drop = mu * (p1 - p2)
        if drop >= t1:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the Joule-Thomson drop ({drop:.0f} K) exceeds the "
                "absolute temperature; a constant coefficient does not hold over this pressure range.",
                hint="Use a mean coefficient for the range, or an equation of state.",
            )
        out["isenthalpic_temperature"] = t1 - drop - 273.15
        out["isenthalpic_temperature_drop"] = drop
    ctx.warn(
        "gas_temperature_not_metal",
        "These are gas temperatures. The isentropic value is a lower bound for the gas left in the vessel; the "
        "metal follows only as far as the heat transfer from the wall and the duration allow.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas temperature after depressuring (isentropic and Joule-Thomson)",
        version="1.0.0",
        summary=(
            "Lowest temperature of the gas left in a vessel after a blowdown, by reversible adiabatic expansion "
            "of an ideal gas, and the temperature downstream of the valve by the Joule-Thomson effect, as bounds "
            "for the minimum design metal temperature."
        ),
        keywords=(
            "depressuring temperature",
            "blowdown",
            "auto-refrigeration",
            "isentropic expansion",
            "Joule-Thomson",
            "minimum design metal temperature",
            "泄压降温",
            "放空降温",
            "最低设计金属温度",
            "等熵膨胀",
            "节流降温",
        ),
        inputs=(
            Param(
                "initial_temperature",
                "Gas temperature before depressuring.",
                unit="degC",
                symbol="T_1",
                hard_min=-270.0,
                hard_max=1000.0,
            ),
            Param(
                "initial_pressure",
                "Absolute pressure before depressuring.",
                unit="MPa",
                symbol="P_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "final_pressure",
                "Absolute pressure after depressuring.",
                unit="MPa",
                symbol="P_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_capacity_ratio",
                "Ratio of heat capacities c_p/c_v of the gas, a mean over the expansion (about 1.4 for air and "
                "nitrogen, 1.3 for methane and carbon dioxide, 1.67 for helium and argon). No default.",
                unit="1",
                symbol="k",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1.7,
            ),
            Param(
                "joule_thomson_coefficient",
                "Mean Joule-Thomson coefficient of the gas over the pressure range (optional; gives the "
                "temperature after throttling). From property data for the gas.",
                unit="K/MPa",
                symbol="μ_JT",
                required=False,
                hard_min=-10.0,
                hard_max=50.0,
            ),
        ),
        outputs=(
            Output("isentropic_temperature", "Gas temperature left in the vessel, lower bound.", "degC", "T_2s"),
            Output("isentropic_temperature_drop", "Fall of that temperature.", "delta_degC", "ΔT_s"),
            Output(
                "isenthalpic_temperature", "Gas temperature after the valve (with the coefficient).", "degC", "T_2h"
            ),
            Output(
                "isenthalpic_temperature_drop", "Fall across the valve (with the coefficient).", "delta_degC", "ΔT_h"
            ),
        ),
        formulas=(
            "T_2s = T_1·(P_2/P_1)^((k − 1)/k)  (absolute temperatures)",
            "T_2h = T_1 − μ_JT·(P_1 − P_2)",
        ),
        assumptions=(
            "Ideal gas with constant k, no heat from the wall, no condensation for the isentropic value.",
            "Constant Joule-Thomson coefficient for the throttling value.",
        ),
        limitations=(
            "Not for liquefied gases or two-phase contents, where the temperature follows the boiling point at "
            "the falling pressure, and not near the critical point.",
            "A bound, not a wall temperature: a transient calculation with wall heat capacity gives the metal "
            "temperature.",
        ),
        sources=(THERMODYNAMICS,),
        related=("mechanical/P-406", "mechanical/V-1002"),
        formula=_formula,
    )
)
