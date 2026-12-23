"""mechanical/D-2109 — steam saved by one more effect."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, IF97, latent_heat, positive, scope_error

CALC_ID = "mechanical/D-2109"


def _formula(v, ctx):
    n = int(v["effects"])
    vapor, steam = v["evaporation"], v["steam_flow"]
    economy = vapor / steam
    per_effect = economy / n
    new_steam = vapor / (per_effect * (n + 1))
    difference = v["steam_temperature"] - v["condenser_temperature"]
    if difference <= 0.0:
        raise scope_error(CALC_ID, "the steam is not hotter than the vapour in the condenser.", "Check both.")
    loss = v["loss_per_effect"]
    useful, useful_new = difference - n * loss, difference - (n + 1) * loss
    if useful_new <= 0.0:
        raise scope_error(
            CALC_ID,
            f"{n + 1} effects lose {(n + 1) * loss:.4g} °C of the {difference:.4g} °C available.",
            "One more effect does not fit between the steam and the condenser.",
        )
    heat = latent_heat(v["steam_temperature"]) / 3600.0 * 1000.0  # W per kg/h of steam
    area = steam * heat / (v["coefficient"] * useful / n)
    new_area = new_steam * heat / (v["coefficient"] * useful_new / (n + 1))
    return {
        "steam_saved": steam - new_steam,
        "steam_flow_new": new_steam,
        "saved_share": 1.0 - new_steam / steam,
        "steam_saved_year": (steam - new_steam) * v["operating_hours"] / 1000.0,
        "economy_now": economy,
        "economy_new": economy * (n + 1) / n,
        "effect_area_now": area,
        "effect_area_new": new_area,
        "total_area_ratio": (n + 1) * new_area / (n * area),
        "difference_per_effect": useful_new / (n + 1),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Steam saved by adding an effect to an evaporator",
        version="1.0.0",
        summary=(
            "Steam that an evaporator plant saves with one more effect at the same evaporation, and what that "
            "costs in heating surface because each effect has less temperature difference."
        ),
        keywords=(
            "add an evaporator effect",
            "evaporator retrofit",
            "steam economy",
            "multiple effect evaporator",
            "steam saving",
            "增加一效",
            "多效蒸发改造",
            "节汽量",
            "蒸汽经济性",
            "蒸发器增效",
        ),
        inputs=(
            positive("evaporation", "Water evaporated in the whole plant.", "kg/h", "W"),
            positive("steam_flow", "Heating steam now.", "kg/h", "S_1"),
            Param("effects", "Number of effects now.", unit="1", symbol="n", whole=True, hard_min=1, hard_max=20),
            Param(
                "steam_temperature",
                "Condensing temperature of the heating steam.",
                unit="degC",
                symbol="t_S",
                hard_min=0.0,
                hard_max=300.0,
            ),
            Param(
                "condenser_temperature",
                "Temperature of the vapour at the condenser.",
                unit="degC",
                symbol="t_c",
                hard_min=0.0,
                hard_max=300.0,
            ),
            Param(
                "loss_per_effect",
                "Temperature lost in each effect to the boiling point rise and the vapour lines.",
                unit="delta_degC",
                symbol="Δt_l",
                required=False,
                default=0.0,
                default_reason="thin solution",
                hard_min=0.0,
            ),
            positive("coefficient", "Mean overall heat transfer coefficient.", "W/(m**2*K)", "U"),
            positive(
                "operating_hours",
                "Operating hours per year.",
                "hour/year",
                "H_y",
                required=False,
                default=8000.0,
                default_reason="continuous operation",
            ),
        ),
        outputs=(
            Output("steam_saved", "Steam saved.", "kg/h", "S_d"),
            Output("steam_flow_new", "Heating steam with one more effect.", "kg/h", "S_2"),
            Output("saved_share", "Share of the steam saved.", "1", "y_s"),
            Output("steam_saved_year", "Steam saved per year.", "tonne/year", "S_y"),
            Output("economy_now", "Water evaporated per kg of steam now.", "1", "R_1"),
            Output("economy_new", "Water evaporated per kg of steam with one more effect.", "1", "R_2"),
            Output("effect_area_now", "Heating surface of each effect now.", "m**2", "A_1"),
            Output("effect_area_new", "Heating surface each effect needs with one more.", "m**2", "A_2"),
            Output("total_area_ratio", "Total heating surface over that now.", "1", "R_A"),
            Output(
                "difference_per_effect",
                "Useful temperature difference of each effect with one more.",
                "delta_degC",
                "Δt_2",
            ),
        ),
        formulas=(
            "R_1 = W/S_1, R_2 = R_1·(n + 1)/n",
            "S_2 = W/R_2, S_d = S_1 − S_2, y_s = S_d/S_1, S_y = S_d·H_y/1000",
            "A_1 = 1000·S_1·r(t_S)·n/{3600·U·[t_S − t_c − n·Δt_l]}",
            "Δt_2 = [t_S − t_c − (n + 1)·Δt_l]/(n + 1)",
            "A_2 = 1000·S_2·r(t_S)/(3600·U·Δt_2)",
            "R_A = (n + 1)·A_2/(n·A_1)",
        ),
        assumptions=(
            (
                "Each effect turns the same share of its heat into vapour as now, and the feed temperature stays "
                "the same."
            ),
            ("All effects have the same surface and the same coefficient."),
        ),
        limitations=(
            ("The coefficient falls in the colder last effect, so the new effect needs more surface than calculated."),
            ("If the surface now is greater than effect_area_new, the old bodies can stay as they are."),
        ),
        sources=(
            IF97,
            BALANCE,
        ),
        related=(
            "mechanical/D-2106",
            "mechanical/D-2101",
            "mechanical/D-2009",
        ),
        formula=_formula,
    )
)
