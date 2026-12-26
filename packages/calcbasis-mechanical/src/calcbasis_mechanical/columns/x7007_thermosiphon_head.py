"""mechanical/X-7007 — thermosiphon reboiler circulation."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-7007"


BALANCE = own(
    "Natural circulation of a reboiler",
    "Weight of the liquid column against that of a homogeneous mixture and its friction.",
)
GRAVITY = 9.80665


def _formula(v, ctx):
    dense, light = v["liquid_density"], v["vapor_density"]
    if light >= dense:
        raise value_error(CALC_ID, "the liquid must be denser than the vapour.", "Check the densities.")
    swell = dense / light - 1.0

    def drive(x: float) -> float:
        a = x * swell
        tubes = v["tube_length"] * (math.log1p(a) / a if a > 1e-12 else 1.0)
        return GRAVITY * dense * (v["liquid_head"] - tubes - v["riser_height"] / (1.0 + a)) / 1000.0

    def rest(x: float) -> float:
        a = x * swell
        friction = v["inlet_loss"] + v["tube_loss"] * (1.0 + 0.5 * a) + v["outlet_loss"] * (1.0 + a)
        return drive(x) - friction * (v["vapor_flow"] / (x * v["reference_flow"])) ** 2

    if rest(1.0) <= 0.0:
        raise scope_error(
            CALC_ID, "the liquid head cannot drive this vapour through.", "Raise the level or lower the losses."
        )
    share = math.exp(bisect(lambda z: rest(math.exp(z)), -30.0, 0.0))
    a = share * swell
    if share > 0.3:
        ctx.warn("high_vapor_share", "More than 30 % leaves as vapour: raise the liquid head or widen the lines.")
    if drive(share) > 0.0 and v["liquid_head"] < 0.5 * v["tube_length"]:
        ctx.warn("low_level", "The level is below half of the tubes: they can run dry at the top.")
    return {
        "vapor_share": 100.0 * share,
        "circulation": v["vapor_flow"] / share,
        "circulation_ratio": 1.0 / share - 1.0,
        "driving_pressure": drive(share),
        "outlet_density": dense / (1.0 + a),
        "void_share": 100.0 * share * (1.0 + swell) / (1.0 + a),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thermosiphon reboiler: circulation and vapour share from the liquid head",
        version="1.0.0",
        summary=(
            "Circulation of a vertical thermosiphon reboiler from the balance of the liquid head against the "
            "lighter mixture in tubes and riser and the friction, with the vapour share at the outlet."
        ),
        keywords=(
            "thermosiphon reboiler",
            "thermosyphon circulation",
            "reboiler elevation",
            "natural circulation reboiler",
            "vapor fraction reboiler outlet",
            "热虹吸 再沸器",
            "热虹吸式再沸器",
            "再沸器 安装高度",
            "再沸器 汽化率",
            "循环倍率 再沸器",
        ),
        inputs=(
            positive("vapor_flow", "Vapour that the reboiler makes.", "kg/h", "m_v"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive("vapor_density", "Density of the vapour.", "kg/m**3", "ρ_v"),
            positive("liquid_head", "Level in the column above the lower end of the tubes.", "m", "H_l"),
            positive("tube_length", "Length of the vertical tubes.", "m", "L_t"),
            Param(
                "riser_height",
                "Height from the upper end of the tubes to the return nozzle.",
                unit="m",
                symbol="H_r",
                hard_min=0.0,
                default=0.0,
                default_reason="nozzle at the top of the tubes",
            ),
            positive(
                "reference_flow",
                "Circulation for which the friction losses below were worked out, as liquid only.",
                "kg/h",
                "m_r",
            ),
            Param(
                "inlet_loss", "Friction loss of the inlet line at this flow.", unit="kPa", symbol="Δp_1", hard_min=0.0
            ),
            positive("tube_loss", "Friction loss of the tubes at this flow, as liquid only.", "kPa", "Δp_2"),
            Param(
                "outlet_loss",
                "Friction loss of the outlet line at this flow, as liquid only.",
                unit="kPa",
                symbol="Δp_3",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
        ),
        outputs=(
            Output("vapor_share", "Mass share of vapour at the outlet.", "%", "x_o"),
            Output("circulation", "Circulation through the reboiler.", "kg/h", "m_c"),
            Output("circulation_ratio", "Liquid that returns for each kilogram of vapour.", "1", "r_c"),
            Output("driving_pressure", "Liquid head less the weight of the mixture.", "kPa", "Δp_H"),
            Output("outlet_density", "Density of the mixture at the outlet.", "kg/m**3", "ρ_o"),
            Output("void_share", "Share of the outlet volume that is vapour.", "%", "ε_o"),
        ),
        formulas=(
            "B = ρ_l/ρ_v − 1, m_c = m_v/x_o",
            "ρ_o = ρ_l/(1 + x_o·B), ρ_t = ρ_l·ln(1 + x_o·B)/(x_o·B)",
            "Δp_H = g·(ρ_l·H_l − ρ_t·L_t − ρ_o·H_r)",
            "Δp_H = [Δp_1 + Δp_2·(1 + x_o·B/2) + Δp_3·(1 + x_o·B)]·(m_c/m_r)²",
            "r_c = 1/x_o − 1, ε_o = 100·x_o·(1 + B)/(1 + x_o·B)",
        ),
        assumptions=(
            (
                "Vapour and liquid flow at the same speed (homogeneous mixture), and the vapour forms evenly along "
                "the whole tube."
            ),
            (
                "Friction grows with the square of the flow and with the volume of the mixture. The change of "
                "momentum is left out."
            ),
        ),
        limitations=(
            (
                "For a first layout. Liquid that enters below its boiling point, which it does under its own head, "
                "heats up first and shortens the boiling part."
            ),
            (
                "A vapour share above some 30 % at the outlet risks dry tubes and an unsteady flow. The heat transfer "
                "needs its own design."
            ),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/X-7001",
            "mechanical/X-7003",
            "mechanical/V-9306",
            "mechanical/X-7101",
        ),
        formula=_formula,
    )
)
