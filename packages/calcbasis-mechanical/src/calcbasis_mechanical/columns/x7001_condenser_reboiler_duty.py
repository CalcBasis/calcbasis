"""mechanical/X-7001 — heat duties of a column."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/X-7001"


DUTIES = own(
    "Heat balance of a column", "Derived from the balances of matter and heat over condenser, top tray and reboiler."
)


def _formula(v, ctx):
    top, r, latent, q = v["distillate"], v["reflux_ratio"], v["top_heat"], v["feed_quality"]
    if q != 1.0 and v["feed"] is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: this feed condition needs feed.", hint="Give the flow of the feed."
        )
    if v["reflux_subcooling"] > 0.0 and v["condensate_heat_capacity"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: cold reflux needs condensate_heat_capacity.",
            hint="Give it, or no subcooling.",
        )
    cold = (v["condensate_heat_capacity"] or 0.0) * v["reflux_subcooling"] / 1000.0  # kJ/mol
    inside = r * (1.0 + cold / latent)
    vapor = (inside + 1.0) * top
    boilup = vapor - (1.0 - q) * (v["feed"] or 0.0)
    if boilup <= 0.0:
        raise scope_error(
            CALC_ID, "the feed brings more vapour than the top needs.", "Check reflux and feed condition."
        )
    out_heat = (vapor * latent + top * cold if v["condenser"] == "total" else (vapor - top) * latent) / 3.6
    in_heat = boilup * v["bottom_heat"] / 3.6
    out = {
        "condenser_duty": out_heat,
        "reboiler_duty": in_heat,
        "top_vapor": vapor,
        "boilup": boilup,
        "internal_reflux": inside,
        "specific_heat_demand": 3.6 * in_heat / top,
    }
    if v["cooling_water_rise"] is not None:
        out["cooling_water"] = 3.6 * out_heat / (4.19 * v["cooling_water_rise"])
    if v["steam_heat"] is not None:
        out["steam"] = 3.6 * in_heat / v["steam_heat"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Condenser and reboiler duty of a column with cooling water and steam",
        version="1.0.0",
        summary=(
            "Heat that the condenser of a distillation column takes out and the reboiler puts in, from "
            "distillate, reflux and feed condition, with the cooling water and the heating steam."
        ),
        keywords=(
            "condenser duty distillation",
            "reboiler duty distillation",
            "cooling water demand condenser column",
            "steam consumption distillation column",
            "heat demand of a column from reflux ratio",
            "subcooled reflux",
            "精馏塔热负荷",
            "冷凝器热负荷",
            "再沸器热负荷",
            "冷却水用量",
            "加热蒸汽用量",
            "回流比与能耗",
        ),
        inputs=(
            positive("distillate", "Flow of the distillate.", "kmol/h", "D"),
            positive("reflux_ratio", "Reflux over distillate, as pumped.", "1", "R"),
            Param(
                "condenser",
                "Total: all vapour is condensed. Partial: only the reflux, the distillate leaves as vapour.",
                kind="choice",
                choices=("total", "partial"),
                default="total",
                default_reason="liquid distillate",
            ),
            positive("top_heat", "Molar heat of vaporization at the top.", "kJ/mol", "H_D"),
            positive("bottom_heat", "Molar heat of vaporization at the bottom.", "kJ/mol", "H_B"),
            positive("feed", "Flow of the feed.", "kmol/h", "F", required=False),
            Param(
                "feed_quality",
                "Thermal condition of the feed: 1 boiling liquid, 0 saturated vapour.",
                symbol="q",
                hard_min=-10.0,
                hard_max=10.0,
                default=1.0,
                default_reason="feed at its boiling point",
            ),
            Param(
                "reflux_subcooling",
                "Bubble point less temperature of the condensate.",
                unit="K",
                symbol="Δt_u",
                hard_min=0.0,
                default=0.0,
                default_reason="condensate at its boiling point",
            ),
            positive(
                "condensate_heat_capacity",
                "Molar heat capacity of the condensate, for cold reflux.",
                "J/(mol*K)",
                "c_D",
                required=False,
            ),
            positive(
                "cooling_water_rise", "Rise of the temperature of the cooling water.", "K", "Δt_W", required=False
            ),
            positive("steam_heat", "Heat of condensation of the heating steam.", "kJ/kg", "h_S", required=False),
        ),
        outputs=(
            Output("condenser_duty", "Heat that the condenser takes out.", "kW", "Q_C"),
            Output("reboiler_duty", "Heat that the reboiler puts in.", "kW", "Q_R"),
            Output("top_vapor", "Vapour from the top of the column.", "kmol/h", "V_1"),
            Output("boilup", "Vapour from the reboiler.", "kmol/h", "V_2"),
            Output("internal_reflux", "Reflux ratio inside the column, raised by cold reflux.", "1", "R_i"),
            Output("cooling_water", "Cooling water.", "t/h", "m_W"),
            Output("steam", "Heating steam.", "t/h", "m_S"),
            Output("specific_heat_demand", "Reboiler duty per mole of distillate.", "kJ/mol", "q_D"),
        ),
        formulas=(
            "R_i = R·(1 + c_D·Δt_u/H_D)",
            "V_1 = (R_i + 1)·D, V_2 = V_1 − (1 − q)·F",
            "total: Q_C = V_1·H_D + D·c_D·Δt_u; partial: Q_C = V_1·H_D − D·H_D",
            "Q_R = V_2·H_B",
            "m_W = Q_C/(4.19·Δt_W), m_S = Q_R/h_S",
            "q_D = Q_R/D",
        ),
        assumptions=(
            "The flows inside the column are constant in moles.",
            "Cold reflux condenses vapour on the top tray and so adds to the liquid inside.",
            "The specific heat of the cooling water is 4.19 kJ/(kg·K); no heat is lost.",
        ),
        limitations=(
            (
                "The heat of vaporization of the bottom product is often higher than that of the top; with one value "
                "for both the duty of the reboiler comes out too small."
            ),
            "The heat to bring a cold feed to the boil is in the feed condition q: mechanical/X-1410.",
            "For a feed that is not a boiling liquid the flow of the feed is needed.",
        ),
        sources=(DUTIES,),
        related=(
            "mechanical/X-1410",
            "mechanical/X-2001",
            "mechanical/X-7002",
            "mechanical/X-7101",
            "mechanical/S-2308",
        ),
        formula=_formula,
    )
)
