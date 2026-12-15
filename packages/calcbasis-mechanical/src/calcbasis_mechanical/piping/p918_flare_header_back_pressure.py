"""mechanical/P-918 — flare or vent header: pressure profile and Mach numbers, section by section."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p401_gas_density_flow import COMPRESSIBILITY, HEAT_CAPACITY_RATIO, MOLAR_MASS, TEMPERATURE, gas_constant_term
from .p914_relief_outlet_back_pressure import upstream_pressure

CALC_ID = "mechanical/P-918"

ISOTHERMAL_HEADER = Source(
    title="Isothermal compressible flow applied section by section from the header outlet upstream",
    license_status="own_derivation",
    note="Each section obeys p_in² − p_out² = G²·(Z·R·T/M)·(f·L/D + ΣK + 2·ln(p_in/p_out)), the relation of "
    "mechanical/P-405 and P-914. The inlet pressure of one section is the pressure the next section upstream "
    "discharges into. Where the flux of a section exceeds what that pressure can pass, its exit stays at the "
    "isothermal choking pressure G·√(Z·R·T/M). The Mach number (G/p)·√(Z·R·T/(k·M)) with W in kg/h, p in kPa, "
    "d in m and M in kg/kmol reduces to 3.225e-5·(W/(p·d²))·√(Z·T/(k·M)).",
)
API_521_HEADER = Source(
    title="API Standard 521: sizing of flare headers and disposal system piping",
    license_status="method_cited",
    note="Source of the practice of sizing flare headers by isothermal flow, starting from the known pressure "
    "at the flare tip or stack base and working back to each relief device, and of checking the Mach number "
    "at the end of each section; the standard prints the Mach number expression with the coefficient "
    "3.23e-5. Quoted from general knowledge of the standard, not read. The standard gives no single Mach "
    "limit; values of about 0.5 for headers and 0.7 for tail pipes are common company practice, which is why "
    "the limit here is an input.",
)


def _formula(v, ctx):
    a = gas_constant_term(v["compressibility_factor"], v["temperature"], v["molar_mass"])
    k = v["heat_capacity_ratio"]
    p_out = v["outlet_pressure"] * 1e3
    limit = v["mach_limit"]
    rows = v["sections"]
    pressure = p_out
    previous_flow = None
    lines = []
    choked = []
    over = []
    mach_max = 0.0
    mach_row = 0
    first_inlet = None
    for number, row in enumerate(rows, start=1):
        flow = row["mass_flow"]
        if previous_flow is not None and flow > previous_flow * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"Section {number} carries {flow:g} kg/h, more than section {number - 1} downstream of it "
                f"({previous_flow:g} kg/h).",
                hint="List the sections from the flare or vent end upstream; the flow can only stay the same "
                "or fall as branches drop off.",
            )
        previous_flow = flow
        d = row["inside_diameter"] * 1e-3
        flux = flow / 3600.0 / (math.pi / 4.0 * d**2)
        p_choke = flux * math.sqrt(a)
        p_exit = max(pressure, p_choke)
        if p_choke > pressure:
            choked.append(str(number))
        resistance = row["friction_factor"] * row["length"] / d + row["fittings_k"]
        p_in = upstream_pressure(flux, a, resistance, p_exit)
        mach_exit = flux / p_exit * math.sqrt(a / k)
        mach_in = flux / p_in * math.sqrt(a / k)
        if mach_exit > mach_max:
            mach_max, mach_row = mach_exit, number
        if limit is not None and mach_exit > limit:
            over.append(str(number))
        lines.append(
            f"{number}: exit {p_exit / 1e3:.4g} kPa abs, Ma {mach_exit:.3f}; "
            f"inlet {p_in / 1e3:.4g} kPa abs, Ma {mach_in:.3f}"
        )
        if first_inlet is None:
            first_inlet = p_in
        pressure = p_in
    ctx.warn("section_results", "Sections, from the outlet upstream. " + "; ".join(lines) + ".")
    if choked:
        ctx.warn(
            "section_exit_choked",
            f"The flow chokes at the downstream end of section {', '.join(choked)}: the pressure there stays "
            "above that of the pipe it discharges into. Expect high noise and vibration; enlarge the section.",
        )
    if over:
        ctx.warn(
            "mach_above_limit",
            f"The Mach number at the downstream end of section {', '.join(over)} exceeds the limit of {limit:g}.",
        )
    return {
        "upstream_pressure": pressure / 1e3,
        "pressure_rise": (pressure - p_out) / 1e3,
        "max_mach_number": mach_max,
        "max_mach_section": float(mach_row),
        "first_section_inlet_pressure": first_inlet / 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flare header back pressure and Mach number",
        version="1.0.0",
        summary=(
            "Pressure profile of a flare or vent header made of several sections with different diameters and "
            "flows, by isothermal compressible flow worked back from the flare end: back pressure at the far "
            "end, pressure and Mach number at both ends of every section, and choking at size changes."
        ),
        keywords=(
            "flare header sizing",
            "flare header back pressure",
            "vent header Mach number",
            "API 521 isothermal header",
            "superimposed back pressure",
            "disposal system piping",
            "火炬总管",
            "放空总管背压",
            "火炬管网马赫数",
        ),
        inputs=(
            Param(
                "sections",
                "Header sections along one path, listed from the flare or vent end upstream to the relief "
                "device of interest. Start a new section at every change of diameter and every branch "
                "connection.",
                kind="table",
                fields=(
                    Param("inside_diameter", "Inside diameter.", unit="mm", hard_min=0.0, hard_min_exclusive=True),
                    Param("length", "Length.", unit="m", hard_min=0.0),
                    Param(
                        "mass_flow",
                        "Flow in this section for the relief scenario considered: the sum of the loads of "
                        "all devices discharging through it.",
                        unit="kg/h",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "friction_factor",
                        "Darcy friction factor (mechanical/P-303); flare headers run fully turbulent.",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        soft_min=0.008,
                        soft_max=0.06,
                        range_reason="Darcy friction factors of commercial pipe in turbulent flow lie in this "
                        "range; a value four times smaller suggests a Fanning factor was given.",
                    ),
                    Param(
                        "fittings_k",
                        "Sum of resistance coefficients of bends, tees and size changes in this section, "
                        "referred to its own diameter; 0 if none.",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure at the downstream end of the first section: atmospheric pressure for an "
                "open vent, or the pressure at the flare stack base or knock-out drum including the tip and "
                "seal losses given by the flare maker. No default.",
                unit="kPa",
                symbol="p_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            TEMPERATURE,
            MOLAR_MASS,
            COMPRESSIBILITY,
            HEAT_CAPACITY_RATIO,
            Param(
                "mach_limit",
                "Highest Mach number accepted by the project. Optional: when given, sections above it are "
                "named in a warning. The standard sets no single figure.",
                symbol="Ma_lim",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=1.0,
                range_reason="Subsonic limits are meant; 0.5 for headers and 0.7 for tail pipes are common.",
            ),
        ),
        outputs=(
            Output("upstream_pressure", "Absolute pressure at the upstream end of the last section.", "kPa", "p_N"),
            Output("pressure_rise", "Pressure at the far end above the outlet pressure.", "kPa", "Δp"),
            Output("max_mach_number", "Highest Mach number, found at the downstream end of a section.", "", "Ma_max"),
            Output("max_mach_section", "Number of the section where the Mach number is highest.", "", "n_Ma"),
            Output(
                "first_section_inlet_pressure",
                "Absolute pressure at the upstream end of the first section.",
                "kPa",
                "p_1",
                intermediate=True,
            ),
        ),
        formulas=(
            "G_i = 4·W_i/(π·D_i²)",
            "p_out,i = max(p_in,i−1, G_i·√(Z·R·T/M)), p_in,0 = p_0",
            "p_in,i² − p_out,i² = G_i²·(Z·R·T/M)·(f_i·L_i/D_i + ΣK_i + 2·ln(p_in,i/p_out,i))",
            "Ma = (G_i/p)·√(Z·R·T/(k·M))",
            "Δp = p_in,N − p_0",
        ),
        assumptions=(
            "Single-phase gas or vapour at one temperature, molar mass and Z for the whole header: use the "
            "mixed values of the combined stream for the scenario.",
            "The sections form one path from the outlet to one device; side branches enter only through the "
            "flow carried by each section.",
            "Static pressure is continuous at a size change or branch unless a resistance coefficient is "
            "given for it or the upstream section chokes.",
        ),
        limitations=(
            "Isothermal flow is the customary simplification and slightly overstates the pressure compared "
            "with adiabatic flow (mechanical/P-406).",
            "Streams of different temperature or composition joining along the header change T and M from "
            "section to section; that is not modelled here.",
            "Two-phase flow, liquid hold-up and the flare tip, seal and stack pressure drop are not covered.",
            "The back pressure of a particular relief valve also includes its own tail pipe "
            "(mechanical/P-914), run with this result as its outlet pressure.",
        ),
        sources=(ISOTHERMAL_HEADER, API_521_HEADER),
        related=("mechanical/P-405", "mechanical/P-406", "mechanical/P-914", "mechanical/P-901"),
        formula=_formula,
    )
)
