"""mechanical/P-336 — air flow through an air valve orifice while a pipeline fills or drains."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p401_gas_density_flow import gas_constant_term
from .p404_speed_of_sound import critical_pressure_ratio

CALC_ID = "mechanical/P-336"

K_AIR = 1.4
M_AIR = 28.964
STANDARD_DENSITY = 101325.0 / gas_constant_term(1.0, 15.0, M_AIR)

ORIFICE_FLOW = Source(
    title="Isentropic flow of air through an orifice with a discharge coefficient, applied to a pipeline air valve",
    license_status="own_derivation",
    note="ṁ = C_d·A·p_1·√((2/(R_a·T))·(k/(k − 1))·(r^(2/k) − r^((k+1)/k))) with r = p_2/p_1, limited to the "
    "critical ratio when choked. While the pipe fills, air leaves from the pipe pressure p_atm + Δp to the "
    "atmosphere, and the water enters at the volume rate of that air at the pipe pressure. While the pipe "
    "drains, air enters from the atmosphere to p_atm − Δp and the water leaves at the volume rate of the air "
    "at the pipe pressure. Air is taken at k = 1.4, M = 28.964 kg/kmol and the given temperature on both sides.",
)
AWWA_M51 = Source(
    title="AWWA Manual M51, Air Valves: Air-Release, Air/Vacuum and Combination",
    license_status="method_cited",
    note="The manual sizes air valves from the same compressible orifice flow and gives discharge coefficients "
    "and differential pressures to design for. It was not consulted: no readable public copy was found. The "
    "discharge coefficient and the differential pressure are therefore inputs without defaults; use the "
    "valve maker's tested capacity where it is available.",
)


def air_mass_flow(area: float, cd: float, p1: float, p2: float, temp_c: float) -> tuple[float, bool]:
    a = gas_constant_term(1.0, temp_c, M_AIR)
    r, rc = p2 / p1, critical_pressure_ratio(K_AIR)
    choked = r <= rc
    rt = rc if choked else r
    flux = p1 * math.sqrt(2.0 / a * K_AIR / (K_AIR - 1.0) * (rt ** (2.0 / K_AIR) - rt ** ((K_AIR + 1.0) / K_AIR)))
    return cd * area * flux, choked


def _formula(v, ctx):
    p_atm, dp, temp = v["atmospheric_pressure"] * 1e3, v["differential_pressure"] * 1e3, v["air_temperature"]
    filling = v["duty"] == "filling"
    if filling:
        p1, p2, p_pipe = p_atm + dp, p_atm, p_atm + dp
    else:
        if dp >= p_atm:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the differential ({dp / 1e3:g} kPa) must be below the atmospheric pressure "
                f"({p_atm / 1e3:g} kPa) while draining.",
                hint="The pipe pressure cannot fall below absolute zero.",
            )
        p1, p2, p_pipe = p_atm, p_atm - dp, p_atm - dp
    d = v["orifice_diameter"] * 1e-3
    area = math.pi / 4.0 * d**2
    mass, choked = air_mass_flow(area, v["discharge_coefficient"], p1, p2, temp)
    pipe_density = p_pipe / gas_constant_term(1.0, temp, M_AIR)
    water_rate = mass / pipe_density * 3600.0
    if choked:
        ctx.warn(
            "choked_flow",
            "The air flow through the orifice is sonic at this differential. A larger differential does not "
            "raise the mass flow, and air valves are not normally sized to work choked.",
        )
    out = {
        "water_flow_capacity": water_rate,
        "free_air_flow": mass / STANDARD_DENSITY * 3600.0,
        "air_mass_flow": mass,
        "pipe_pressure": p_pipe / 1e3,
        "choked": 1.0 if choked else 0.0,
    }
    demand = v["water_flow"]
    if demand is not None:
        out["required_orifice_diameter"] = d * 1e3 * math.sqrt(demand / water_rate)
        out["capacity_ratio"] = water_rate / demand
        if water_rate < demand:
            ctx.warn(
                "orifice_too_small",
                f"The orifice passes air for {water_rate:.4g} m³/h of water, less than the {demand:.4g} m³/h "
                f"required. An orifice of {out['required_orifice_diameter']:.4g} mm passes it at the same "
                "differential.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air valve capacity for filling and draining",
        version="1.0.0",
        summary=(
            "Air flow through the orifice of an air/vacuum valve at a chosen differential pressure, expressed "
            "as the water filling or draining rate it can follow, and the orifice needed for a given rate."
        ),
        keywords=(
            "air valve sizing",
            "air vacuum valve capacity",
            "air release valve orifice",
            "pipeline filling air exhaust",
            "vacuum relief draining pipeline",
            "进排气阀",
            "空气阀通气量",
            "排气阀口径",
            "管道充水排气",
        ),
        inputs=(
            Param(
                "duty",
                "filling (air leaves the pipe as water enters) or draining (air enters as water leaves, for "
                "example after a pump trip, a drain or a break). No default.",
                kind="choice",
                choices=("filling", "draining"),
            ),
            Param(
                "orifice_diameter",
                "Diameter of the valve orifice, or of the smallest opening in the air path.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the valve as a whole, from the maker's tests. No default.",
                symbol="C_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.4,
                soft_max=0.8,
                range_reason="Tested air valves usually lie between about 0.4 and 0.8; a bare sharp-edged "
                "hole is near 0.6.",
            ),
            Param(
                "differential_pressure",
                "Pressure difference across the valve to design for: pipe above atmosphere while filling, "
                "pipe below atmosphere while draining. While draining it is limited by the vacuum the pipe "
                "wall can stand (mechanical/P-220). No default.",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=35.0,
                range_reason="Air valves are usually sized for differentials of a few kPa up to about 35 kPa.",
            ),
            Param(
                "atmospheric_pressure",
                "Absolute atmospheric pressure at the site.",
                unit="kPa",
                symbol="p_atm",
                default=101.325,
                default_reason="Standard atmosphere at sea level. Use the local value at altitude.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_temperature",
                "Air temperature.",
                unit="degC",
                symbol="T",
                default=15.0,
                default_reason="Standard reference temperature; the result changes by about 0.2 % per kelvin.",
                hard_min=-60.0,
                hard_max=80.0,
            ),
            Param(
                "water_flow",
                "Filling or draining rate of the water that the valve has to follow. Give it to get the "
                "orifice needed.",
                unit="m**3/h",
                symbol="Q_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "water_flow_capacity",
                "Water filling or draining rate that the orifice can follow at the differential.",
                "m**3/h",
                "Q_cap",
            ),
            Output("free_air_flow", "Air flow at 101.325 kPa and 15 °C.", "m**3/h", "Q_a"),
            Output("required_orifice_diameter", "Orifice that just passes the given water rate.", "mm", "d_req"),
            Output("capacity_ratio", "Capacity divided by the given water rate.", "1"),
            Output("choked", "1 if the air flow is sonic, 0 otherwise.", "1"),
            Output("air_mass_flow", "Mass flow of air.", "kg/s", "ṁ", intermediate=True),
            Output("pipe_pressure", "Absolute pressure in the pipe at the valve.", "kPa", "p_p", intermediate=True),
        ),
        formulas=(
            "Filling: p_1 = p_atm + Δp, p_2 = p_atm; draining: p_1 = p_atm, p_2 = p_atm − Δp; r = p_2/p_1",
            "ṁ = C_d·(π·d²/4)·p_1·√((2/(R_a·T))·(k/(k − 1))·(r^(2/k) − r^((k+1)/k))), with r not below (2/(k+1))^(k/(k−1))",
            "Q_cap = ṁ·R_a·T/p_p, with p_p the pipe pressure",
            "d_req = d·√(Q_w/Q_cap)",
        ),
        assumptions=(
            "Air behaves as a perfect gas with k = 1.4 and returns to the given temperature in the pipe.",
            "The water rate equals the volume rate of air at the pipe pressure: the air pocket neither "
            "compresses nor expands during the event.",
            "One orifice carries all the air. For several valves working together, divide the water rate.",
        ),
        limitations=(
            "The water rate itself is an input: a filling rate set by the operating procedure, or a draining "
            "rate from the slope and the size of the drain or break.",
            "The small orifice of an air-release valve that vents under pressure works at a much higher "
            "differential and is usually choked; this calculation warns about choked flow and still gives "
            "the mass flow.",
            "Slam of the float at high exhaust velocity and surge on closure are not covered.",
        ),
        sources=(ORIFICE_FLOW, AWWA_M51),
        related=("mechanical/P-408", "mechanical/P-220", "mechanical/P-331", "mechanical/P-501"),
        formula=_formula,
    )
)
