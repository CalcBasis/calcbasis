"""mechanical/U-6105 — monolith catalyst."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import nonnegative, own, positive, scope_error

CALC_ID = "mechanical/U-6105"


FRICTION = {"square": 14.227, "round": 16.0}
TRANSFER = {"square": 2.976, "round": 3.657}


def _formula(v, ctx):
    pitch = 10.0 / math.sqrt(v["cell_density"])
    width = pitch - v["wall_thickness"]
    if width <= 0.0:
        raise scope_error(CALC_ID, "the walls are thicker than the distance of the channels.", "Check wall_thickness.")
    share = (width / pitch) ** 2 * (1.0 if v["channel"] == "square" else math.pi / 4.0)
    d, mu = width / 1000.0, v["viscosity"] / 1000.0
    speed = v["velocity"] / share
    reynolds = v["density"] * speed * d / mu
    if reynolds > 2300.0:
        raise scope_error(CALC_ID, f"the flow is not laminar at Re = {reynolds:.4g}.", "Re must stay below 2300.")
    surface = 4.0 * share / d
    out = {
        "open_area": share,
        "channel_width": width,
        "surface": surface,
        "channel_velocity": speed,
        "reynolds": reynolds,
        "pressure_loss": 2.0 * FRICTION[v["channel"]] * mu * speed * v["length"] / d**2,
        "entrance_length": 50.0 * reynolds * d,
    }
    if v["diffusivity"] is not None:
        k = TRANSFER[v["channel"]] * v["diffusivity"] / 1e4 / d
        units = k * surface * v["length"] / v["velocity"]
        out |= {"transfer_coefficient": k, "transfer_units": units, "conversion": -math.expm1(-units)}
    if out["entrance_length"] > 100.0 * v["length"]:
        ctx.warn("short_channels", "The entrance is longer than a tenth of the channels: the pressure loss is higher.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Honeycomb monolith catalyst: surface, pressure loss and conversion limited by mass transfer",
        version="1.0.0",
        summary=(
            "Open area, surface per volume and hydraulic diameter of a honeycomb monolith from its cell density "
            "and wall, the laminar pressure loss, and the highest conversion that mass transfer to the wall "
            "allows."
        ),
        keywords=(
            "monolith catalyst",
            "honeycomb catalyst",
            "cell density cpsi",
            "geometric surface area",
            "open frontal area",
            "monolith pressure drop",
            "整体式催化剂",
            "蜂窝催化剂",
            "孔密度",
            "开孔率",
            "几何比表面积",
            "蜂窝载体压降",
        ),
        inputs=(
            Param(
                "channel",
                "Form of the channels.",
                kind="choice",
                choices=("square", "round"),
                default="square",
                default_reason="usual for ceramic honeycombs",
            ),
            positive("cell_density", "Channels per area of the front. 1 cpsi is 0.155 per cm².", "1/cm**2", "n_c"),
            nonnegative("wall_thickness", "Thickness of the wall between two channels, with the coating.", "mm", "δ_w"),
            positive("length", "Length of the monolith.", "m", "L"),
            positive(
                "velocity",
                "Velocity of the gas in front of the monolith, at the mean temperature and pressure in it.",
                "m/s",
                "u_f",
            ),
            positive("density", "Density of the gas.", "kg/m**3", "ρ"),
            positive("viscosity", "Viscosity of the gas.", "mPa*s", "μ"),
            positive("diffusivity", "Diffusivity of the reactant in the gas.", "cm**2/s", "D_g", required=False),
        ),
        outputs=(
            Output("open_area", "Open share of the front.", "1", "ε_o"),
            Output("channel_width", "Width or diameter of a channel.", "mm", "d_h"),
            Output("surface", "Surface of the channels per volume of monolith.", "m**2/m**3", "a_v"),
            Output("channel_velocity", "Velocity in the channels.", "m/s", "u_c"),
            Output("reynolds", "Reynolds number in a channel.", "1", "Re"),
            Output("pressure_loss", "Pressure loss of the channels.", "Pa", "Δ p"),
            Output("transfer_coefficient", "Mass transfer coefficient to the wall.", "m/s", "k_m"),
            Output("transfer_units", "Number of transfer units.", "1", "N_t"),
            Output("conversion", "Highest conversion: every molecule that reaches the wall reacts.", "1", "X_m"),
            Output("entrance_length", "Length over which the profile of the velocity forms.", "mm", "L_e"),
        ),
        formulas=(
            "p_c = 1/√n_c, d_h = p_c − δ_w",
            "square: ε_o = d_h²·n_c; round: ε_o = π·d_h²·n_c/4",
            "a_v = 4·ε_o/d_h, u_c = u_f/ε_o, Re = ρ·u_c·d_h/μ",
            "Δp = 2·c_f·μ·u_c·L/d_h², c_f = 14.227 (square), 16 (round)",
            "k_m = c_s·D_g/d_h, c_s = 2.976 (square), 3.657 (round)",
            "N_t = k_m·a_v·L/u_f, X_m = 1 − exp(−N_t)",
        ),
        assumptions=(
            "Laminar flow with formed profiles, the same flow in all channels, constant temperature and density.",
            "The reactant is thin in the gas and vanishes at the wall.",
        ),
        limitations=(
            (
                "The entrance adds to the pressure loss and to the mass transfer; both are left out. That makes the "
                "conversion too low, but also the pressure loss, for short monoliths."
            ),
            "Losses at the inlet and outlet of the monolith come on top.",
            "A slow reaction or diffusion in the coating makes the conversion lower.",
        ),
        sources=(
            own(
                "Laminar flow in long channels",
                "Friction and transfer to the wall of a square and a round channel are the first terms of the solution of the flow and the diffusion equation, computed anew for this calculation: 14.227 and 2.976, 16 and 3.657.",
            ),
        ),
        related=(
            "mechanical/U-6012",
            "mechanical/H-3104",
            "mechanical/U-9201",
            "mechanical/U-9208",
        ),
        formula=_formula,
    )
)
