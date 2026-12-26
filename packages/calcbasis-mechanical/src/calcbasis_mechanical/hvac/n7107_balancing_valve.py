"""mechanical/N-7107 — balancing valve."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_WATER, MEASURES_WATER, scope_error
from ._hydronic import CHARACTERISTIC, FLOW, RANGEABILITY, valve_lift

CALC_ID = "mechanical/N-7107"


def _formula(v, ctx):
    needed = 316.0 * v["flow"] / math.sqrt(1000.0 * v["excess_pressure"])
    out = {"needed_coefficient": needed}
    if v["full_coefficient"] is None:
        return out
    share = needed / v["full_coefficient"]
    if share > 1.0 + 1e-9:
        raise scope_error(
            CALC_ID,
            "the chosen valve is too small: fully open it takes more than the excess pressure.",
            f"Choose a valve with a Kv of at least {needed:.3g}.",
        )
    share = min(share, 1.0)
    lift = valve_lift(share, v["characteristic"], v["rangeability"])
    if lift < 0.2:
        ctx.warn("valve_too_large", "The valve would work below 20 % opening. Choose a smaller one.")
    out["coefficient_share"] = share
    out["opening"] = 100.0 * lift
    out["open_loss"] = (316.0 * v["flow"] / v["full_coefficient"]) ** 2 / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Balancing valve: flow coefficient and opening for an excess pressure",
        version="1.0.0",
        summary=(
            "Flow coefficient Kv that a balancing valve needs to take the excess pressure of a loop at design "
            "flow, and the opening of a chosen valve."
        ),
        keywords=(
            "balancing valve",
            "Kv value",
            "valve opening",
            "static balancing",
            "throttling",
            "valve authority",
            "平衡阀",
            "流通能力",
            "阀门开度",
            "静态平衡阀",
            "平衡阀选型",
        ),
        inputs=(
            FLOW,
            Param(
                "excess_pressure",
                "Pressure that the valve has to take.",
                unit="kPa",
                symbol="ΔP_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "full_coefficient",
                "Kv of the chosen valve when fully open, in m³/h at 1 bar.",
                unit="1",
                symbol="K_vs",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            CHARACTERISTIC,
            RANGEABILITY,
        ),
        outputs=(
            Output("needed_coefficient", "Kv that the valve needs, in m³/h at 1 bar.", "1", "K_v"),
            Output("opening", "Opening of the chosen valve.", "percent", "l_v"),
            Output("coefficient_share", "Needed over full Kv.", "1", "φ"),
            Output("open_loss", "Loss of the chosen valve when fully open.", "kPa", "ΔP_o"),
        ),
        formulas=(
            "K_v = 316·G/√(1000·ΔP_v)",
            "φ = K_v/K_vs",
            "equal percentage: l_v = 100·(1 + ln φ/ln R_v)",
            "linear: l_v = 100·φ",
            "ΔP_o = (316·G/K_vs)²/1000",
        ),
        assumptions=(
            "Water of about 1000 kg/m³ in turbulent flow.",
            "The valve follows its ideal characteristic.",
        ),
        limitations=(
            "Use the curve or table of the maker for the setting; the opening here is a first value.",
            "A valve below about 20 % opening is too large: its setting is inaccurate and it may be noisy.",
            "Clause 5.9.16 of GB 50736 asks for a straight pipe of 5 diameters before and 2 after the valve.",
        ),
        sources=(
            MEASURES_WATER,
            GB_50736_WATER,
        ),
        related=(
            "mechanical/N-7104",
            "mechanical/N-7109",
            "mechanical/P-314",
        ),
        formula=_formula,
    )
)
