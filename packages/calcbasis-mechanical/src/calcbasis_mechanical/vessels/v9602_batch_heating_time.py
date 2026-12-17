"""mechanical/V-9602 — time to heat or cool an agitated batch with a coil or jacket."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p808_fluid_temperature_drop import SPECIFIC_HEAT

CALC_ID = "mechanical/V-9602"

BATCH = Source(
    title="Energy balance on a well-mixed batch heated or cooled through a coil or jacket; the cases of "
    "Kern, D. Q., Process Heat Transfer (1950), chapter 18 (batch and unsteady-state processes)",
    license_status="own_derivation",
    note="Isothermal medium (condensing steam, boiling refrigerant) at T_m: M·c·dT/dt = U·A·(T_m − T), so "
    "ln[(T_m − T_1)/(T_m − T_2)] = U·A·t/(M·c). Non-isothermal medium entering at T_m with heat capacity rate "
    "C_m = ṁ_m·c_m: the medium leaves at T + (T_m − T)·exp(−U·A/C_m), so M·c·dT/dt = C_m·(1 − 1/K)·(T_m − T) "
    "with K = exp(U·A/C_m), and ln[(T_m − T_1)/(T_m − T_2)] = C_m·(K − 1)·t/(K·M·c). Derived here from the "
    "energy balance; the results are those of Kern's chapter, which was not read for this entry.",
)


def _formula(v, ctx):
    t1, t2, tm = v["initial_temperature"], v["final_temperature"], v["medium_temperature"]
    if t1 == t2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: initial and final temperature are equal, so no "
            "time is needed. No result is returned.",
            hint="Check the two batch temperatures.",
        )
    d1, d2 = tm - t1, tm - t2
    if d1 * d2 <= 0.0 or abs(d2) >= abs(d1):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: a medium at {tm:g} °C cannot bring the batch from "
            f"{t1:g} to {t2:g} °C. No result is returned.",
            hint="For heating the medium must be hotter than the final temperature; for cooling, colder.",
        )
    capacity = v["batch_mass"] * v["specific_heat"]
    ua = v["overall_coefficient"] * v["area"]
    c_medium = v["medium_capacity_rate"]
    if c_medium is None:
        rate = ua / capacity
        factor = 1.0
    else:
        factor = -math.expm1(-ua / c_medium)  # (K − 1)/K
        rate = c_medium * factor / capacity
    time = math.log(d1 / d2) / rate
    heat = capacity * (t2 - t1)
    approach = abs(d2) / abs(d1)
    if approach < 0.05:
        ctx.warn(
            "close_approach",
            f"The batch ends within {approach:.1%} of the initial temperature difference to the medium. "
            "The last degrees take most of the time and the result is sensitive to U and to the medium "
            "temperature.",
        )
    out = {
        "time": time / 3600.0,
        "heat_transferred": abs(heat) / 3.6e6,
        "initial_heat_rate": rate * capacity * abs(d1) / 1e3,
        "final_heat_rate": rate * capacity * abs(d2) / 1e3,
        "time_constant": 1.0 / rate / 3600.0,
        "medium_effectiveness": factor,
    }
    if c_medium is not None:
        out["medium_outlet_initial"] = tm - factor * d1
        out["medium_outlet_final"] = tm - factor * d2
    return out


def _temperature(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, hard_min=-273.15, hard_max=2000.0)


register(
    Calculation(
        id=CALC_ID,
        name="Batch heating and cooling time (coil or jacket)",
        version="1.0.0",
        summary=(
            "Time to heat or cool a well-mixed batch in a vessel through a coil or jacket: with an "
            "isothermal medium such as condensing steam, or with a medium that changes temperature such as "
            "hot oil or cooling water with a given flow."
        ),
        keywords=(
            "batch heating time",
            "batch cooling time",
            "jacketed vessel",
            "coil heating",
            "unsteady state heat transfer",
            "heat up time",
            "cool down time",
            "间歇加热时间",
            "间歇冷却时间",
            "夹套加热",
            "盘管加热",
            "釜升温时间",
            "反应釜降温",
        ),
        inputs=(
            Param("batch_mass", "Mass of the batch.", unit="kg", symbol="M", hard_min=0.0, hard_min_exclusive=True),
            SPECIFIC_HEAT,
            _temperature("initial_temperature", "Temperature of the batch at the start.", "T_1"),
            _temperature("final_temperature", "Temperature of the batch at the end.", "T_2"),
            _temperature(
                "medium_temperature",
                "Temperature of the heating or cooling medium: its constant temperature when isothermal, "
                "its inlet temperature otherwise.",
                "T_m",
            ),
            Param(
                "overall_coefficient",
                "Overall heat transfer coefficient between medium and batch. No default.",
                unit="W/(m**2*K)",
                symbol="U",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area",
                "Heat transfer area of the coil or of the wetted jacket.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "medium_capacity_rate",
                "Mass flow times specific heat of the medium (optional). Leave out for an isothermal medium "
                "such as condensing steam.",
                unit="W/K",
                symbol="C_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("time", "Time to go from the initial to the final temperature.", "h", "t"),
            Output("heat_transferred", "Heat taken up or given off by the batch.", "kW*h", "Q"),
            Output("initial_heat_rate", "Heat flow at the start.", "kW", "q_1"),
            Output("final_heat_rate", "Heat flow at the end.", "kW", "q_2"),
            Output("medium_outlet_initial", "Outlet temperature of the medium at the start.", "degC", "T_m,out1"),
            Output("medium_outlet_final", "Outlet temperature of the medium at the end.", "degC", "T_m,out2"),
            Output(
                "time_constant", "Time in which the temperature difference falls to 1/e.", "h", "τ", intermediate=True
            ),
            Output(
                "medium_effectiveness",
                "Share of the available temperature difference the medium gives up, (K − 1)/K; 1 when isothermal.",
                "1",
                "ε_m",
                intermediate=True,
            ),
        ),
        formulas=(
            "t = [M·c_p/(U·A)]·ln[(T_m − T_1)/(T_m − T_2)]   (isothermal medium)",
            "t = [M·c_p·K/(C_m·(K − 1))]·ln[(T_m − T_1)/(T_m − T_2)], K = exp(U·A/C_m)   (medium with flow)",
            "Q = M·c_p·|T_2 − T_1|",
        ),
        assumptions=(
            "The batch is well mixed: one temperature at any time. No heat loss, no heat of reaction or "
            "agitator heat, no evaporation; constant U, area, specific heats and medium flow.",
            "The heat capacity of the vessel wall and internals is neglected or included in the batch mass.",
        ),
        limitations=(
            "An external exchanger with a pumped loop, and a batch that is being filled or drained, follow "
            "different equations and are not covered.",
            "U usually changes as the viscosity of the batch changes with temperature; use a conservative "
            "mean or split the range into steps.",
        ),
        sources=(BATCH,),
        related=("mechanical/V-9001", "mechanical/V-9008", "mechanical/V-9006"),
        formula=_formula,
    )
)
