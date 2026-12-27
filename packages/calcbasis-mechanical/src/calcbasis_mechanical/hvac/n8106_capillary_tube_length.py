"""mechanical/N-8106 — length of a capillary tube."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_EXPANSION, scope_error

CALC_ID = "mechanical/N-8106"


def _formula(v, ctx):
    rows, bore = v["states"], v["inner_diameter"] / 1000.0
    if len(rows) < 2:
        raise scope_error(CALC_ID, "one state is not enough.", "Give the states from the inlet down to the evaporator.")
    for a, b in zip(rows, rows[1:], strict=False):
        if b["temperature"] >= a["temperature"] or b["pressure"] >= a["pressure"]:
            raise scope_error(
                CALC_ID,
                "the states do not fall.",
                "Order the rows from the inlet of the tube down to the evaporator.",
            )
    if v["inlet_subcooling"] > 0.0:
        boiling = rows[0]["temperature"] - v["inlet_subcooling"]
        below = next((i for i, row in enumerate(rows) if row["temperature"] < boiling), None)
        if below is None:
            raise scope_error(
                CALC_ID,
                "the liquid is colder than the last state, so it does not boil within the table.",
                "Check inlet_subcooling, or give more states.",
            )
        a, b = rows[below - 1], rows[below]
        share = (a["temperature"] - boiling) / (a["temperature"] - b["temperature"])
        inlet = rows[0]["pressure"]
        rows = [{k: a[k] + share * (b[k] - a[k]) for k in a}, *rows[below:]]  # boiling starts here
    flux = 4.0 * (v["mass_flow"] / 3600.0) / (math.pi * bore**2)
    start = rows[0]["liquid_enthalpy"]

    def state(row: dict) -> tuple[float, float, float]:
        quality = (start - row["liquid_enthalpy"]) / (row["vapour_enthalpy"] - row["liquid_enthalpy"])
        quality = min(max(quality, 0.0), 1.0)
        volume = quality * row["vapour_volume"] + (1.0 - quality) * row["liquid_volume"]
        viscosity = 1e-6 * (quality * row["vapour_viscosity"] + (1.0 - quality) * row["liquid_viscosity"])
        return quality, volume, flux * bore / viscosity

    length, steps, choked, where, last = 0.0, 0, 0.0, None, None
    quality = speed = 0.0
    for index, row in enumerate(rows):
        quality, volume, reynolds = state(row)
        speed = flux * volume
        friction = 0.32 * reynolds**-0.25
        if index:
            drop = 1000.0 * (rows[index - 1]["pressure"] - row["pressure"])
            acceleration = flux * (speed - last[1])
            if drop <= acceleration:
                choked, where = 1.0, rows[index - 1]["temperature"]
                quality, speed = last[2], last[1]
                break
            mean = 0.5 * (last[0] * last[1] + friction * speed)
            length += (drop - acceleration) / (flux / (2.0 * bore) * mean)
            steps += 1
        last = (friction, speed, quality)
    out = {
        "length": length,
        "steps": steps,
        "choked": choked,
        "mass_velocity": flux,
        "inlet_reynolds": state(rows[0])[2],
        "outlet_quality": quality,
        "outlet_velocity": speed,
    }
    if where is not None:
        out["choked_temperature"] = where
        ctx.warn("choked", "The flow chokes before the evaporator. A longer tube only lowers the flow.")
    if v["inlet_subcooling"] > 0.0:
        _, volume, reynolds = state(rows[0])
        drop = 1000.0 * (inlet - rows[0]["pressure"])
        out["subcooled_length"] = drop / (flux / (2.0 * bore) * 0.32 * reynolds**-0.25 * flux * volume)
        out["two_phase_length"] = length
        out["length"] = length + out["subcooled_length"]
    if out["inlet_reynolds"] > 1e5:
        ctx.warn("reynolds_high", "Blasius holds up to a Reynolds number of about 100 000.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capillary tube: length by the stepwise momentum balance, with the choked flow",
        version="1.0.1",
        summary=(
            "Length of a capillary tube of a given bore for a given refrigerant flow, found step by step from the "
            "condenser to the evaporator with the pressure drop that accelerates the flashing refrigerant and "
            "that overcomes the friction, and the point at which the flow chokes."
        ),
        keywords=(
            "capillary tube length",
            "capillary tube sizing",
            "choked flow capillary",
            "flashing refrigerant",
            "expansion device household refrigerator",
            "stepwise integration capillary",
            "毛细管长度",
            "毛细管计算",
            "阻塞流",
            "节流毛细管",
            "分段压降法",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Refrigerant through the capillary tube.",
                unit="kg/h",
                symbol="m_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_diameter",
                "Inner bore of the capillary tube.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "states",
                "Saturation states of the refrigerant, from the pressure at the inlet of the tube down to the evaporator, one row per step of 1 or 2 K.",
                kind="table",
                min_rows=1,
                max_rows=120,
                fields=(
                    Param(
                        "temperature",
                        "Saturation temperature of the row.",
                        unit="degC",
                        symbol="t_i",
                        hard_min=-80.0,
                        hard_max=100.0,
                    ),
                    Param(
                        "pressure",
                        "Absolute saturation pressure.",
                        unit="kPa",
                        symbol="p_i",
                        hard_min=1.0,
                        hard_max=20000.0,
                    ),
                    Param(
                        "liquid_volume",
                        "Specific volume of the saturated liquid.",
                        unit="m**3/kg",
                        symbol="v_f",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "vapour_volume",
                        "Specific volume of the saturated vapour.",
                        unit="m**3/kg",
                        symbol="v_g",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("liquid_enthalpy", "Enthalpy of the saturated liquid.", unit="kJ/kg", symbol="h_f"),
                    Param("vapour_enthalpy", "Enthalpy of the saturated vapour.", unit="kJ/kg", symbol="h_g"),
                    Param(
                        "liquid_viscosity",
                        "Dynamic viscosity of the saturated liquid.",
                        unit="uPa*s",
                        symbol="μ_f",
                        hard_min=1.0,
                        hard_max=5000.0,
                    ),
                    Param(
                        "vapour_viscosity",
                        "Dynamic viscosity of the saturated vapour.",
                        unit="uPa*s",
                        symbol="μ_g",
                        hard_min=1.0,
                        hard_max=500.0,
                    ),
                ),
            ),
            Param(
                "inlet_subcooling",
                "Subcooling of the liquid at the inlet of the tube, against the first state. The liquid flows without boiling until the pressure has fallen to its saturation pressure.",
                unit="delta_degC",
                symbol="Δt_sc",
                hard_min=0.0,
                hard_max=40.0,
                default=0.0,
                default_reason="saturated liquid at the inlet",
            ),
        ),
        outputs=(
            Output(
                "length",
                "Length of the capillary tube down to the last state or to the choked point, with the subcooled part.",
                "m",
                "L",
            ),
            Output("steps", "Steps that were used.", "1", "n_s"),
            Output("choked", "1 if the flow chokes before the last state, 0 if it does not.", "1", "c_h"),
            Output("choked_temperature", "Saturation temperature at which the flow chokes.", "degC", "t_ch"),
            Output("mass_velocity", "Mass velocity in the tube.", "kg/(m**2*s)", "G"),
            Output("inlet_reynolds", "Reynolds number at the inlet.", "1", "Re_0"),
            Output("outlet_quality", "Vapour quality at the end.", "1", "x_n"),
            Output("outlet_velocity", "Velocity at the end.", "m/s", "V_n"),
            Output("subcooled_length", "Length of the subcooled part at the inlet.", "m", "L_sc"),
            Output("two_phase_length", "Length of the part behind it, in which the refrigerant boils.", "m", "L_tp"),
        ),
        formulas=(
            "G = 4·m_r/(π·D²)",
            "x_i = (h_0 − h_f,i)/(h_g,i − h_f,i), v_i = x_i·v_g,i + (1 − x_i)·v_f,i",
            "μ_i = x_i·μ_g,i + (1 − x_i)·μ_f,i, Re_i = G·D/μ_i",
            "f_i = 0.32·Re_i^−0.25, V_i = G·v_i",
            "ΔL_i = [(p_i − p_i+1) − G·(V_i+1 − V_i)]/[(G/2D)·(f_i·V_i + f_i+1·V_i+1)/2]",
            "L = L_sc + L_tp, L_tp = Σ ΔL_i",
            "The flow is choked where (p_i − p_i+1) ≤ G·(V_i+1 − V_i)",
            "L_sc = [p_1 − p(t_b)]/[(G/2D)·f_0·V_0], t_b = t_1 − Δt_sc; state 0 is the liquid at t_b",
        ),
        assumptions=(
            ("One-dimensional flow with the same velocity for liquid and vapour, and no heat from outside the tube."),
            (
                "The enthalpy stays the one of the inlet over the whole tube, so the flashing follows the saturation "
                "line."
            ),
            (
                "Subcooled liquid keeps its volume and its viscosity until it boils. The state at which it boils is "
                "found between two rows of the table on a straight line."
            ),
            "The viscosity of the mixture is the share-weighted mean of the two phases.",
            (
                "The friction factor follows Blasius, f = 0.32·Re^−0.25, which holds up to a Reynolds number of about "
                "100 000."
            ),
        ),
        limitations=(
            (
                "The states have to be given by the user from a property table of the refrigerant, in steps of 1 or 2 "
                "K. Larger steps make the length too short."
            ),
            (
                "The result is the length of a straight adiabatic tube. A coiled tube, a tube soldered to the suction "
                "line, oil in the refrigerant and the entrance all change it, and makers trim the length on the "
                "machine."
            ),
            (
                "Where the flow chokes the calculation stops and gives the length to that point. A longer tube then "
                "lowers the flow instead of the pressure."
            ),
            "The subcooled part is found in one step. It can be as long as the two-phase part or longer.",
            "A capillary tube suits one working point. For a load that changes use mechanical/N-8108.",
        ),
        sources=(NPTEL_EXPANSION,),
        related=(
            "mechanical/N-8107",
            "mechanical/N-8108",
            "mechanical/N-8001",
        ),
        formula=_formula,
    )
)
