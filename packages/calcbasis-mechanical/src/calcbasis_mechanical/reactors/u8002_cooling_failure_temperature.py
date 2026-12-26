"""mechanical/U-8002 — highest temperature after loss of cooling."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, nonnegative, one_of, own, positive, temperature

CALC_ID = "mechanical/U-8002"


def _formula(v, ctx):
    rise = v["adiabatic_rise"]
    if one_of(CALC_ID, v, ("adiabatic_rise", "reaction_heat")) == "reaction_heat":
        if v["specific_heat"] is None:
            raise missing(CALC_ID, "the heat needs the heat capacity.", "Give specific_heat.")
        rise = v["reaction_heat"] / v["specific_heat"]
    after = v["accumulation"] * rise / v["mass_ratio"]
    top = v["process_temperature"] + after
    out = {"highest_temperature": top, "rise": after, "rise_used": rise}
    if v["decomposition_rise"] is not None:
        out["final_temperature"] = top + v["decomposition_rise"]
    limits = []
    for name, margin, text in (
        ("technical_limit", "technical_margin", "The reaction alone exceeds the technical limit."),
        ("decomposition_limit", "decomposition_margin", "The reaction alone can start the decomposition."),
    ):
        if v[name] is not None:
            limits.append(v[name])
            out[margin] = v[name] - top
            if out[margin] < 0.0:
                ctx.warn(margin, text)
    if limits:
        allowed = (min(limits) - v["process_temperature"]) * v["mass_ratio"] / rise
        out["allowed_accumulation"] = min(max(allowed, 0.0), 1.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Highest temperature of a reaction after loss of cooling (MTSR)",
        version="1.0.0",
        summary=(
            "Highest temperature that the wanted reaction alone can reach after loss of cooling, from the "
            "unreacted share and the adiabatic temperature rise, for a batch, a dosed or a continuous reactor, "
            "with the margins to given limits."
        ),
        keywords=(
            "MTSR",
            "maximum temperature of the synthesis reaction",
            "cooling failure",
            "accumulation of reactants",
            "adiabatic temperature rise runaway",
            "process safety reactor",
            "冷却失效",
            "最高温度",
            "物料累积",
            "绝热温升",
            "失控反应",
            "工艺安全",
        ),
        inputs=(
            temperature("process_temperature", "Temperature of the reactor when the cooling fails.", "t_p"),
            positive(
                "adiabatic_rise",
                "Adiabatic rise of the wanted reaction from start to end. Give this, or reaction_heat with specific_heat.",
                "delta_degC",
                "Δ t_ad",
                required=False,
            ),
            positive(
                "reaction_heat",
                "Heat of the whole reaction per mass of the final mixture.",
                "kJ/kg",
                "q_r",
                required=False,
            ),
            positive("specific_heat", "Specific heat capacity of the mixture.", "kJ/(kg*K)", "c_p", required=False),
            Param(
                "accumulation",
                "Unreacted share of the reaction at the failure: 1 for a batch at its start, 1 − X for a stirred tank, the undosed part left out for a dosed reactor.",
                unit="1",
                symbol="x_a",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="everything still to react, on the safe side",
            ),
            Param(
                "mass_ratio",
                "Mass in the reactor at the failure over the final mass, for a dosed reactor.",
                unit="1",
                symbol="r_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="everything is in the reactor",
            ),
            nonnegative(
                "decomposition_rise",
                "Adiabatic rise of a decomposition that follows.",
                "delta_degC",
                "Δ t_d",
                required=False,
            ),
            temperature(
                "technical_limit",
                "Highest temperature that the plant can take: boiling point, or the temperature at the set pressure of the relief device.",
                "t_m",
                required=False,
            ),
            temperature(
                "decomposition_limit",
                "Temperature at which the decomposition needs 24 hours to its highest rate (see U-8101).",
                "t_24",
                required=False,
            ),
        ),
        outputs=(
            Output("highest_temperature", "Highest temperature from the wanted reaction.", "degC", "t_s"),
            Output("rise", "Rise of the temperature after the failure.", "delta_degC", "Δ t_s"),
            Output("rise_used", "Adiabatic rise of the whole reaction.", "delta_degC", "Δ t_u"),
            Output("final_temperature", "Temperature after the decomposition too.", "degC", "t_f"),
            Output("technical_margin", "Technical limit less highest temperature.", "delta_degC", "Δ_m"),
            Output("decomposition_margin", "Decomposition limit less highest temperature.", "delta_degC", "Δ_24"),
            Output(
                "allowed_accumulation",
                "Unreacted share that just keeps below the lower of the given limits.",
                "1",
                "x_p",
            ),
        ),
        formulas=(
            "Δt_u = Δt_ad, or q_r/c_p",
            "t_s = t_p + x_a·Δt_u/r_m, t_f = t_s + Δt_d",
            "Δ_m = t_m − t_s, Δ_24 = t_24 − t_s",
            "x_p = [min(t_m, t_24) − t_p]·r_m/Δt_u, from 0 to 1",
        ),
        assumptions=("No heat is lost, the dosing stops at once, and the whole unreacted share reacts.",),
        limitations=(
            (
                "For a dosed reactor the highest value during the dosing counts, often where the stoichiometric "
                "amount has been added."
            ),
            (
                "Use measured heats and rates from calorimetry. A safety assessment needs a specialist and the local "
                "rules."
            ),
        ),
        sources=(
            own(
                "Heat balance without cooling",
                "The heat of the unreacted share warms the content; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-1106",
            "mechanical/U-5006",
            "mechanical/U-8101",
            "mechanical/U-5009",
        ),
        formula=_formula,
    )
)
