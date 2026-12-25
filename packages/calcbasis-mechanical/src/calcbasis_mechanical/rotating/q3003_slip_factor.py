"""mechanical/Q-3003 — slip factor of a radial impeller by three methods."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SLIP_NASA, STODOLA, G, scope_error

CALC_ID = "mechanical/Q-3003"


def _formula(v, ctx):
    count = v["blades"]
    sine = math.sin(math.radians(v["blade_angle"]))
    limit = math.exp(-8.16 * sine / count)
    factor = 1.0
    if v["radius_ratio"] is not None and v["radius_ratio"] > limit:
        factor = 1.0 - ((v["radius_ratio"] - limit) / (1.0 - limit)) ** 3
        ctx.warn("long_radius", "The blades are short for their number: Wiesner's slip factor is lowered.")
    wiesner = factor * (1.0 - math.sqrt(sine) / count**0.7)
    out = {
        "wiesner": wiesner,
        "stodola": 1.0 - math.pi * sine / count,
        "limiting_ratio": limit,
        "radius_correction": factor,
    }
    if v["blade_angle"] == 90.0:
        out["stanitz"] = 1.0 - 1.98 / count
    if v["tip_speed"] is not None:
        if v["meridional_velocity"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: the head needs meridional_velocity.", hint="Give both velocities."
            )
        swirl = wiesner * v["tip_speed"]
        if v["blade_angle"] < 90.0:
            swirl -= v["meridional_velocity"] / math.tan(math.radians(v["blade_angle"]))
        if swirl <= 0.0:
            raise scope_error(
                CALC_ID, "the impeller gives no head at this flow.", "Check the velocities and the blade angle."
            )
        out["tangential_velocity"] = swirl
        out["theoretical_head"] = v["tip_speed"] * swirl / G
    if v["wanted_slip_factor"] is not None:
        needed = (math.sqrt(sine) / (1.0 - v["wanted_slip_factor"])) ** (1.0 / 0.7)
        out["needed_blades"] = math.ceil(needed * (1.0 - 1e-12))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slip factor of a radial impeller by three methods",
        version="1.0.0",
        summary="Slip factor of a pump, fan or compressor impeller from the blade number and the outlet angle after Stodola, Stanitz and Wiesner, with the radius limit of Wiesner, the swirl and the head that follow, and the blades that a wanted slip factor needs.",
        keywords=(
            "slip factor",
            "Wiesner",
            "Stodola",
            "Stanitz",
            "number of blades",
            "impeller outlet",
            "滑移系数",
            "威斯纳",
            "斯托道拉",
            "斯坦尼茨",
            "叶片数",
            "有限叶片",
        ),
        inputs=(
            Param("blades", "Number of blades at the outlet.", symbol="Z", hard_min=4.0, hard_max=60.0, whole=True),
            Param(
                "blade_angle",
                "Blade angle at the outlet, from the tangential direction. Radial blades have 90°.",
                unit="deg",
                symbol="β",
                hard_min=5.0,
                hard_max=90.0,
            ),
            Param(
                "radius_ratio",
                "Mean radius of the leading edges over the outlet radius.",
                symbol="ε",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.95,
            ),
            Param(
                "tip_speed",
                "Tip speed.",
                unit="m/s",
                symbol="u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=700.0,
            ),
            Param(
                "meridional_velocity",
                "Meridional velocity at the outlet.",
                unit="m/s",
                symbol="c_m",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "wanted_slip_factor",
                "Slip factor for which the blades are to be counted.",
                symbol="σ_w",
                required=False,
                hard_min=0.5,
                hard_max=0.97,
            ),
        ),
        outputs=(
            Output("wiesner", "Slip factor after Wiesner.", "1", "σ_W"),
            Output("stodola", "Slip factor after Stodola.", "1", "σ_S"),
            Output("stanitz", "Slip factor after Stanitz, only for radial blades.", "1", "σ_T"),
            Output("limiting_ratio", "Radius ratio above which Wiesner's value falls.", "1", "ε_lim"),
            Output("radius_correction", "Factor for long inner radii.", "1", "k"),
            Output("tangential_velocity", "Tangential velocity at the outlet, with Wiesner's value.", "m/s", "c_u"),
            Output("theoretical_head", "Theoretical head without swirl at the inlet.", "m", "H_th"),
            Output(
                "needed_blades",
                "Least number of blades for the wanted slip factor, without the radius limit.",
                "1",
                "Z_w",
            ),
        ),
        formulas=(
            "σ_W = k·(1 − √(sin β)/Z^0.7)",
            "ε_lim = exp(−8.16·sin β/Z), k = 1 − [(ε − ε_lim)/(1 − ε_lim)]³ for ε > ε_lim",
            "σ_S = 1 − π·sin β/Z, σ_T = 1 − 1.98/Z",
            "c_u = σ_W·u − c_m/tan β, H_th = u·c_u/g",
        ),
        assumptions=(
            "The flow near the best point is looked at, without a large separated zone.",
            "Splitter blades count as blades when they are long.",
            "The slip factor lowers the tip speed term, c_u = σ·u − c_m/tan β.",
        ),
        limitations=(
            "The methods are fits or models and differ by several per cent; tests of a similar impeller are better.",
            "Stanitz holds only for radial blades and is left out for others.",
            "Forward curved blades and mixed flow impellers are not covered.",
        ),
        sources=(
            SLIP_NASA,
            STODOLA,
        ),
        related=(
            "mechanical/Q-3002",
            "mechanical/Q-7301",
            "mechanical/Q-3005",
        ),
        formula=_formula,
    )
)
