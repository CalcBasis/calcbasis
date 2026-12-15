"""mechanical/P-906 — required safety valve flow area in the form of ISO 4126-1 / ISO 4126-7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p401_gas_density_flow import gas_constant_term
from .p404_speed_of_sound import critical_pressure_ratio
from .p901_relief_valve_gas import MASS_FLOW, RELIEVING_PRESSURE

CALC_ID = "mechanical/P-906"

ISO_4126 = Source(
    title="ISO 4126-1:2004, Safety devices for protection against excessive pressure, Part 1: Safety valves "
    "(clauses 7.5, 8 and 9, Annex A); the same equations are in ISO 4126-7",
    license_status="method_cited",
    note="Read 2026-12-15 from the copy published by Public.Resource.Org as a document incorporated by "
    "reference into US regulations. The text extraction of that copy is damaged, so the equations were "
    "rebuilt from the nozzle relations and then checked against the Annex A examples, which they reproduce: "
    "nitrogen in critical flow 397 mm², subcritical 437 mm² with K_b = 0.988, oil 257 mm² with Re = 1447 at "
    "a 380 mm² orifice. With kg/h, bar, K and mm² the SI form used here reduces to the ISO constants 3.948 "
    "(in C), 0.2883 and 1.61. K_dr = 0.9·K_d and the 80 000 Reynolds number limit for liquids are from "
    "the same text. The K_v graph is in Part 7, which was not read, so K_v is an input. ISO 4126-7 itself "
    "was not read.",
    url="https://law.resource.org/pub/us/cfr/ibr/inc/iso/iso.4126-1.2004.pdf",
)
ISENTROPIC_NOZZLE = Source(
    title="Isentropic flow of an ideal gas through a nozzle, choked and unchoked; incompressible orifice flow",
    license_status="public_domain",
    note="Standard results; the same relations as P-408 and P-901.",
)

MEDIA = ("gas", "vapour_by_specific_volume", "liquid")


def flow_function(k: float) -> float:
    """√(k·(2/(k+1))^((k+1)/(k−1))), the critical flow function; ISO C = 3.948 times this."""
    return math.sqrt(k * (2.0 / (k + 1.0)) ** ((k + 1.0) / (k - 1.0)))


def subcritical_factor(k: float, ratio: float) -> float:
    """ISO K_b: subcritical over critical theoretical capacity at back pressure ratio p_b/p_0."""
    num = 2.0 * k / (k - 1.0) * (ratio ** (2.0 / k) - ratio ** ((k + 1.0) / k))
    return math.sqrt(num) / flow_function(k)


def _need(v, names, medium):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: medium {medium} needs {', '.join(missing)}.",
            hint="See the description of medium for the inputs each case uses.",
        )


def _reject_extra(v, names, medium):
    extra = [n for n in names if v[n] is not None]
    if extra:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {', '.join(extra)} is not used with medium {medium}.",
            hint="Remove it, or choose the medium it belongs to.",
        )


def _formula(v, ctx):
    medium = v["medium"]
    qm = v["mass_flow"] / 3600.0
    p0 = v["relieving_pressure"] * 1e3
    pb = v["back_pressure"] * 1e3
    kdr = v["derated_discharge_coefficient"]
    if pb >= p0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the back pressure ({v['back_pressure']:g} kPa) is not "
            f"below the relieving pressure ({v['relieving_pressure']:g} kPa), so there is no flow. No result is "
            "returned.",
            hint="Both pressures are absolute. The relieving pressure is set pressure plus overpressure plus "
            "atmospheric pressure.",
        )
    out = {}
    if medium == "liquid":
        _need(v, ("density",), medium)
        _reject_extra(
            v, ("heat_capacity_ratio", "molar_mass", "temperature", "specific_volume", "compressibility_factor"), medium
        )
        rho = v["density"]
        kv = 1.0 if v["viscosity_correction"] is None else v["viscosity_correction"]
        ideal = qm / (kdr * math.sqrt(2.0 * rho * (p0 - pb)))
        area = ideal / kv
        out["required_area"] = area * 1e6
        mu, selected = v["viscosity"], v["selected_area"]
        if selected is not None and mu is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: selected_area needs viscosity.",
                hint="Give the dynamic viscosity to get the Reynolds number at the selected orifice.",
            )
        if mu is not None:
            ref = area if selected is None else selected * 1e-6
            reynolds = 4.0 * qm / (math.pi * mu * 1e-3 * math.sqrt(4.0 * ref / math.pi))
            out["reynolds_number"] = reynolds
            if selected is not None:
                out["minimum_viscosity_correction"] = ideal / (selected * 1e-6)
                if out["minimum_viscosity_correction"] > 1.0:
                    ctx.warn(
                        "selected_area_too_small",
                        "The selected area is smaller than the area required without any viscosity correction.",
                    )
            if reynolds < 80000.0 and v["viscosity_correction"] is None:
                ctx.warn(
                    "viscosity_correction_needed",
                    f"The Reynolds number is {reynolds:.0f}, below 80 000, where ISO 4126 requires a viscosity "
                    "correction K_v below 1 from the graph in ISO 4126-7. The area returned has K_v = 1.",
                )
        return out
    _reject_extra(v, ("density", "viscosity", "viscosity_correction", "selected_area"), medium)
    _need(v, ("heat_capacity_ratio",), medium)
    k = v["heat_capacity_ratio"]
    if medium == "gas":
        _need(v, ("molar_mass", "temperature"), medium)
        _reject_extra(v, ("specific_volume",), medium)
        z = 1.0 if v["compressibility_factor"] is None else v["compressibility_factor"]
        p_over_rho = gas_constant_term(z, v["temperature"], v["molar_mass"])
    else:
        _need(v, ("specific_volume",), medium)
        _reject_extra(v, ("molar_mass", "temperature", "compressibility_factor"), medium)
        p_over_rho = p0 * v["specific_volume"]
    ratio = pb / p0
    critical = critical_pressure_ratio(k)
    kb = 1.0
    if ratio > critical:
        kb = subcritical_factor(k, ratio)
        ctx.warn(
            "subcritical_flow",
            f"The back pressure ratio {ratio:.3f} is above the critical ratio {critical:.3f}: the flow is "
            f"subcritical and the capacity is multiplied by K_b = {kb:.4f}.",
        )
    out["required_area"] = qm * math.sqrt(p_over_rho) / (p0 * flow_function(k) * kdr * kb) * 1e6
    out["flow_coefficient"] = 3.948 * flow_function(k)
    out["subcritical_factor"] = kb
    out["critical_pressure_ratio"] = critical
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Safety valve sizing to ISO 4126",
        version="1.0.0",
        summary=(
            "Required flow area of a safety valve in the form of ISO 4126-1 and ISO 4126-7, with the certified "
            "derated coefficient of discharge K_dr: gas from molar mass and temperature, steam or vapour from "
            "its specific volume, in critical or subcritical flow, and non-flashing liquid."
        ),
        keywords=(
            "ISO 4126 safety valve sizing",
            "EN ISO 4126-7",
            "derated coefficient of discharge",
            "Kdr",
            "safety valve flow area",
            "subcritical flow Kb",
            "安全阀口径",
            "安全阀排放面积",
        ),
        inputs=(
            Param(
                "medium",
                "gas: needs molar_mass, temperature, heat_capacity_ratio (and compressibility_factor). "
                "vapour_by_specific_volume: for steam and vapours, needs specific_volume and "
                "heat_capacity_ratio. liquid: needs density. No default.",
                kind="choice",
                choices=MEDIA,
            ),
            MASS_FLOW,
            RELIEVING_PRESSURE,
            Param(
                "derated_discharge_coefficient",
                "Certified derated coefficient of discharge K_dr of the valve type for this medium, 0.9 times "
                "the tested coefficient K_d. From the valve maker. No default: it ranges from about 0.25 to "
                "0.9 between valve designs and between gas and liquid.",
                symbol="K_dr",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9,
            ),
            Param(
                "back_pressure",
                "Absolute back pressure at the valve outlet while relieving.",
                unit="kPa",
                symbol="p_b",
                default=101.325,
                default_reason="discharge to atmosphere at sea level with a short outlet",
                hard_min=0.0,
            ),
            Param(
                "heat_capacity_ratio",
                "Isentropic exponent k at relieving conditions (gas and vapour): about 1.40 for air and "
                "nitrogen, 1.30 for superheated steam, 1.135 for saturated steam.",
                symbol="k",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
                soft_max=1.67,
                range_reason="1.67 is the value of a monatomic ideal gas, the highest that occurs.",
            ),
            Param(
                "molar_mass",
                "Molar mass (gas only).",
                unit="g/mol",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Relieving temperature (gas only).",
                unit="degC",
                symbol="T_0",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "compressibility_factor",
                "Compressibility factor Z at relieving conditions (gas only). Taken as 1 when not given, which "
                "is the ideal gas and gives a slightly larger area when the real Z is below 1.",
                symbol="Z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_volume",
                "Specific volume at relieving pressure and temperature (vapour only), from steam tables or P-123.",
                unit="m**3/kg",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Liquid density at relieving temperature (liquid only).",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "viscosity_correction",
                "Viscosity correction K_v from the graph in ISO 4126-7 (liquid only). Taken as 1 when not "
                "given, which is right for water-like liquids.",
                symbol="K_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "viscosity",
                "Dynamic viscosity (liquid only). Optional, for the Reynolds number.",
                unit="mPa*s",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "selected_area",
                "Flow area of the valve selected (liquid only, with viscosity). The Reynolds number is then "
                "taken at this area and the smallest acceptable K_v is returned.",
                unit="mm**2",
                symbol="A'",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("required_area", "Required flow area (ISO: actual flow area, not curtain area).", "mm**2", "A"),
            Output("flow_coefficient", "ISO function of the isentropic exponent C (gas and vapour).", "1", "C"),
            Output("subcritical_factor", "Capacity correction for subcritical flow K_b (1 when critical).", "1", "K_b"),
            Output(
                "critical_pressure_ratio",
                "Back pressure ratio below which the flow is critical.",
                "1",
                "r_c",
                intermediate=True,
            ),
            Output("reynolds_number", "Reynolds number at the orifice (liquid with viscosity).", "1", "Re"),
            Output(
                "minimum_viscosity_correction",
                "Area without viscosity correction over the selected area: the K_v read from the graph at Re "
                "must not be below this.",
                "1",
                "K_v,min",
            ),
        ),
        formulas=(
            "A = Q_m·√(p_0·v) / (p_0·K_dr·K_b·√(k·(2/(k+1))^((k+1)/(k−1))))",
            "p_0·v = Z·R·T_0/M",
            "C = 3.948·√(k·(2/(k+1))^((k+1)/(k−1)))",
            "K_b = √(2·k/(k−1)·((p_b/p_0)^(2/k) − (p_b/p_0)^((k+1)/k))) / √(k·(2/(k+1))^((k+1)/(k−1)))",
            "r_c = (2/(k+1))^(k/(k−1))",
            "A = Q_m / (K_dr·K_v·√(2·ρ·(p_0 − p_b)))",
            "Re = 4·Q_m / (π·μ·√(4·A'/π))",
        ),
        assumptions=(
            "Gas and vapour expand as an ideal gas with constant k from the relieving state; steam must be dry "
            "(dryness at least 98 %).",
            "K_dr already contains the 10 % derating, so no further capacity margin is applied.",
            "The area is the valve's actual flow area, to be compared with the maker's certified flow area. It "
            "is not the API effective area of P-901 to P-905.",
        ),
        limitations=(
            "Wet steam below 98 % dryness, two-phase and flashing flow (ISO 4126-10) are not covered.",
            "K_v is not computed: its graph was not available. The API 520 correlation of P-903 is a different curve.",
            "Back pressure effects on valve lift are not included; they are the maker's K_dr limits.",
        ),
        sources=(ISO_4126, ISENTROPIC_NOZZLE),
        related=("mechanical/P-901", "mechanical/P-902", "mechanical/P-903", "mechanical/P-123"),
        formula=_formula,
    )
)
