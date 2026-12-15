"""mechanical/P-908 — rupture disk area by the coefficient of discharge method."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p401_gas_density_flow import T0, R
from .p404_speed_of_sound import critical_pressure_ratio

CALC_ID = "mechanical/P-908"

SERVICES = ("gas", "liquid")

API_520_DISK = Source(
    title="API Standard 520 Part I: sizing of rupture disk devices, coefficient of discharge method",
    license_status="method_cited",
    note="A rupture disk that discharges straight to atmosphere through short piping is sized with the relief "
    "valve area equations and an effective coefficient of discharge K_d = 0.62. The method is limited to a disk "
    "installed within 8 pipe diameters of the vessel nozzle, with no more than 5 pipe diameters of discharge "
    "pipe, and inlet and outlet piping at least as large as the disk. Quoted from general knowledge of the "
    "standard and of ASME Section VIII, not read; the gas equations are those of mechanical/P-901, which were "
    "compared with the MIT-licensed 'fluids' library.",
)
NOZZLE = Source(
    title="Isentropic nozzle flow of an ideal gas, and the incompressible orifice equation",
    license_status="public_domain",
    note="The same relations as mechanical/P-408 for gas and mechanical/P-335 for liquid.",
)

_GAS = ("mass_flow", "temperature", "molar_mass", "heat_capacity_ratio")
_LIQUID = ("volume_flow", "density")


def _need(v, names, service):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"For {service} service these inputs are needed: {', '.join(missing)}.",
            hint="Gas needs mass_flow, temperature, molar_mass and heat_capacity_ratio; liquid needs volume_flow "
            "and density.",
        )


def _formula(v, ctx):
    p1, p2 = v["relieving_pressure"] * 1e3, v["back_pressure"] * 1e3
    if p2 >= p1:
        raise CalcError(
            "out_of_scope",
            "The back pressure is not below the relieving pressure, so there is no flow.",
            hint="Both pressures are absolute.",
        )
    kd = v["discharge_coefficient"]
    out = {}
    if v["service"] == "gas":
        _need(v, _GAS, "gas")
        k = v["heat_capacity_ratio"]
        w = v["mass_flow"] / 3600.0
        zrt_m = v["compressibility_factor"] * R * (v["temperature"] + T0) / (v["molar_mass"] * 1e-3)
        r, r_crit = p2 / p1, critical_pressure_ratio(k)
        if r <= r_crit:
            flux = p1 * math.sqrt(k / zrt_m) * (2.0 / (k + 1.0)) ** ((k + 1.0) / (2.0 * (k - 1.0)))
            out["flow_is_critical"] = 1.0
        else:
            f2 = math.sqrt(k / (k - 1.0) * r ** (2.0 / k) * (1.0 - r ** ((k - 1.0) / k)) / (1.0 - r))
            flux = f2 * math.sqrt(2.0 * p1 * (p1 - p2) / zrt_m)
            out["flow_is_critical"] = 0.0
        area = w / (kd * flux)
    else:
        _need(v, _LIQUID, "liquid")
        area = v["volume_flow"] / 3600.0 / kd * math.sqrt(v["density"] / (2.0 * (p1 - p2)))
    out["required_area"] = area * 1e6
    out["minimum_bore_diameter"] = math.sqrt(4.0 * area / math.pi) * 1e3
    ctx.warn(
        "check_installation_limits",
        "The coefficient of discharge method holds only for a disk within 8 pipe diameters of the vessel, with "
        "at most 5 diameters of discharge pipe to atmosphere and piping no smaller than the disk. Otherwise "
        "size the whole relief line by the flow resistance method with the disk's certified K_R.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rupture disk sizing by coefficient of discharge",
        version="1.0.0",
        summary=(
            "Minimum net flow area and bore of a rupture disk that vents straight to atmosphere, by the API "
            "520 coefficient of discharge method with K_d = 0.62: the isentropic nozzle equations for gas "
            "(critical or subcritical) or the orifice equation for liquid."
        ),
        keywords=(
            "rupture disk sizing",
            "bursting disc area",
            "coefficient of discharge 0.62",
            "API 520 rupture disk",
            "minimum net flow area",
            "爆破片口径",
            "爆破片泄放面积",
            "爆破片计算",
        ),
        inputs=(
            Param(
                "service",
                "Fluid relieved: gas (gas, vapour or steam treated as an ideal gas with Z) or liquid. No default.",
                kind="choice",
                choices=SERVICES,
            ),
            Param(
                "relieving_pressure",
                "Absolute pressure upstream of the disk while relieving: burst pressure plus allowable "
                "overpressure plus atmospheric pressure.",
                unit="kPa",
                symbol="P_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "back_pressure",
                "Absolute pressure downstream of the disk.",
                unit="kPa",
                symbol="P_2",
                default=101.325,
                default_reason="discharge to atmosphere at sea level, the case this method is limited to",
                hard_min=0.0,
            ),
            Param(
                "mass_flow",
                "Required relieving rate. Gas service.",
                unit="kg/h",
                symbol="W",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Relieving temperature. Gas service.",
                unit="degC",
                symbol="T",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass",
                "Molar mass of the gas. Gas service.",
                unit="g/mol",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_capacity_ratio",
                "Ratio of specific heats k = cp/cv at relieving conditions. Gas service.",
                symbol="k",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
                soft_max=1.67,
                range_reason="1.67 is the value of a monatomic ideal gas, the highest that occurs.",
            ),
            Param(
                "compressibility_factor",
                "Compressibility factor Z at relieving conditions. Gas service.",
                symbol="Z",
                default=1.0,
                default_reason="ideal gas; give a real Z for high pressure, hydrocarbons, carbon dioxide or steam "
                "near saturation",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume_flow",
                "Required relieving rate at flowing temperature. Liquid service.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Liquid density at flowing temperature. Liquid service.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_coefficient",
                "Effective coefficient of discharge K_d of the disk and its nozzle.",
                symbol="K_d",
                default=0.62,
                default_reason="the value API 520 and ASME Section VIII give for the coefficient of discharge method",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("required_area", "Minimum net flow area of the disk.", "mm**2", "A"),
            Output("minimum_bore_diameter", "Diameter of a circle with that area.", "mm", "d"),
            Output("flow_is_critical", "1 when the gas flow is choked, 0 when subcritical.", "1"),
        ),
        formulas=(
            "A = W/(K_d·P_1)·√(Z·R·T/(k·M))·((k + 1)/2)^((k + 1)/(2·(k − 1)))",
            "A = W/(K_d·F_2)·√(Z·R·T/(2·M·P_1·(P_1 − P_2)))",
            "A = Q/K_d·√(ρ/(2·(P_1 − P_2)))",
            "d = √(4·A/π)",
        ),
        assumptions=(
            "Gas: ideal gas with constant k and Z; the first equation applies when P_2/P_1 is at or below the "
            "critical ratio (2/(k + 1))^(k/(k − 1)), the second above it, with F_2 as in mechanical/P-901.",
            "Liquid: incompressible, no flashing, no viscosity correction.",
            "The disk opens fully and the piping meets the limits of the coefficient of discharge method.",
        ),
        limitations=(
            "A disk in a longer relief line, or discharging to a header, must be sized by the flow resistance "
            "method (certified K_R of the disk plus pipe and fitting losses); that is not covered here.",
            "Compare the required area with the maker's minimum net flow area, which is less than the nominal bore.",
            "Two-phase and flashing relief are not covered.",
            "A disk upstream of a relief valve is handled by the combination factor in mechanical/P-901 and "
            "mechanical/P-903.",
        ),
        sources=(API_520_DISK, NOZZLE),
        related=("mechanical/P-901", "mechanical/P-903", "mechanical/P-408", "mechanical/P-335"),
        formula=_formula,
    )
)
