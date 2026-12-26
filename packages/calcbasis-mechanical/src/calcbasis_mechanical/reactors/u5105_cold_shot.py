"""mechanical/U-5105 — cold shot between catalyst beds."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/U-5105"


def _formula(v, ctx):
    hot, next_, cold = v["bed_outlet"], v["next_inlet"], v["cold_temperature"]
    if not cold < next_ <= hot:
        raise scope_error(
            CALC_ID,
            "the wanted temperature must lie between the cold gas and the bed outlet.",
            "Check the three temperatures.",
        )
    shot = v["capacity_ratio"] * v["bed_flow"] * (hot - next_) / (next_ - cold)
    total = v["bed_flow"] + shot
    mixed = v["bed_flow"] * v["bed_conversion"] / total
    out = {"cold_flow": shot, "total_flow": total, "cold_share": shot / total, "mixed_conversion": mixed}
    if v["next_conversion"] is not None and v["adiabatic_rise"] is not None:
        if v["next_conversion"] < mixed:
            raise scope_error(CALC_ID, "the next bed cannot lower the conversion.", "Check next_conversion.")
        out["next_outlet"] = next_ + v["adiabatic_rise"] * (v["next_conversion"] - mixed)
    if shot > total / 2.0:
        ctx.warn("much_cold_gas", "More than half of the gas is cold gas: most of the conversion is lost again.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold shot between catalyst beds: gas needed and conversion after mixing",
        version="1.0.0",
        summary=(
            "Cold feed gas to add behind an adiabatic catalyst bed to cool the gas to the inlet temperature of "
            "the next bed, the conversion after mixing, and the outlet of the next bed."
        ),
        keywords=(
            "cold shot cooling",
            "quench converter",
            "interbed quench",
            "cold gas injection reactor",
            "multi-bed reactor",
            "冷激",
            "冷激气",
            "多段绝热床",
            "段间冷激",
            "冷激式反应器",
        ),
        inputs=(
            positive("bed_flow", "Flow of feed that has gone through the bed, counted as feed.", "kmol/h", "F_b"),
            Param(
                "bed_conversion",
                "Conversion at the outlet of the bed.",
                unit="1",
                symbol="X_b",
                hard_min=0.0,
                hard_max=1.0,
            ),
            temperature("bed_outlet", "Temperature at the outlet of the bed.", "t_b"),
            temperature("next_inlet", "Wanted temperature at the inlet of the next bed.", "t_n"),
            temperature("cold_temperature", "Temperature of the cold feed gas.", "t_c"),
            Param(
                "capacity_ratio",
                "Heat capacity of the gas behind the bed over that of the cold gas, per mole of feed.",
                unit="1",
                symbol="f_c",
                hard_min=0.1,
                hard_max=10.0,
                required=False,
                default=1.0,
                default_reason="same heat capacity",
            ),
            Param(
                "adiabatic_rise",
                "Temperature rise at complete conversion of the feed, for the next bed (see U-1105).",
                unit="delta_degC",
                symbol="Δ t_ad",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "next_conversion",
                "Conversion at the outlet of the next bed.",
                unit="1",
                symbol="X_n",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("cold_flow", "Cold gas to add.", "kmol/h", "F_c"),
            Output("total_flow", "Feed that goes through the next bed.", "kmol/h", "F_t"),
            Output("cold_share", "Cold gas over the gas into the next bed.", "1", "x_c"),
            Output("mixed_conversion", "Conversion after mixing.", "1", "X_m"),
            Output("next_outlet", "Temperature at the outlet of the next bed.", "degC", "t_o"),
        ),
        formulas=(
            "F_c = f_c·F_b·(t_b − t_n)/(t_n − t_c), F_t = F_b + F_c, x_c = F_c/F_t",
            "X_m = F_b·X_b/F_t",
            "t_o = t_n + Δt_ad·(X_n − X_m)",
        ),
        assumptions=(
            (
                "The cold gas is unreacted feed of the same composition. No reaction and no heat loss while mixing; "
                "constant heat capacities."
            ),
        ),
        limitations=(
            "Poor mixing leaves hot streaks that damage the next bed.",
            "The conversion behind the bed must stay below the equilibrium, see U-1205.",
            (
                "Every cold shot lowers the conversion that is reached, so this needs more catalyst than cooling in a "
                "heat exchanger."
            ),
        ),
        sources=(
            own(
                "Heat and mole balance of the mixing point",
                "The cold gas takes up the heat that the hot gas gives off; the moles converted stay the same.",
            ),
        ),
        related=(
            "mechanical/U-5103",
            "mechanical/U-1205",
            "mechanical/U-1105",
        ),
        formula=_formula,
    )
)
