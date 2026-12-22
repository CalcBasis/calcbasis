"""mechanical/V-9201 — shell-side film coefficient of a baffled shell-and-tube exchanger by Kern's method."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p808_fluid_temperature_drop import SPECIFIC_HEAT
from .v9102_tube_side_coefficient import CONDUCTIVITY, TUBE_OD, VISCOSITY, WALL_VISCOSITY, viscosity_ratio

CALC_ID = "mechanical/V-9201"
LAYOUTS = ("square", "triangular")

KERN = Source(
    title="Kern, D. Q., Process Heat Transfer, McGraw-Hill, 1950, chapter 7: shell-side film coefficient by the "
    "equivalent diameter",
    license_status="method_cited",
    note="Crossflow area at the shell centre line a_s = D_s·(P_t − d_o)·B/P_t, mass velocity G_s = ṁ/a_s, "
    "equivalent diameter D_e = 4·P_t²/(π·d_o) − d_o for square and 3.46·P_t²/(π·d_o) − d_o for triangular "
    "pitch, Nu = 0.36·Re^0.55·Pr^(1/3)·(μ/μ_w)^0.14 for segmental baffles cut 25 %, Re from 2000 to 10⁶. The "
    "equations (area, equivalent diameters, Nusselt relation without the viscosity term) were read on "
    "2026-12-17 in a public design note of the University of Oklahoma (S&T HEX design, Kern model); the "
    "Reynolds range was found on 2026-12-22 in the shell-and-tube chapter of an IIT Delhi course; the "
    "viscosity term and the baffle cut are restated from memory. Kern's book was not read.",
    url="https://www.ou.edu/class/che-design/Design&Safety-2018/S&T-HEX-Design-Kern-Model.pdf",
)

SHELL_FLOW = Param(
    "mass_flow", "Mass flow on the shell side.", unit="kg/s", symbol="ṁ", hard_min=0.0, hard_min_exclusive=True
)
SHELL_DIAMETER = Param(
    "shell_inside_diameter",
    "Inside diameter of the shell.",
    unit="mm",
    symbol="D_s",
    hard_min=0.0,
    hard_min_exclusive=True,
)
BAFFLE_SPACING = Param(
    "baffle_spacing",
    "Centre-to-centre spacing of the baffles.",
    unit="mm",
    symbol="B",
    hard_min=0.0,
    hard_min_exclusive=True,
)
TUBE_PITCH = Param(
    "tube_pitch",
    "Centre-to-centre distance of the tubes.",
    unit="mm",
    symbol="P_t",
    hard_min=0.0,
    hard_min_exclusive=True,
)
LAYOUT = Param(
    "tube_layout",
    "square (also rotated square) or triangular tube layout.",
    kind="choice",
    choices=LAYOUTS,
)


def kern_flow(v, calc_id: str) -> dict:
    """Crossflow area (m²), mass velocity, equivalent diameter (m) and Reynolds number of Kern's method."""
    d_o, pitch = v["tube_outside_diameter"] / 1e3, v["tube_pitch"] / 1e3
    shell, spacing = v["shell_inside_diameter"] / 1e3, v["baffle_spacing"] / 1e3
    if pitch <= d_o:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the tube pitch ({pitch * 1e3:g} mm) must be larger than the tube diameter ({d_o * 1e3:g} mm).",
            hint="The pitch is measured between tube centres; 1.25 times the diameter is common.",
        )
    area = shell * (pitch - d_o) * spacing / pitch
    factor = 4.0 if v["tube_layout"] == "square" else 2.0 * math.sqrt(3.0)
    d_e = factor * pitch * pitch / (math.pi * d_o) - d_o
    flux = v["mass_flow"] / area
    return {
        "area": area,
        "flux": flux,
        "d_e": d_e,
        "reynolds": flux * d_e / (v["dynamic_viscosity"] * 1e-3),
        "spacing_ratio": spacing / shell,
    }


def warn_spacing(flow: dict, ctx) -> None:
    if not 0.2 <= flow["spacing_ratio"] <= 1.0:
        ctx.warn(
            "baffle_spacing_unusual",
            f"The baffle spacing is {flow['spacing_ratio']:.2f} of the shell diameter; the usual range is "
            "0.2 to 1.0, and the method is less reliable outside it.",
        )


def _formula(v, ctx):
    flow = kern_flow(v, CALC_ID)
    mu = v["dynamic_viscosity"] * 1e-3
    k = v["thermal_conductivity"]
    prandtl = v["specific_heat"] * mu / k
    phi = viscosity_ratio(v) ** 0.14
    nusselt = 0.36 * flow["reynolds"] ** 0.55 * prandtl ** (1.0 / 3.0) * phi
    if not 2000.0 <= flow["reynolds"] <= 1.0e6:
        ctx.warn(
            "reynolds_outside_range",
            f"Re = {flow['reynolds']:.4g} is outside 2000 to 1 000 000, the range of Kern's correlation.",
        )
    warn_spacing(flow, ctx)
    return {
        "heat_transfer_coefficient": nusselt * k / flow["d_e"],
        "nusselt_number": nusselt,
        "reynolds_number": flow["reynolds"],
        "prandtl_number": prandtl,
        "mass_velocity": flow["flux"],
        "crossflow_area": flow["area"],
        "equivalent_diameter": flow["d_e"] * 1e3,
        "viscosity_correction": phi,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shell-side film coefficient by Kern's method",
        version="1.0.0",
        summary=(
            "Heat transfer coefficient on the shell side of a baffled shell-and-tube exchanger by Kern's "
            "equivalent-diameter method, from the shell diameter, baffle spacing, tube size, pitch and layout."
        ),
        keywords=(
            "shell side heat transfer coefficient",
            "Kern method",
            "shell side film coefficient",
            "equivalent diameter",
            "baffle spacing",
            "壳程膜系数",
            "壳程传热系数",
            "壳程给热系数",
            "Kern 法",
            "当量直径",
            "折流板间距",
        ),
        inputs=(
            SHELL_FLOW,
            SHELL_DIAMETER,
            BAFFLE_SPACING,
            TUBE_OD,
            TUBE_PITCH,
            LAYOUT,
            VISCOSITY,
            SPECIFIC_HEAT,
            CONDUCTIVITY,
            WALL_VISCOSITY,
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Shell-side film coefficient.", "W/(m**2*K)", "h_o"),
            Output("nusselt_number", "Nusselt number on the equivalent diameter.", "1", "Nu"),
            Output("reynolds_number", "Shell-side Reynolds number on the equivalent diameter.", "1", "Re"),
            Output("prandtl_number", "Prandtl number of the fluid.", "1", "Pr"),
            Output("mass_velocity", "Mass velocity through the crossflow area.", "kg/(m**2*s)", "G_s"),
            Output("crossflow_area", "Crossflow area at the shell centre line.", "m**2", "a_s", intermediate=True),
            Output("equivalent_diameter", "Equivalent diameter of the tube layout.", "mm", "D_e", intermediate=True),
            Output("viscosity_correction", "(μ/μ_w)^0.14.", "1", "φ", intermediate=True),
        ),
        formulas=(
            "a_s = D_s·(P_t − d_o)·B/P_t, G_s = ṁ/a_s",
            "D_e = 4·P_t²/(π·d_o) − d_o (square), D_e = 2·√3·P_t²/(π·d_o) − d_o (triangular)",
            "Re = G_s·D_e/μ, Pr = c_p·μ/k",
            "h_o = 0.36·(k/D_e)·Re^0.55·Pr^(1/3)·(μ/μ_w)^0.14",
        ),
        assumptions=(
            "Single segmental baffles with a cut of about 25 %; single-phase flow; properties at the mean "
            "shell-side temperature.",
            "All the flow is taken to cross the bundle at the shell centre line.",
        ),
        limitations=(
            "Kern's method ignores the leakage and bypass streams around the baffles and the bundle. It is a "
            "first estimate that can be well off, usually on the high side for the coefficient; the "
            "Bell-Delaware method corrects for these streams.",
            "Not for finned tubes, baffle cuts far from 25 %, or shells without baffles.",
        ),
        sources=(KERN,),
        related=("mechanical/V-9202", "mechanical/V-9102", "mechanical/V-9008", "mechanical/V-9203"),
        formula=_formula,
    )
)
