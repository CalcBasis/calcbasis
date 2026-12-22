"""mechanical/V-9102 — tube-side film coefficient of a tubular exchanger (laminar to turbulent)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p808_fluid_temperature_drop import SPECIFIC_HEAT

CALC_ID = "mechanical/V-9102"

GNIELINSKI = Source(
    title="Gnielinski (1976) correlation for transitional and turbulent flow in tubes, with the entry-length factor",
    license_status="method_cited",
    note="Nu = (f/8)·(Re − 1000)·Pr/(1 + 12.7·√(f/8)·(Pr^(2/3) − 1)) with f = (0.790·ln Re − 1.64)⁻², stated for "
    "2300 ≤ Re ≤ 5·10⁶ and 0.5 < Pr ≤ 2000; the mean value over a tube of length L is higher by the factor "
    "1 + (d_i/L)^(2/3). The correlation was compared with the open-source ht library (turbulent_Gnielinski) on "
    "2026-12-17. The entry factor is restated from memory of the usual presentation (VDI Heat Atlas); the same "
    "factor is in Hausen's relation in the ht documentation. The paper and the Atlas were not read.",
    url="https://ht.readthedocs.io/en/release/ht.conv_internal.html",
)
SIEDER_TATE = Source(
    title="Sieder, E. N., and Tate, G. E., Heat transfer and pressure drop of liquids in tubes, Industrial and "
    "Engineering Chemistry 28 (1936), 1429-1435",
    license_status="method_cited",
    note="Viscosity correction (μ/μ_w)^0.14 for the change of viscosity between bulk and wall; turbulent "
    "relation Nu = 0.027·Re^0.8·Pr^(1/3)·(μ/μ_w)^0.14 (for Re above 10 000); laminar entry relation "
    "Nu = 1.86·(Re·Pr·d_i/L)^(1/3)·(μ/μ_w)^0.14. Both are given here as comparison values. Formulas as in the "
    "documentation of the ht library (turbulent_Sieder_Tate, laminar_entry_Seider_Tate), read on 2026-12-17; "
    "the paper was not read.",
    url="https://ht.readthedocs.io/en/release/ht.conv_internal.html",
)
HAUSEN = Source(
    title="Hausen's relation for laminar flow in a tube with a developing temperature profile, constant wall "
    "temperature",
    license_status="method_cited",
    note="Nu = 3.66 + 0.0668·Gz/(1 + 0.04·Gz^(2/3)) with Gz = Re·Pr·d_i/L; it tends to 3.66 for a long tube. "
    "Formula as in the documentation of the ht library (laminar_entry_thermal_Hausen), read on 2026-12-17; "
    "Hausen's paper was not read.",
    url="https://ht.readthedocs.io/en/release/ht.conv_internal.html",
)

MASS_FLOW = Param(
    "mass_flow", "Mass flow on the tube side.", unit="kg/s", symbol="ṁ", hard_min=0.0, hard_min_exclusive=True
)
TUBE_OD = Param(
    "tube_outside_diameter",
    "Outside diameter of the tubes.",
    unit="mm",
    symbol="d_o",
    hard_min=0.0,
    hard_min_exclusive=True,
)
TUBE_WALL = Param(
    "tube_wall_thickness",
    "Wall thickness of the tubes.",
    unit="mm",
    symbol="s",
    hard_min=0.0,
    hard_min_exclusive=True,
)
TUBE_COUNT = Param(
    "tube_count", "Total number of tubes in the bundle.", unit="1", symbol="N_t", whole=True, hard_min=1.0
)
TUBE_PASSES = Param(
    "tube_passes",
    "Number of tube passes (1, 2, 4, 6 ...). No default.",
    unit="1",
    symbol="N_p",
    whole=True,
    hard_min=1.0,
    hard_max=16.0,
)
VISCOSITY = Param(
    "dynamic_viscosity",
    "Dynamic viscosity of the fluid at its mean (bulk) temperature.",
    unit="mPa*s",
    symbol="μ",
    hard_min=0.0,
    hard_min_exclusive=True,
)
WALL_VISCOSITY = Param(
    "wall_viscosity",
    "Dynamic viscosity of the fluid at the wall temperature (optional; gives the viscosity correction).",
    unit="mPa*s",
    symbol="μ_w",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
CONDUCTIVITY = Param(
    "thermal_conductivity",
    "Thermal conductivity of the fluid at its mean temperature.",
    unit="W/(m*K)",
    symbol="k",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def tube_flow(v, calc_id: str) -> tuple[float, float, float]:
    """(inside diameter in m, mass velocity in kg/(m²·s), tubes per pass) of the tube side."""
    d_o, wall = v["tube_outside_diameter"], v["tube_wall_thickness"]
    d_i = d_o - 2.0 * wall
    if d_i <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the wall thickness of {wall:g} mm leaves no bore in a tube of {d_o:g} mm.",
            hint="tube_wall_thickness is one wall, not twice the wall.",
        )
    tubes, passes = v["tube_count"], v["tube_passes"]
    if passes > tubes:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: {passes:g} passes need at least as many tubes; {tubes:g} were given.",
            hint="tube_count is the total number of tubes in the bundle.",
        )
    per_pass = tubes / passes
    d = d_i / 1e3
    return d, v["mass_flow"] / (per_pass * math.pi * d * d / 4.0), per_pass


def viscosity_ratio(v) -> float:
    """μ/μ_w, or 1 without a wall viscosity."""
    return 1.0 if v["wall_viscosity"] is None else v["dynamic_viscosity"] / v["wall_viscosity"]


def _formula(v, ctx):
    d, flux, _ = tube_flow(v, CALC_ID)
    mu = v["dynamic_viscosity"] * 1e-3
    k = v["thermal_conductivity"]
    reynolds = flux * d / mu
    prandtl = v["specific_heat"] * mu / k
    phi = viscosity_ratio(v) ** 0.14
    length = v["tube_length"]
    out = {
        "reynolds_number": reynolds,
        "prandtl_number": prandtl,
        "mass_velocity": flux,
        "viscosity_correction": phi,
        "inside_diameter": d * 1e3,
    }
    if reynolds < 2300.0:
        if length is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: laminar flow (Re = {reynolds:.4g}) needs tube_length.",
                hint="In laminar flow the coefficient depends on the heated length of one pass.",
            )
        graetz = reynolds * prandtl * d / length
        nusselt = (3.66 + 0.0668 * graetz / (1.0 + 0.04 * graetz ** (2.0 / 3.0))) * phi
        out["graetz_number"] = graetz
        out["nusselt_sieder_tate"] = 1.86 * graetz ** (1.0 / 3.0) * phi
        ctx.warn(
            "laminar_flow",
            f"Re = {reynolds:.4g}: laminar flow. The value is Hausen's mean over one pass at constant wall "
            "temperature; natural convection in the tube can raise it, and the profile is assumed to start "
            "anew in each pass.",
        )
    else:
        f = (0.790 * math.log(reynolds) - 1.64) ** -2
        nusselt = (f / 8.0) * (reynolds - 1000.0) * prandtl
        nusselt /= 1.0 + 12.7 * math.sqrt(f / 8.0) * (prandtl ** (2.0 / 3.0) - 1.0)
        entry = 1.0 if length is None else 1.0 + (d / length) ** (2.0 / 3.0)
        nusselt *= entry * phi
        out["entry_factor"] = entry
        out["friction_factor"] = f
        if reynolds < 10000.0:
            ctx.warn(
                "transitional_flow",
                f"Re = {reynolds:.4g} is between 2300 and 10 000: the flow is not fully turbulent and the "
                "coefficient is uncertain, below 4000 by a factor of two or more. A higher velocity (more "
                "passes) gives a firmer design.",
            )
        else:
            out["nusselt_sieder_tate"] = 0.027 * reynolds**0.8 * prandtl ** (1.0 / 3.0) * phi
    if not 0.5 < prandtl <= 2000.0:
        ctx.warn(
            "prandtl_outside_range",
            f"Pr = {prandtl:.3g} is outside 0.5 to 2000; liquid metals and very viscous liquids need other "
            "correlations.",
        )
    h = nusselt * k / d
    out["nusselt_number"] = nusselt
    out["heat_transfer_coefficient"] = h
    out["coefficient_outside_basis"] = h * d * 1e3 / v["tube_outside_diameter"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tube-side film coefficient (laminar, transitional and turbulent)",
        version="1.0.0",
        summary=(
            "Heat transfer coefficient inside the tubes of a tubular exchanger from the flow, the bundle and "
            "the fluid properties: Gnielinski with the entry factor for Re from 2300, Hausen for laminar "
            "flow, the Sieder-Tate viscosity correction, and the Sieder-Tate value for comparison."
        ),
        keywords=(
            "tube side heat transfer coefficient",
            "tube side film coefficient",
            "Gnielinski",
            "Sieder-Tate",
            "Hausen",
            "inside coefficient",
            "Nusselt number tube",
            "管程膜系数",
            "管内传热系数",
            "管程给热系数",
            "管内对流换热",
            "粘度修正",
        ),
        inputs=(
            MASS_FLOW,
            TUBE_OD,
            TUBE_WALL,
            TUBE_COUNT,
            TUBE_PASSES,
            Param(
                "tube_length",
                "Length of one tube pass (optional in turbulent flow, where it gives the entry factor; "
                "needed in laminar flow).",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            VISCOSITY,
            SPECIFIC_HEAT,
            CONDUCTIVITY,
            WALL_VISCOSITY,
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Film coefficient on the inside surface.", "W/(m**2*K)", "h_i"),
            Output(
                "coefficient_outside_basis",
                "The same coefficient referred to the outside surface, h_i·d_i/d_o.",
                "W/(m**2*K)",
                "h_io",
            ),
            Output("nusselt_number", "Nusselt number on the inside diameter.", "1", "Nu"),
            Output("reynolds_number", "Reynolds number in the tubes.", "1", "Re"),
            Output("prandtl_number", "Prandtl number of the fluid.", "1", "Pr"),
            Output(
                "nusselt_sieder_tate",
                "Sieder-Tate Nusselt number for comparison (turbulent from Re 10 000, or laminar entry).",
                "1",
                "Nu_ST",
            ),
            Output("mass_velocity", "Mass flow per unit flow area.", "kg/(m**2*s)", "G", intermediate=True),
            Output("viscosity_correction", "(μ/μ_w)^0.14.", "1", "φ", intermediate=True),
            Output("entry_factor", "1 + (d_i/L)^(2/3) (Re from 2300).", "1", "K_L", intermediate=True),
            Output("friction_factor", "Smooth-tube friction factor in Gnielinski.", "1", "f", intermediate=True),
            Output("graetz_number", "Re·Pr·d_i/L (laminar).", "1", "Gz", intermediate=True),
            Output("inside_diameter", "Inside diameter of the tubes.", "mm", "d_i", intermediate=True),
        ),
        formulas=(
            "Re = G·d_i/μ, G = ṁ·N_p/(N_t·π·d_i²/4), Pr = c_p·μ/k",
            "Nu = (f/8)·(Re − 1000)·Pr/[1 + 12.7·√(f/8)·(Pr^(2/3) − 1)]·[1 + (d_i/L)^(2/3)]·φ, "
            "f = (0.790·ln Re − 1.64)^(−2)   (Re ≥ 2300)",
            "Nu = [3.66 + 0.0668·Gz/(1 + 0.04·Gz^(2/3))]·φ, Gz = Re·Pr·d_i/L   (Re < 2300)",
            "φ = (μ/μ_w)^0.14; without L the entry factor [1 + (d_i/L)^(2/3)] is 1",
            "h_i = Nu·k/d_i, h_io = h_i·d_i/d_o",
        ),
        assumptions=(
            "Single-phase flow divided equally over the tubes of a pass; properties at the mean bulk "
            "temperature, the wall viscosity at the mean wall temperature.",
            "Smooth tubes. Laminar value for constant wall temperature with the temperature profile "
            "starting at the inlet of each pass.",
        ),
        limitations=(
            "Between Re 2300 and 10 000 the result is uncertain; exchangers are best designed outside this range.",
            "No natural convection in laminar flow, no boiling or condensation, no enhanced tubes or inserts.",
        ),
        sources=(GNIELINSKI, HAUSEN, SIEDER_TATE),
        related=("mechanical/V-9101", "mechanical/V-9103", "mechanical/V-9008", "mechanical/P-813"),
        formula=_formula,
    )
)
