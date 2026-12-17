"""mechanical/V-9501 — heat transfer coefficient in a chevron plate heat exchanger channel (Martin)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9501"

MARTIN = Source(
    title="Martin, H., A theoretical approach to predict the performance of chevron-type plate heat "
    "exchangers, Chemical Engineering and Processing 35 (1996), 301-310; Martin, H., Economic optimization "
    "of compact heat exchangers, EF-Conference on Compact Heat Exchangers, Banff, 1999",
    license_status="method_cited",
    note="Darcy friction factor from 1/√f = cos φ/√(0.045·tan φ + 0.09·sin φ + f_0/cos φ) + (1 − cos φ)/√(3.8·f_1) "
    "on the Fanning basis (times 4 for Darcy), with f_0 = 16/Re, f_1 = 149/Re + 0.9625 below Re = 2000 and "
    "f_0 = (1.56·ln Re − 3)^(−2), f_1 = 9.75·Re^(−0.289) above; Nusselt number "
    "Nu = 0.122·Pr^(1/3)·(μ/μ_w)^(1/6)·(f·Re²·sin 2φ)^0.374. φ is the angle of the corrugations to the "
    "main flow direction; Re and Nu use the hydraulic diameter 2·b/Φ and the velocity in the channel "
    "cross-section b·w. The papers were not read; the equations are as coded in the open-source ht library "
    "(C. Bell, functions friction_plate_Martin_1999 and Nu_plate_Martin), whose documented examples "
    "(f = 0.78189 at Re = 20 000 and 45°; Nu = 30.4276 at Re = 2000, Pr = 0.7, 45°) are reproduced as "
    "verification cases. ht notes data for Re from 200 to 10 000 and angles up to 80°, and a jump at "
    "Re = 2000 that is in the correlation. The enlargement factor Φ of a sinusoidal corrugation is its arc "
    "length over its pitch, integrated numerically (1.16119 for an amplitude of 0.5 mm and a pitch of "
    "3.7 mm, as in the fluids library).",
)


def enlargement_factor(gap: float, pitch: float) -> float:
    """Developed length over projected length of a sine corrugation of height `gap` and wavelength `pitch`."""
    x = math.pi * gap / pitch  # 2·π·a/Λ with the amplitude a = gap/2
    n = 200
    total = 0.0
    for i in range(n + 1):
        weight = 1 if i in (0, n) else (4 if i % 2 else 2)
        total += weight * math.sqrt(1.0 + (x * math.cos(2.0 * math.pi * i / n)) ** 2)
    return total / (3.0 * n)


def friction_factor(reynolds: float, angle_deg: float) -> float:
    """Darcy friction factor of a chevron channel (Martin 1999)."""
    phi = math.radians(angle_deg)
    if reynolds < 2000.0:
        f0, f1 = 16.0 / reynolds, 149.0 / reynolds + 0.9625
    else:
        f0, f1 = (1.56 * math.log(reynolds) - 3.0) ** -2, 9.75 * reynolds**-0.289
    root = math.cos(phi) / math.sqrt(0.045 * math.tan(phi) + 0.09 * math.sin(phi) + f0 / math.cos(phi))
    root += (1.0 - math.cos(phi)) / math.sqrt(3.8 * f1)
    return 4.0 / (root * root)


def nusselt(reynolds: float, prandtl: float, angle_deg: float, viscosity_ratio: float = 1.0) -> float:
    f = friction_factor(reynolds, angle_deg)
    group = f * reynolds * reynolds * math.sin(2.0 * math.radians(angle_deg))
    return 0.122 * prandtl ** (1.0 / 3.0) * viscosity_ratio ** (1.0 / 6.0) * group**0.374


def channel_flow(v, ctx, calc_id: str) -> dict:
    """Velocity, hydraulic diameter, Reynolds number and friction factor of one channel."""
    gap, pitch, phi_e = v["channel_gap"], v["corrugation_pitch"], v["enlargement_factor"]
    if (pitch is None) == (phi_e is None):
        raise CalcError(
            "invalid_value",
            f"{calc_id}: give either enlargement_factor or corrugation_pitch.",
            hint="The enlargement factor is typically 1.15 to 1.25; with the pitch it is computed for a sine "
            "corrugation.",
        )
    if phi_e is None:
        phi_e = enlargement_factor(gap, pitch)
    d_h = 2.0 * gap / phi_e / 1e3  # m
    area = v["channel_count"] * gap * v["plate_width"] / 1e6  # m²
    velocity = v["mass_flow"] / (v["density"] * area)
    mu = v["viscosity"] / 1e3
    reynolds = v["density"] * velocity * d_h / mu
    angle = v["chevron_angle"]
    if not 200.0 <= reynolds <= 10000.0:
        ctx.warn(
            "outside_correlation_range",
            f"Re = {reynolds:.4g} is outside 200 to 10 000, the range of the data behind the correlation.",
        )
    return {
        "enlargement": phi_e,
        "hydraulic_diameter": d_h,
        "velocity": velocity,
        "reynolds": reynolds,
        "friction": friction_factor(reynolds, angle),
        "viscosity": mu,
    }


def _positive(name, text, unit, symbol, **kw):
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


MASS_FLOW = _positive("mass_flow", "Mass flow of this stream through the exchanger.", "kg/s", "ṁ")
CHANNEL_COUNT = Param(
    "channel_count",
    "Number of parallel channels this stream flows through in one pass: for a single-pass unit with N plates, "
    "about (N − 1)/2.",
    unit="1",
    symbol="N_c",
    whole=True,
    hard_min=1.0,
)
PLATE_WIDTH = _positive("plate_width", "Width of the corrugated area between the gaskets.", "mm", "w")
CHANNEL_GAP = _positive(
    "channel_gap",
    "Mean gap between two plates, equal to the pressing depth of the corrugation (plate pitch minus plate thickness).",
    "mm",
    "b",
    soft_min=1.5,
    soft_max=6.0,
    range_reason="Gasketed plate exchangers have pressing depths of about 2 to 5 mm.",
)
CHEVRON_ANGLE = Param(
    "chevron_angle",
    "Angle of the corrugations to the main flow direction (the long axis of the plate): about 30° for "
    "low-resistance plates, about 60° for high-resistance plates; the mean for a mixed pair. Some makers "
    "quote the angle to the horizontal, which is 90° minus this one. No default.",
    unit="deg",
    symbol="φ",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=85.0,
    soft_min=10.0,
    soft_max=80.0,
    range_reason="The correlation was fitted for angles up to 80°.",
)
ENLARGEMENT = Param(
    "enlargement_factor",
    "Developed plate area over projected area (give this or the corrugation pitch); typically 1.15 to 1.25.",
    symbol="Φ",
    required=False,
    hard_min=1.0,
    hard_max=2.0,
)
PITCH = Param(
    "corrugation_pitch",
    "Wavelength of the corrugation, crest to crest (give this or the enlargement factor).",
    unit="mm",
    symbol="Λ",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
DENSITY = _positive("density", "Density of the fluid at its mean temperature.", "kg/m**3", "ρ")
VISCOSITY = _positive("viscosity", "Dynamic viscosity at the mean temperature.", "mPa*s", "μ")


def _formula(v, ctx):
    flow = channel_flow(v, ctx, CALC_ID)
    mu = flow["viscosity"]
    prandtl = v["specific_heat"] * mu / v["conductivity"]
    wall = v["wall_viscosity"]
    ratio = 1.0 if wall is None else v["viscosity"] / wall
    nu = nusselt(flow["reynolds"], prandtl, v["chevron_angle"], ratio)
    return {
        "heat_transfer_coefficient": nu * v["conductivity"] / flow["hydraulic_diameter"],
        "nusselt_number": nu,
        "reynolds_number": flow["reynolds"],
        "prandtl_number": prandtl,
        "friction_factor": flow["friction"],
        "channel_velocity": flow["velocity"],
        "hydraulic_diameter": flow["hydraulic_diameter"] * 1e3,
        "enlargement_factor_used": flow["enlargement"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Plate heat exchanger film coefficient: chevron plates (Martin)",
        version="1.0.0",
        summary=(
            "Single-phase heat transfer coefficient in the channels of a gasketed or brazed chevron plate "
            "heat exchanger by Martin's correlation, from the flow, the plate geometry and the chevron "
            "angle, with the Reynolds number, friction factor and channel velocity."
        ),
        keywords=(
            "plate heat exchanger",
            "chevron plate",
            "herringbone plate",
            "gasketed plate exchanger",
            "PHE film coefficient",
            "Martin correlation",
            "chevron angle",
            "板式换热器",
            "人字形板",
            "板式换热器传热系数",
            "板片",
            "波纹板",
        ),
        inputs=(
            MASS_FLOW,
            CHANNEL_COUNT,
            PLATE_WIDTH,
            CHANNEL_GAP,
            CHEVRON_ANGLE,
            ENLARGEMENT,
            PITCH,
            DENSITY,
            VISCOSITY,
            _positive("conductivity", "Thermal conductivity of the fluid.", "W/(m*K)", "k"),
            _positive("specific_heat", "Specific heat of the fluid.", "J/(kg*K)", "c_p"),
            Param(
                "wall_viscosity",
                "Viscosity at the plate temperature (optional; applies the factor (μ/μ_w)^(1/6)).",
                unit="mPa*s",
                symbol="μ_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Film coefficient on the developed plate area.", "W/(m**2*K)", "h"),
            Output("nusselt_number", "Nusselt number h·d_h/k.", "", "Nu"),
            Output("reynolds_number", "Reynolds number ρ·u·d_h/μ.", "", "Re"),
            Output("friction_factor", "Darcy friction factor of the channel.", "", "f"),
            Output("channel_velocity", "Velocity in the channel cross-section b·w.", "m/s", "u"),
            Output("prandtl_number", "Prandtl number.", "", "Pr", intermediate=True),
            Output("hydraulic_diameter", "Hydraulic diameter 2·b/Φ.", "mm", "d_h", intermediate=True),
            Output("enlargement_factor_used", "Enlargement factor used.", "", "Φ", intermediate=True),
        ),
        formulas=(
            "u = ṁ/(ρ·N_c·b·w);  d_h = 2·b/Φ;  Re = ρ·u·d_h/μ",
            "1/√(f/4) = cos φ/√(0.045·tan φ + 0.09·sin φ + f_0/cos φ) + (1 − cos φ)/√(3.8·f_1)",
            "Nu = 0.122·Pr^(1/3)·(μ/μ_w)^(1/6)·(f·Re²·sin 2φ)^0.374",
            "h = Nu·k/d_h",
        ),
        assumptions=(
            "Single-phase flow, evenly distributed over the channels and across the plate width.",
            "Sinusoidal chevron corrugations; both plates of a channel have the stated (or mean) angle.",
        ),
        limitations=(
            "A generalised correlation: real plates differ by ±20 % and more, and makers rate their plates "
            "from their own tests. Use it for checking and preliminary sizing.",
            "Not for two-phase flow, for wide-gap or free-flow plates, or for Reynolds numbers far outside "
            "200 to 10 000.",
        ),
        sources=(MARTIN,),
        related=("mechanical/V-9502", "mechanical/V-9008", "mechanical/V-9006"),
        formula=_formula,
    )
)
