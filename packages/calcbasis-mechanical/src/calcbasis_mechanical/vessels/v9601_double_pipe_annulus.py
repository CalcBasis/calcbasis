"""mechanical/V-9601 — annulus of a double-pipe (hairpin) exchanger: film coefficient and pressure drop."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p303_friction_factor import churchill
from ..piping.p304_darcy_weisbach import ROUGHNESS
from ..piping.p808_fluid_temperature_drop import SPECIFIC_HEAT
from .v9102_tube_side_coefficient import CONDUCTIVITY, VISCOSITY, WALL_VISCOSITY, viscosity_ratio

CALC_ID = "mechanical/V-9601"
DIAMETERS = ("heated_perimeter", "hydraulic")

KERN = Source(
    title="Kern, D. Q., Process Heat Transfer, McGraw-Hill, 1950, chapter 6: double pipe exchangers",
    license_status="method_cited",
    note="For the annulus Kern uses two equivalent diameters: four times the flow area over the heated perimeter, "
    "D_e = (D_2² − D_1²)/D_1, for heat transfer, and four times the flow area over the whole wetted perimeter, "
    "D_2 − D_1, for the pressure drop; hairpins are connected in series, with the annulus stream split over "
    "parallel banks where its pressure drop is too high, and one velocity head is lost at each return of the "
    "annulus stream. The book was not read; on 2026-12-22 both equivalent diameters were found on a public "
    "calculator page that cites chapter 6 of the book (checalc.com), while the velocity head per return is "
    "restated from memory. Later texts use the hydraulic diameter D_2 − D_1 for heat transfer as well, which "
    "gives a lower coefficient, so the choice is an input without a default.",
)
GNIELINSKI = Source(
    title="Gnielinski (1976) correlation for transitional and turbulent flow in ducts, with the entry-length "
    "factor; Hausen's relation in laminar flow",
    license_status="method_cited",
    note="Same relations and checks as in mechanical/V-9102, applied with the equivalent diameter of the "
    "annulus in place of the tube bore. Compared with the open-source ht library (turbulent_Gnielinski, "
    "laminar_entry_thermal_Hausen) on 2026-12-17.",
    url="https://ht.readthedocs.io/en/release/ht.conv_internal.html",
)


def _formula(v, ctx):
    d1, d2 = v["inner_pipe_outside_diameter"] / 1e3, v["outer_pipe_inside_diameter"] / 1e3
    if d2 <= d1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outer pipe bore ({d2 * 1e3:g} mm) must be larger than the inner pipe ({d1 * 1e3:g} mm).",
            hint="inner_pipe_outside_diameter is the outside of the inner pipe, outer_pipe_inside_diameter "
            "the bore of the outer pipe.",
        )
    streams = 1.0 if v["parallel_streams"] is None else v["parallel_streams"]
    hairpins, leg = v["hairpins"], v["leg_length"]
    if streams > hairpins:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {streams:g} parallel streams need at least as many hairpins; {hairpins:g} were given.",
            hint="hairpins is the total number; each parallel stream passes hairpins/parallel_streams of them.",
        )
    area = math.pi / 4.0 * (d2 * d2 - d1 * d1)
    flux = v["mass_flow"] / (streams * area)
    rho, mu, k = v["density"], v["dynamic_viscosity"] * 1e-3, v["thermal_conductivity"]
    velocity = flux / rho
    d_h = d2 - d1
    d_e = (d2 * d2 - d1 * d1) / d1 if v["heat_transfer_diameter"] == "heated_perimeter" else d_h
    reynolds = flux * d_e / mu
    reynolds_h = flux * d_h / mu
    prandtl = v["specific_heat"] * mu / k
    ratio = viscosity_ratio(v)
    phi = ratio**0.14
    if reynolds < 2300.0:
        graetz = reynolds * prandtl * d_e / leg
        nusselt = (3.66 + 0.0668 * graetz / (1.0 + 0.04 * graetz ** (2.0 / 3.0))) * phi
        ctx.warn(
            "laminar_flow",
            f"Re = {reynolds:.4g}: laminar flow in the annulus. The tube relation of Hausen is used with the "
            "equivalent diameter; the true value depends on the diameter ratio and on which wall is heated.",
        )
    else:
        f_g = (0.790 * math.log(reynolds) - 1.64) ** -2
        nusselt = (f_g / 8.0) * (reynolds - 1000.0) * prandtl
        nusselt /= 1.0 + 12.7 * math.sqrt(f_g / 8.0) * (prandtl ** (2.0 / 3.0) - 1.0)
        nusselt *= (1.0 + (d_e / leg) ** (2.0 / 3.0)) * phi
        if reynolds < 10000.0:
            ctx.warn(
                "transitional_flow",
                f"Re = {reynolds:.4g} is between 2300 and 10 000: the coefficient is uncertain.",
            )
    h = nusselt * k / d_e
    passes = hairpins / streams  # hairpins in series seen by each stream
    path = 2.0 * leg * passes
    friction_factor = churchill(reynolds_h, v["roughness"] / (d_h * 1e3))
    head = rho * velocity * velocity / 2.0
    exponent = 0.14 if reynolds_h > 2100.0 else 0.25
    friction = friction_factor * path / d_h * head / ratio**exponent
    returns = v["return_loss_coefficient"] * passes * head
    if reynolds_h <= 2100.0:
        ctx.warn(
            "laminar_friction",
            "Laminar friction in an annulus is up to 1.5 times the circular-tube value 64/Re used here, "
            "depending on the diameter ratio.",
        )
    return {
        "heat_transfer_coefficient": h,
        "pressure_drop": (friction + returns) / 1e3,
        "friction_pressure_drop": friction / 1e3,
        "return_pressure_drop": returns / 1e3,
        "velocity": velocity,
        "reynolds_number": reynolds,
        "nusselt_number": nusselt,
        "surface_area": math.pi * d1 * 2.0 * leg * hairpins,
        "reynolds_hydraulic": reynolds_h,
        "prandtl_number": prandtl,
        "heat_transfer_diameter_value": d_e * 1e3,
        "hydraulic_diameter": d_h * 1e3,
        "flow_area": area * 1e6,
        "friction_factor": friction_factor,
    }


def _mm(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Double-pipe exchanger: annulus film coefficient and pressure drop",
        version="1.0.0",
        summary=(
            "Annulus side of a double-pipe (hairpin) exchanger: equivalent diameters, film coefficient on the "
            "inner pipe by Gnielinski or Hausen, friction and return pressure drop for hairpins in series or "
            "in parallel banks, and the outside surface of the inner pipe."
        ),
        keywords=(
            "double pipe heat exchanger",
            "hairpin exchanger",
            "annulus heat transfer coefficient",
            "annulus equivalent diameter",
            "annulus pressure drop",
            "concentric pipe exchanger",
            "套管式换热器",
            "套管换热器",
            "环隙当量直径",
            "环隙传热系数",
            "环隙压降",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Total mass flow of the annulus stream.",
                unit="kg/s",
                symbol="ṁ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _mm("inner_pipe_outside_diameter", "Outside diameter of the inner pipe.", "D_1"),
            _mm("outer_pipe_inside_diameter", "Inside diameter of the outer pipe.", "D_2"),
            Param(
                "leg_length",
                "Effective heat transfer length of one straight leg; a hairpin has two legs.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("hairpins", "Total number of hairpins.", unit="1", symbol="N_h", whole=True, hard_min=1.0),
            Param(
                "heat_transfer_diameter",
                "Equivalent diameter for the film coefficient: heated_perimeter, (D_2² − D_1²)/D_1 as in Kern, "
                "or hydraulic, D_2 − D_1, the more cautious choice. No default.",
                kind="choice",
                choices=DIAMETERS,
            ),
            Param(
                "density",
                "Density of the annulus fluid at its mean temperature.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            VISCOSITY,
            SPECIFIC_HEAT,
            CONDUCTIVITY,
            ROUGHNESS,
            Param(
                "return_loss_coefficient",
                "Velocity heads lost by the annulus stream at each hairpin (entry, return and exit). No "
                "default: Kern allows 1; a design with side nozzles on every leg loses more.",
                unit="1",
                symbol="K_r",
                hard_min=0.0,
            ),
            Param(
                "parallel_streams",
                "Number of parallel banks the annulus stream is split over (optional; without it all hairpins "
                "are in series).",
                unit="1",
                symbol="n",
                whole=True,
                required=False,
                hard_min=1.0,
            ),
            WALL_VISCOSITY,
        ),
        outputs=(
            Output(
                "heat_transfer_coefficient",
                "Film coefficient of the annulus on the outside surface of the inner pipe.",
                "W/(m**2*K)",
                "h_o",
            ),
            Output("pressure_drop", "Friction and return losses of the annulus stream.", "kPa", "ΔP"),
            Output("friction_pressure_drop", "Friction in the straight legs.", "kPa", "ΔP_f"),
            Output("return_pressure_drop", "Losses at the hairpin returns.", "kPa", "ΔP_r"),
            Output("velocity", "Mean velocity in the annulus.", "m/s", "v"),
            Output("reynolds_number", "Reynolds number on the heat transfer diameter.", "1", "Re"),
            Output("nusselt_number", "Nusselt number on the heat transfer diameter.", "1", "Nu"),
            Output("surface_area", "Outside surface of the inner pipe in all hairpins.", "m**2", "A"),
            Output("reynolds_hydraulic", "Reynolds number on D_2 − D_1 (friction).", "1", "Re_h", intermediate=True),
            Output("prandtl_number", "Prandtl number of the fluid.", "1", "Pr", intermediate=True),
            Output(
                "heat_transfer_diameter_value",
                "Equivalent diameter used for the film coefficient.",
                "mm",
                "D_e",
                intermediate=True,
            ),
            Output("hydraulic_diameter", "D_2 − D_1.", "mm", "D_h", intermediate=True),
            Output("flow_area", "Cross section of the annulus.", "mm**2", "A_a", intermediate=True),
            Output("friction_factor", "Darcy friction factor (Churchill).", "1", "f", intermediate=True),
        ),
        formulas=(
            "A_a = π·(D_2² − D_1²)/4, G = ṁ/(n·A_a), v = G/ρ",
            "D_e = (D_2² − D_1²)/D_1 (heated perimeter) or D_2 − D_1 (hydraulic); D_h = D_2 − D_1",
            "Re = G·D_e/μ; Re ≥ 2300: Nu = Gnielinski with the smooth-tube f = (0.790·ln Re − 1.64)^(−2), times "
            "[1 + (D_e/L)^(2/3)]·(μ/μ_w)^0.14, L = one leg",
            "Re < 2300: Nu = [3.66 + 0.0668·Gz/(1 + 0.04·Gz^(2/3))]·(μ/μ_w)^0.14, Gz = Re·Pr·D_e/L; h_o = Nu·k/D_e",
            "ΔP_f = f·(2·L·N_h/n)/D_h·ρ·v²/2·(μ/μ_w)^(−m), f = f(G·D_h/μ, ε/D_h), m = 0.14 (0.25 laminar)",
            "ΔP_r = K_r·(N_h/n)·ρ·v²/2, ΔP = ΔP_f + ΔP_r",
        ),
        assumptions=(
            "Single-phase flow in a concentric annulus; heat is transferred at the inner pipe only, the outer "
            "pipe is insulated.",
            "Properties at the mean bulk temperature; equal split over the parallel banks.",
        ),
        limitations=(
            "The inner pipe side is a plain tube: use mechanical/V-9102 and mechanical/V-9103 with one tube "
            "and one pass per leg.",
            "No longitudinal fins on the inner pipe (their flow area and wetted perimeter change every "
            "diameter here), no multi-tube hairpins.",
        ),
        sources=(KERN, GNIELINSKI),
        related=("mechanical/V-9102", "mechanical/V-9103", "mechanical/V-9008", "mechanical/V-9002"),
        formula=_formula,
    )
)
