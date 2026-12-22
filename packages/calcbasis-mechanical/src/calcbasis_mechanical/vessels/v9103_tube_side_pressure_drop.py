"""mechanical/V-9103 — tube-side pressure drop of a tubular exchanger: tubes, return losses and nozzles."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p303_friction_factor import churchill
from ..piping.p304_darcy_weisbach import ROUGHNESS
from .v9102_tube_side_coefficient import (
    MASS_FLOW,
    TUBE_COUNT,
    TUBE_OD,
    TUBE_PASSES,
    TUBE_WALL,
    VISCOSITY,
    WALL_VISCOSITY,
    tube_flow,
    viscosity_ratio,
)

CALC_ID = "mechanical/V-9103"

METHOD = Source(
    title="Tube-side pressure drop of shell-and-tube exchangers as built up in the design texts (Kern, Process "
    "Heat Transfer, 1950; Coulson and Richardson's Chemical Engineering, volume 6; Serth, Process Heat Transfer)",
    license_status="method_cited",
    note="Friction in the straight tubes by the Darcy-Weisbach equation over the length of all passes, divided by "
    "the viscosity correction (μ/μ_w)^0.14 in turbulent and (μ/μ_w)^0.25 in laminar flow; plus a number of "
    "velocity heads per pass for the turn-round in the headers and the tube entrance and exit; plus velocity "
    "heads in the nozzles. The texts differ in the header allowance: Kern uses 4 velocity heads per pass "
    "(found on 2026-12-22 in the shell-and-tube chapter of an IIT Delhi course), Coulson and Richardson 2.5 "
    "(restated from memory); two public design notes read on 2026-12-17 (University of Oklahoma S&T HEX design "
    "note; powderprocess.net tube-side page) give 0.9 for one pass and 1.6 per pass for several. The value is "
    "therefore an input without a default. The viscosity exponents were read on the powderprocess.net page. "
    "The books were not read for this entry.",
    url="https://powderprocess.net/Tools_html/Thermodynamics/Shell_Tube_Pressure_Drop_Tube_Side.html",
)
CHURCHILL = Source(
    title="Churchill (1977) friction factor for all flow regimes, as in mechanical/P-303",
    license_status="method_cited",
    note="One expression from laminar (64/Re) through the transition to rough turbulent flow; see "
    "mechanical/P-303 for the formula and its check.",
)


def _formula(v, ctx):
    d, flux, _ = tube_flow(v, CALC_ID)
    rho = v["density"]
    mu = v["dynamic_viscosity"] * 1e-3
    passes = v["tube_passes"]
    velocity = flux / rho
    reynolds = flux * d / mu
    rr = v["roughness"] / (d * 1e3)
    f = churchill(reynolds, rr)
    head = rho * velocity * velocity / 2.0
    exponent = 0.14 if reynolds > 2100.0 else 0.25
    phi = viscosity_ratio(v) ** exponent
    friction = f * v["tube_length"] * passes / d * head / phi
    returns = v["return_loss_coefficient"] * passes * head
    total = friction + returns
    out = {
        "friction_pressure_drop": friction / 1e3,
        "return_pressure_drop": returns / 1e3,
        "velocity": velocity,
        "reynolds_number": reynolds,
        "friction_factor": f,
        "velocity_head": head / 1e3,
        "viscosity_correction": phi,
    }
    nozzle, k_n = v["nozzle_inside_diameter"], v["nozzle_loss_coefficient"]
    if (nozzle is None) != (k_n is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: nozzle_inside_diameter and nozzle_loss_coefficient go together.",
            hint="Give both for the nozzle loss, or neither to leave the nozzles out.",
        )
    if nozzle is not None:
        v_n = v["mass_flow"] / (rho * math.pi * (nozzle / 1e3) ** 2 / 4.0)
        drop = k_n * rho * v_n * v_n / 2.0
        out["nozzle_pressure_drop"] = drop / 1e3
        out["nozzle_velocity"] = v_n
        total += drop
    out["pressure_drop"] = total / 1e3
    if 2100.0 < reynolds < 4000.0:
        ctx.warn(
            "transitional_flow",
            f"Re = {reynolds:.4g} is in the transition range, where the friction factor is uncertain.",
        )
    if returns > friction:
        ctx.warn(
            "return_losses_dominate",
            "The header and return losses exceed the friction in the tubes, so the result rests mainly on "
            "the chosen number of velocity heads per pass.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tube-side pressure drop (tubes, return losses and nozzles)",
        version="1.0.0",
        summary=(
            "Pressure drop on the tube side of a shell-and-tube exchanger: friction in the tubes over all "
            "passes with the wall viscosity correction, the header and return losses as velocity heads per "
            "pass, and the nozzle losses."
        ),
        keywords=(
            "tube side pressure drop",
            "return loss",
            "velocity heads per pass",
            "heat exchanger pressure drop",
            "nozzle pressure drop",
            "管程压降",
            "管程阻力",
            "回弯阻力",
            "管箱压降",
            "换热器压降",
        ),
        inputs=(
            MASS_FLOW,
            Param(
                "density",
                "Density of the tube-side fluid at its mean temperature.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            VISCOSITY,
            TUBE_OD,
            TUBE_WALL,
            TUBE_COUNT,
            TUBE_PASSES,
            Param(
                "tube_length",
                "Length of one tube pass.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ROUGHNESS,
            Param(
                "return_loss_coefficient",
                "Velocity heads lost per pass in the headers (entrance, exit and turn-round), on the tube "
                "velocity. No default, the design texts differ: 4 (Kern), 2.5 (Coulson and Richardson), "
                "0.9 for one pass and 1.6 for several (other design notes).",
                unit="1",
                symbol="K_r",
                hard_min=0.0,
                soft_max=4.0,
            ),
            WALL_VISCOSITY,
            Param(
                "nozzle_inside_diameter",
                "Inside diameter of the tube-side nozzles (optional; with nozzle_loss_coefficient).",
                unit="mm",
                symbol="d_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nozzle_loss_coefficient",
                "Velocity heads lost in the inlet and outlet nozzle together, on the nozzle velocity "
                "(optional). No default; about 1.5 to 2 is commonly used.",
                unit="1",
                symbol="K_n",
                required=False,
                hard_min=0.0,
                soft_max=3.0,
            ),
        ),
        outputs=(
            Output("pressure_drop", "Total tube-side pressure drop.", "kPa", "ΔP_t"),
            Output("friction_pressure_drop", "Friction in the straight tubes of all passes.", "kPa", "ΔP_f"),
            Output("return_pressure_drop", "Header and return losses of all passes.", "kPa", "ΔP_r"),
            Output("nozzle_pressure_drop", "Loss in the two nozzles (when given).", "kPa", "ΔP_n"),
            Output("velocity", "Mean velocity in the tubes.", "m/s", "v"),
            Output("reynolds_number", "Reynolds number in the tubes.", "1", "Re"),
            Output("friction_factor", "Darcy friction factor.", "1", "f", intermediate=True),
            Output("velocity_head", "ρ·v²/2 in the tubes.", "kPa", "p_v", intermediate=True),
            Output("viscosity_correction", "(μ/μ_w)^m.", "1", "φ", intermediate=True),
            Output("nozzle_velocity", "Velocity in the nozzles.", "m/s", "v_n", intermediate=True),
        ),
        formulas=(
            "ΔP_f = f·(N_p·L/d_i)·(ρ·v²/2)/φ, φ = (μ/μ_w)^m, m = 0.14 turbulent, 0.25 laminar",
            "ΔP_r = K_r·N_p·ρ·v²/2",
            "ΔP_n = K_n·ρ·v_n²/2",
            "ΔP_t = ΔP_f + ΔP_r + ΔP_n",
        ),
        assumptions=(
            "Incompressible single-phase flow divided equally over the tubes of a pass; properties at the "
            "mean temperature.",
            "The friction factor is the Darcy factor from Churchill's equation with the given roughness.",
        ),
        limitations=(
            "The header losses are an allowance, not a calculation; with few long tubes they matter little, "
            "with many passes of short tubes they dominate and the result is only as good as the allowance.",
            "No static head, no two-phase flow, no gas expansion along the tubes.",
        ),
        sources=(METHOD, CHURCHILL),
        related=("mechanical/V-9101", "mechanical/V-9102", "mechanical/P-304", "mechanical/P-303"),
        formula=_formula,
    )
)
