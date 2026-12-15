"""mechanical/P-338 — pump head, hydraulic power, shaft power and motor input power."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DENSITY, FLOW

CALC_ID = "mechanical/P-338"
G = 9.80665

PUMP_POWER = Source(
    title="Definitions of pump total head, hydraulic (water) power and efficiency",
    license_status="public_domain",
    note="H = Δp/(ρ·g); P_h = ρ·g·Q·H = Q·Δp; P_s = P_h/η_p; P_e = P_s/η_m. Elementary; found in any pump text.",
)


def _formula(v, ctx):
    rho, q = v["density"], v["volumetric_flow"] / 3600.0
    head, dp = v["head"], v["differential_pressure"]
    if (head is None) == (dp is None):
        raise CalcError(
            "missing_input" if head is None else "invalid_value",
            f"{CALC_ID}: give either head or differential_pressure, "
            + ("neither was given." if head is None else "not both."),
            hint="Pump curves give head in metres of the pumped liquid; a system calculation gives pressure.",
        )
    if head is None:
        head = dp * 1e3 / (rho * G)
    else:
        dp = rho * G * head / 1e3
    hydraulic = q * dp  # m³/s × kPa = kW
    shaft = hydraulic / v["pump_efficiency"]
    out = {
        "head": head,
        "differential_pressure": dp,
        "hydraulic_power": hydraulic,
        "shaft_power": shaft,
    }
    if v["motor_efficiency"] is not None:
        out["motor_input_power"] = shaft / v["motor_efficiency"]
    if v["pump_efficiency"] < 0.3:
        ctx.warn(
            "low_pump_efficiency",
            f"A pump efficiency of {v['pump_efficiency']:.2f} is low; check that it is a fraction and not a "
            "percentage, and that the pump is not far from its best efficiency point.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump head, hydraulic power, shaft power and motor power",
        version="1.0.0",
        summary=(
            "Converts between pump differential pressure and total head, H = Δp/(ρ·g), and gives the hydraulic "
            "power ρ·g·Q·H, the shaft power at the pump efficiency and, with a motor efficiency, the electrical "
            "input power."
        ),
        keywords=(
            "pump power",
            "pump head",
            "hydraulic power",
            "brake horsepower",
            "shaft power",
            "motor power for pump",
            "泵轴功率",
            "泵扬程",
            "水力功率",
            "电机功率",
        ),
        inputs=(
            FLOW,
            DENSITY,
            Param(
                "pump_efficiency",
                "Pump efficiency at the duty point as a fraction (0.75 for 75 %), from the pump curve. No "
                "default: it ranges from under 0.4 for small pumps to about 0.9 for large ones.",
                symbol="η_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "head",
                "Total head of the pump in metres of the pumped liquid. Give this or differential_pressure.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "differential_pressure",
                "Pressure rise across the pump. Give this or head.",
                unit="kPa",
                symbol="Δp",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "motor_efficiency",
                "Efficiency of the motor (and drive, if any) as a fraction. Optional; without it no electrical "
                "power is returned.",
                symbol="η_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("shaft_power", "Power at the pump shaft (brake power).", "kW", "P_s"),
            Output("hydraulic_power", "Power given to the liquid.", "kW", "P_h"),
            Output("head", "Total head, as given or from the differential pressure.", "m", "H"),
            Output("differential_pressure", "Pressure rise, as given or from the head.", "kPa", "Δp"),
            Output("motor_input_power", "Electrical input power, when motor_efficiency is given.", "kW", "P_e"),
        ),
        formulas=(
            "H = Δp/(ρ·g)",
            "P_h = ρ·g·Q·H",
            "P_s = P_h/η_p",
            "P_e = P_s/η_m",
        ),
        assumptions=(
            "Incompressible liquid; the differential pressure is the total (static plus velocity) pressure rise.",
            "Standard gravity 9.80665 m/s².",
        ),
        limitations=(
            "Does not select a motor size; standards add a margin over the shaft power at the end of the curve.",
            "No viscosity correction of pump performance.",
        ),
        sources=(PUMP_POWER,),
        related=("mechanical/P-337", "mechanical/P-339", "mechanical/P-320"),
        formula=_formula,
    )
)
