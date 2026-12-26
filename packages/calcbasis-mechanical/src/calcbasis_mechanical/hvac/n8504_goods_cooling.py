"""mechanical/N-8504 — heat of cooling and freezing goods."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, scope_error

CALC_ID = "mechanical/N-8504"


FUSION = 333.55  # kJ/kg


def _formula(v, ctx):
    warm, cold, point = v["start_temperature"], v["end_temperature"], v["freezing_temperature"]
    if warm <= cold:
        raise scope_error(CALC_ID, "the goods are not cooled.", "start_temperature must exceed end_temperature.")
    freezes = cold < point
    if freezes and warm < point:
        raise scope_error(
            CALC_ID,
            "the goods are frozen already at the start.",
            "Give a start above freezing_temperature. For frozen goods alone, heat = mass times heat_below times the drop.",
        )
    above, latent, below = v["heat_above"] * (warm - max(cold, point)), 0.0, 0.0
    if freezes:
        if v["heat_below"] is None or v["water_share"] is None:
            raise missing(CALC_ID, "the goods freeze.", "Give heat_below and water_share.")
        latent = FUSION * v["water_share"] * v["frozen_share"]
        below = v["heat_below"] * (point - cold)
    mass, hours = v["mass"], v["cooling_time"]
    packing = v["packing_mass"] * v["packing_heat"] * (warm - cold) / 3600.0
    breath = 0.0 if freezes else v["respiration"] * mass * hours / 1.0e6
    if freezes and v["respiration"] > 0.0:
        ctx.warn("no_respiration", "Frozen goods do not breathe. The respiration is not counted.")
    unit = above + latent + below
    heat = mass * unit / 3600.0 + packing + breath
    return {
        "capacity": heat / hours,
        "heat": heat,
        "unit_heat": unit,
        "sensible_above": above,
        "latent": latent,
        "sensible_below": below,
        "packing": packing,
        "respiration_heat": breath,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat to cool or freeze goods in a cold store",
        version="1.0.0",
        summary=(
            "Heat that must be taken from food or other goods to cool or freeze them, with the packing and the "
            "respiration, and the mean refrigeration capacity over the cooling time."
        ),
        keywords=(
            "product load",
            "freezing load",
            "cooling of food",
            "latent heat of freezing",
            "cold storage goods",
            "respiration heat",
            "货物热量",
            "冻结热量",
            "食品冷却",
            "冷加工",
            "潜热",
            "呼吸热",
        ),
        inputs=(
            Param(
                "mass", "Mass of the goods of one batch.", unit="kg", symbol="m", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "cooling_time",
                "Time in which the batch is cooled.",
                unit="h",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2000.0,
            ),
            Param(
                "start_temperature",
                "Mean temperature of the goods at the start.",
                unit="degC",
                symbol="t_1",
                hard_min=-60.0,
                hard_max=120.0,
            ),
            Param(
                "end_temperature",
                "Mean temperature of the goods at the end.",
                unit="degC",
                symbol="t_2",
                hard_min=-60.0,
                hard_max=60.0,
            ),
            Param(
                "freezing_temperature",
                "Temperature at which the goods start to freeze.",
                unit="degC",
                symbol="t_f",
                hard_min=-20.0,
                hard_max=0.0,
                default=-1.0,
                default_reason="usual for food: a little below 0 °C",
            ),
            Param(
                "heat_above",
                "Specific heat before freezing.",
                unit="kJ/(kg*K)",
                symbol="c_1",
                hard_min=0.1,
                hard_max=5.0,
            ),
            Param(
                "heat_below",
                "Specific heat of the frozen goods.",
                unit="kJ/(kg*K)",
                symbol="c_2",
                hard_min=0.1,
                hard_max=5.0,
                required=False,
            ),
            Param(
                "water_share",
                "Water content of the goods, by mass.",
                symbol="w",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "frozen_share",
                "Share of the water that is frozen at the end.",
                symbol="ω",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="all water freezes, on the safe side",
            ),
            Param(
                "packing_mass",
                "Mass of packing, trays and racks that are cooled too.",
                unit="kg",
                symbol="m_p",
                hard_min=0.0,
                default=0.0,
                default_reason="no packing",
            ),
            Param(
                "packing_heat",
                "Specific heat of the packing.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.1,
                hard_max=5.0,
                default=2.0,
                default_reason="wood and cardboard have about 1.5 to 2.5, steel 0.46",
            ),
            Param(
                "respiration",
                "Heat of respiration of fresh fruit and vegetables.",
                unit="W/t",
                symbol="q_r",
                hard_min=0.0,
                default=0.0,
                default_reason="goods that do not breathe",
            ),
        ),
        outputs=(
            Output("capacity", "Mean refrigeration capacity over the cooling time.", "kW", "Q"),
            Output("heat", "Heat of the batch.", "kWh", "E"),
            Output("unit_heat", "Heat per kg of goods, without packing and respiration.", "kJ/kg", "q"),
            Output("sensible_above", "Part before freezing.", "kJ/kg", "q_1"),
            Output("latent", "Part of the freezing.", "kJ/kg", "q_f"),
            Output("sensible_below", "Part after freezing.", "kJ/kg", "q_2"),
            Output("packing", "Heat of the packing.", "kWh", "E_p"),
            Output("respiration_heat", "Heat of respiration.", "kWh", "E_r"),
        ),
        formulas=(
            "q_1 = c_1·(t_1 − max(t_2, t_f))",
            "q_f = 333.55·w·ω for t_2 < t_f",
            "q_2 = c_2·(t_f − t_2) for t_2 < t_f",
            "q = q_1 + q_f + q_2",
            "E_p = m_p·c_p·(t_1 − t_2)/3600",
            "E_r = q_r·m·τ/10^6 for t_2 ≥ t_f",
            "E = m·q/3600 + E_p + E_r",
            "Q = E/τ",
        ),
        assumptions=(
            "The heat of fusion of ice at 0 °C, 333.55 kJ/kg, holds for the water in the goods.",
            "All water that freezes does so at t_f.",
            "The respiration is constant over the cooling time.",
        ),
        limitations=(
            (
                "At the start of cooling the heat flow is much higher than its mean. Codes therefore raise it, for "
                "example by the factor 1.3 of mechanical/N-8501."
            ),
            "Some water stays liquid far below 0 °C. The share depends on the goods and the temperature.",
            (
                "Whether the goods cool that fast depends on their thickness, the air and the packing. This is not "
                "checked."
            ),
        ),
        sources=(
            own(
                "Heat balance of the goods",
                "Sensible heat above and below freezing and the latent heat of the water; the heat of fusion of ice is 333.55 kJ/kg at 0 °C.",
            ),
        ),
        related=(
            "mechanical/N-8501",
            "mechanical/N-8505",
        ),
        formula=_formula,
    )
)
