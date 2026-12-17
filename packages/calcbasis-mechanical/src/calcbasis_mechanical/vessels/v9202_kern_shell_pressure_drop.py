"""mechanical/V-9202 — shell-side pressure drop of a baffled shell-and-tube exchanger by Kern's method."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .v9102_tube_side_coefficient import TUBE_OD, VISCOSITY, WALL_VISCOSITY, viscosity_ratio
from .v9201_kern_shell_coefficient import (
    BAFFLE_SPACING,
    LAYOUT,
    SHELL_DIAMETER,
    SHELL_FLOW,
    TUBE_PITCH,
    kern_flow,
    warn_spacing,
)

CALC_ID = "mechanical/V-9202"

KERN = Source(
    title="Kern, D. Q., Process Heat Transfer, McGraw-Hill, 1950, chapter 7: shell-side pressure drop; friction "
    "factor in the form given by Kakaç and Liu, Heat Exchangers: Selection, Rating and Thermal Design",
    license_status="method_cited",
    note="ΔP_s = f·G_s²·(N_b + 1)·D_s/(2·ρ·D_e·(μ/μ_w)^0.14) with f = exp(0.576 − 0.19·ln Re) for Re from 400 "
    "to 10⁶, the area and equivalent diameter as in mechanical/V-9201. The fit of f is restated from memory. "
    "Checked on 2026-12-17: a public design note of the University of Oklahoma gives the same pressure-drop "
    "equation with f = 1.728·Re^(−0.188), within 2 % of this fit; Kern's own friction curve as digitised in "
    "the open-source ht library (Kern_f_Re) lies within about 10 % of the fit between Re 400 and 10⁶. The "
    "books were not read.",
    url="https://ht.readthedocs.io/en/release/ht.conv_tube_bank.html",
)


def _formula(v, ctx):
    flow = kern_flow(v, CALC_ID)
    reynolds = flow["reynolds"]
    f = math.exp(0.576 - 0.19 * math.log(reynolds))
    phi = viscosity_ratio(v) ** 0.14
    crossings = v["baffle_count"] + 1.0
    rho = v["density"]
    drop = f * flow["flux"] ** 2 * crossings * (v["shell_inside_diameter"] / 1e3) / (2.0 * rho * flow["d_e"] * phi)
    if not 400.0 <= reynolds <= 1.0e6:
        ctx.warn(
            "reynolds_outside_range",
            f"Re = {reynolds:.4g} is outside 400 to 1 000 000, the range of the friction factor fit.",
        )
    warn_spacing(flow, ctx)
    return {
        "pressure_drop": drop / 1e3,
        "friction_factor": f,
        "reynolds_number": reynolds,
        "mass_velocity": flow["flux"],
        "velocity": flow["flux"] / rho,
        "shell_crossings": crossings,
        "crossflow_area": flow["area"],
        "equivalent_diameter": flow["d_e"] * 1e3,
        "viscosity_correction": phi,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shell-side pressure drop by Kern's method",
        version="1.0.0",
        summary=(
            "Pressure drop on the shell side of a baffled shell-and-tube exchanger by Kern's method, from "
            "the mass velocity through the bundle, the number of baffles, the shell diameter and the "
            "equivalent diameter of the tube layout."
        ),
        keywords=(
            "shell side pressure drop",
            "Kern method",
            "baffle pressure drop",
            "shell side friction factor",
            "number of baffles",
            "壳程压降",
            "壳程阻力",
            "Kern 法",
            "折流板数",
            "壳程摩擦系数",
        ),
        inputs=(
            SHELL_FLOW,
            Param(
                "density",
                "Density of the shell-side fluid at its mean temperature.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            VISCOSITY,
            SHELL_DIAMETER,
            BAFFLE_SPACING,
            Param(
                "baffle_count",
                "Number of baffles; the fluid crosses the bundle one time more.",
                unit="1",
                symbol="N_b",
                whole=True,
                hard_min=0.0,
            ),
            TUBE_OD,
            TUBE_PITCH,
            LAYOUT,
            WALL_VISCOSITY,
        ),
        outputs=(
            Output("pressure_drop", "Shell-side pressure drop across the bundle.", "kPa", "ΔP_s"),
            Output("friction_factor", "Kern's shell-side friction factor.", "1", "f"),
            Output("reynolds_number", "Shell-side Reynolds number on the equivalent diameter.", "1", "Re"),
            Output("mass_velocity", "Mass velocity through the crossflow area.", "kg/(m**2*s)", "G_s"),
            Output("velocity", "Velocity through the crossflow area.", "m/s", "v_s", intermediate=True),
            Output("shell_crossings", "Number of bundle crossings, N_b + 1.", "1", "N_c", intermediate=True),
            Output("crossflow_area", "Crossflow area at the shell centre line.", "m**2", "a_s", intermediate=True),
            Output("equivalent_diameter", "Equivalent diameter of the tube layout.", "mm", "D_e", intermediate=True),
            Output("viscosity_correction", "(μ/μ_w)^0.14.", "1", "φ", intermediate=True),
        ),
        formulas=(
            "ΔP_s = f·G_s²·(N_b + 1)·D_s/(2·ρ·D_e·φ), φ = (μ/μ_w)^0.14",
            "f = exp(0.576 − 0.19·ln Re), Re = G_s·D_e/μ",
            "G_s = ṁ/a_s, a_s = D_s·(P_t − d_o)·B/P_t",
        ),
        assumptions=(
            "Single segmental baffles with a cut of about 25 %, equally spaced; single-phase incompressible "
            "flow; properties at the mean shell-side temperature.",
            "Nozzle losses are not included.",
        ),
        limitations=(
            "Kern's method ignores leakage and bypass streams and usually gives a pressure drop that is too "
            "high, at times by a factor of two or more; use it as a first estimate or an upper bound.",
            "Not for finned tubes, double-segmental or no-tubes-in-window baffles.",
        ),
        sources=(KERN,),
        related=("mechanical/V-9201", "mechanical/V-9103", "mechanical/V-9203"),
        formula=_formula,
    )
)
