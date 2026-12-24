"""mechanical/Q-6001 — total and static pressure of a fan, with its efficiencies."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, scope_error

CALC_ID = "mechanical/Q-6001"


def _formula(v, ctx):
    q, rho = v["flow"] / 3600.0, v["density"]
    u2 = q / v["outlet_area"]
    pd2 = 0.5 * rho * u2 * u2
    pd1 = 0.0
    if v["inlet_area"] is not None:
        pd1 = 0.5 * rho * (q / v["inlet_area"]) ** 2
    elif v["inlet_static_pressure"] != 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a static pressure in the inlet duct needs inlet_area.",
            hint="The velocity pressure in the duct is part of the total pressure there.",
        )
    total = v["outlet_static_pressure"] + pd2 - v["inlet_static_pressure"] - pd1
    static = total - pd2
    if total <= 0.0:
        raise scope_error(CALC_ID, "the total pressure falls across the fan.", "Check the signs of the readings.")
    if total > 3000.0:
        ctx.warn(
            "compressibility", "Above about 3000 Pa the density changes in the fan and the power is a little too high."
        )
    air = q * total / 1000.0
    out = {
        "total_pressure": total,
        "static_pressure": static,
        "outlet_velocity_pressure": pd2,
        "inlet_velocity_pressure": pd1,
        "outlet_velocity": u2,
        "air_power": air,
    }
    power, eta = v["shaft_power"], v["total_efficiency"]
    if power is not None and eta is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give shaft_power or total_efficiency, not both.",
            hint="One follows from the other.",
        )
    if eta is not None:
        power = air / eta
    if power is not None:
        if air > power:
            raise scope_error(
                CALC_ID, "the air would take up more than the shaft power.", "Check flow, pressures and power."
            )
        out.update(power=power, efficiency_total=air / power, efficiency_static=q * static / 1000.0 / power)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Total and static pressure of a fan, with its efficiencies",
        version="1.0.0",
        summary="Fan total pressure, fan static pressure and velocity pressures from the static pressures measured before and after a fan, with air power and the total and static efficiency when the shaft power is known.",
        keywords=(
            "fan total pressure",
            "fan static pressure",
            "velocity pressure",
            "fan efficiency",
            "fan shaft power",
            "风机全压",
            "风机静压",
            "动压",
            "风机效率",
            "通风机功率",
        ),
        inputs=(
            Param("flow", "Volume flow.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "inlet_static_pressure",
                "Static gauge pressure in the inlet duct, negative under suction. Zero total pressure for a free inlet: see inlet_area.",
                unit="Pa",
                symbol="p_s1",
                required=False,
                default=0.0,
                default_reason="fan draws from the open room",
            ),
            Param(
                "outlet_static_pressure",
                "Static gauge pressure in the outlet duct, zero for a free outlet.",
                unit="Pa",
                symbol="p_s2",
            ),
            Param(
                "inlet_area",
                "Area of the inlet duct. Leave it out when the fan draws from the open room.",
                unit="m**2",
                symbol="A_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_area",
                "Area of the fan outlet or the duct after it.",
                unit="m**2",
                symbol="A_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the air at the fan.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.2,
                default_reason="air of 20 °C at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_power",
                "Shaft power, for the efficiencies.",
                unit="kW",
                symbol="P_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "total_efficiency",
                "Total efficiency, for the shaft power. Give this or the shaft power.",
                symbol="η_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("total_pressure", "Fan total pressure.", "Pa", "p_tF"),
            Output(
                "static_pressure",
                "Fan static pressure: total pressure less the velocity pressure at the outlet.",
                "Pa",
                "p_sF",
            ),
            Output("outlet_velocity_pressure", "Velocity pressure at the outlet.", "Pa", "p_d2"),
            Output("inlet_velocity_pressure", "Velocity pressure in the inlet duct.", "Pa", "p_d1"),
            Output("outlet_velocity", "Velocity at the outlet.", "m/s", "u_2"),
            Output("air_power", "Power given to the air, from the total pressure.", "kW", "P_u"),
            Output("power", "Shaft power.", "kW", "P"),
            Output("efficiency_total", "Total efficiency.", "1", "η"),
            Output("efficiency_static", "Static efficiency.", "1", "η_s"),
        ),
        formulas=(
            "p_d = ρ·(Q/A)²/2",
            "p_tF = (p_s2 + p_d2) − (p_s1 + p_d1)",
            "p_sF = p_tF − p_d2",
            "P_u = Q·p_tF",
            "η = P_u/P, η_s = Q·p_sF/P",
        ),
        assumptions=(
            "The density is the same before and after the fan.",
            "The air of the open room is at rest, so its total gauge pressure is zero.",
        ),
        limitations=(
            "Losses of ducts between the fan and the taps belong to the system and must be added to the fan pressure.",
            "The flow is taken as even over the duct; test codes measure many points.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/Q-6004",
            "mechanical/Q-6011",
        ),
        formula=_formula,
    )
)
