"""mechanical/X-2211 — solvent exchange at constant level."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, inner_fraction, one_of, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2211"


CONSTANT_LEVEL = own(
    "Balance of the old solvent at constant volume",
    "Derived by integration of the balance of the old solvent for one ideal stage. With volume shares the molar "
    "volumes of the two solvents drop out.",
)


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "end_share", "fed_volume")
    a, start, level = v["relative_volatility"], v["start_share"], v["level_volume"]

    def need(end):
        return (1.0 - 1.0 / a) * (start - end) + math.log(start / end) / a

    if name == "end_share":
        end = v["end_share"]
        if end >= start:
            raise value_error(CALC_ID, "the share of the old solvent must fall.", "Check start_share and end_share.")
    else:
        # The share is searched on a logarithmic scale, since it can become very small.
        ratio, log_start = v["fed_volume"] / level, math.log(start)
        if ratio > need(math.exp(log_start - 600.0)):
            raise scope_error(CALC_ID, "nothing of the old solvent would be left.", "Check the volumes.")
        end = math.exp(-bisect(lambda s: need(math.exp(-s)) - ratio, -log_start, 600.0 - log_start))
    ratio = need(end)
    out = {
        "solvent_volume": ratio * level,
        "volume_ratio": ratio,
        "final_share": end,
        "removed_share": 1.0 - end / start,
        "distillate_share": (start - end) / ratio,
    }
    if v["density"] is not None:
        out["solvent_mass"] = ratio * level * v["density"] / 1000.0
    if a < 1.0:
        ctx.warn("heavy_solvent", "The old solvent is the less volatile one: this swap wastes much new solvent.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solvent swap by distillation at constant level: new solvent needed",
        version="1.0.0",
        summary=(
            "Volume of new solvent that has to be fed to a boiling vessel at constant level until the old solvent "
            "has fallen to a wanted share, or the share left after a given volume."
        ),
        keywords=(
            "constant level distillation",
            "constant volume solvent switch",
            "solvent exchange batch still",
            "azeotropic solvent replacement",
            "put and take distillation",
            "residual solvent after swap",
            "溶剂置换",
            "恒液位蒸馏",
            "溶剂替换用量",
            "带水剂",
            "换溶剂蒸馏",
            "残留溶剂",
        ),
        inputs=(
            positive("level_volume", "Volume of solvent in the vessel, kept constant.", "L", "V"),
            positive(
                "relative_volatility", "Volatility of the old solvent relative to the new one.", "1", "α", hard_max=1e6
            ),
            Param(
                "start_share",
                "Volume share of the old solvent at the start.",
                symbol="φ_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=1.0,
                default_reason="only the old solvent",
            ),
            inner_fraction("end_share", "Volume share of the old solvent wanted at the end.", "φ_1", required=False),
            positive("fed_volume", "Volume of new solvent that is fed.", "L", "V_f", required=False),
            positive("density", "Density of the new solvent, for its mass.", "kg/m**3", "ρ", required=False),
        ),
        outputs=(
            Output("solvent_volume", "Volume of new solvent fed, equal to the volume distilled off.", "L", "V_n"),
            Output("volume_ratio", "This volume over that in the vessel.", "1", "r_V"),
            Output("final_share", "Volume share of the old solvent at the end.", "1", "φ_e"),
            Output("removed_share", "Share of the old solvent that was distilled off.", "1", "φ_r"),
            Output("distillate_share", "Volume share of the old solvent in the collected distillate.", "1", "φ_d"),
            Output("solvent_mass", "Mass of new solvent fed.", "kg", "m_n"),
        ),
        formulas=(
            "r_V = (1 − 1/α)·(φ_0 − φ_e) + ln(φ_0/φ_e)/α",
            "V_n = r_V·V, m_n = V_n·ρ",
            "φ_e = φ_1, or the root of the first equation for r_V = V_f/V",
            "φ_r = 1 − φ_e/φ_0, φ_d = (φ_0 − φ_e)/r_V",
        ),
        assumptions=(
            "One ideal stage: the vapour that leaves is in equilibrium with a well mixed liquid.",
            (
                "The volatility is constant, the volumes of the two solvents add up, and the dissolved product "
                "neither boils nor changes the volatility."
            ),
            "As much new solvent is fed as liquid is distilled off, by volume.",
        ),
        limitations=(
            (
                "Near an azeotrope the volatility falls to 1 and below: then take the lowest value on the way, or "
                "work in steps."
            ),
            (
                "If the old solvent boils higher than the new one (volatility below 1), the swap takes several times "
                "the volume; another way is better."
            ),
            (
                "Filling up and distilling down in portions needs a similar or larger amount of solvent and a larger "
                "vessel."
            ),
        ),
        sources=(CONSTANT_LEVEL,),
        related=(
            "mechanical/X-1203",
            "mechanical/X-2307",
            "mechanical/X-2012",
        ),
        formula=_formula,
    )
)
