"""mechanical/U-5103 — adiabatic beds with cooling in between."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import LECTURE_EQUILIBRIUM, ZERO, one_of, positive, scope_error, temperature
from ._equilibrium import HEAT_ROWS, PHASE, VANT_HOFF, AdiabaticReaction, phase_scale

CALC_ID = "mechanical/U-5103"


def _formula(v, ctx):
    reaction = AdiabaticReaction(CALC_ID, v, phase_scale(CALC_ID, v))
    first = v["inlet_temperature"] + ZERO
    later = first if v["later_inlet_temperature"] is None else v["later_inlet_temperature"] + ZERO
    given = one_of(CALC_ID, v, ("conversion", "beds"))
    count = 8 if given == "conversion" else round(v["beds"])
    extent, t_in, duties, out = 0.0, first, [], {}
    for i in range(1, count + 1):
        if reaction.balance.log_quotient(extent) >= reaction.log_k(t_in):
            raise scope_error(
                CALC_ID,
                f"bed {i} starts at or beyond equilibrium, so nothing reacts in it.",
                "Change its inlet temperature.",
            )
        best = reaction.adiabatic(extent, t_in)
        end = extent + v["approach"] * (best - extent)
        done = given == "conversion" and reaction.conversion(end) >= v["conversion"]
        if done:
            end = max(min(end, reaction.extent_of(v["conversion"])), extent)
        t = reaction.outlet(extent, t_in, end)
        out[f"conversion_{i}"] = reaction.conversion(end)
        out[f"temperature_{i}"] = t - ZERO
        extent = end
        if done or i == count:
            break
        duties.append((reaction.capacity + reaction.change * end) * (t - later) / 3600.0)
        t_in = later
    if given == "conversion" and not done:
        raise scope_error(
            CALC_ID,
            f"eight beds reach only a conversion of {reaction.conversion(extent):.4g}.",
            "Lower the inlet temperature of the beds or raise the pressure.",
        )
    out |= {"beds_result": i, "conversion_result": reaction.conversion(extent), "exchanger_total": sum(duties)}
    if duties:
        out["exchanger_first"] = duties[0]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Adiabatic beds in series with cooling or heating in between",
        version="1.0.0",
        summary=(
            "Number of adiabatic beds for a wanted conversion of a reversible reaction, or the conversion of a "
            "given number, with conversion and outlet temperature of every bed and the load of the heat "
            "exchangers between them."
        ),
        keywords=(
            "interstage cooling",
            "multistage adiabatic reactor",
            "multi-bed converter",
            "sulphur dioxide converter beds",
            "ammonia converter beds",
            "interstage heating",
            "段间冷却",
            "多段绝热反应器",
            "多段床层",
            "二氧化硫转化器",
            "段数",
            "中间换热",
        ),
        inputs=(
            PHASE,
            HEAT_ROWS,
            *VANT_HOFF,
            positive("pressure", "Absolute pressure, for a gas.", "bar", "p", required=False),
            positive("volume_flow", "Volume flow of the feed, for a liquid.", "m**3/h", "q", required=False),
            temperature("inlet_temperature", "Inlet temperature of the first bed.", "t_0"),
            temperature(
                "later_inlet_temperature",
                "Inlet temperature of the other beds; without it that of the first.",
                "t_z",
                required=False,
            ),
            Param(
                "approach",
                "Share of the way to equilibrium that a bed covers.",
                unit="1",
                symbol="η_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="beds reach equilibrium",
            ),
            Param(
                "conversion",
                "Wanted conversion of the key reactant. Give this or the number of beds.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "beds",
                "Number of beds.",
                unit="1",
                symbol="N_g",
                hard_min=1.0,
                hard_max=8.0,
                whole=True,
                required=False,
            ),
        ),
        outputs=(
            Output("beds_result", "Number of beds.", "1", "N"),
            Output("conversion_result", "Conversion behind the last bed.", "1", "X"),
            Output("conversion_1", "Conversion behind bed 1.", "1", "X_1"),
            Output("conversion_2", "Conversion behind bed 2.", "1", "X_2"),
            Output("conversion_3", "Conversion behind bed 3.", "1", "X_3"),
            Output("conversion_4", "Conversion behind bed 4.", "1", "X_4"),
            Output("conversion_5", "Conversion behind bed 5.", "1", "X_5"),
            Output("conversion_6", "Conversion behind bed 6.", "1", "X_6"),
            Output("conversion_7", "Conversion behind bed 7.", "1", "X_7"),
            Output("conversion_8", "Conversion behind bed 8.", "1", "X_8"),
            Output("temperature_1", "Outlet temperature of bed 1.", "degC", "t_1"),
            Output("temperature_2", "Outlet temperature of bed 2.", "degC", "t_2"),
            Output("temperature_3", "Outlet temperature of bed 3.", "degC", "t_3"),
            Output("temperature_4", "Outlet temperature of bed 4.", "degC", "t_4"),
            Output("temperature_5", "Outlet temperature of bed 5.", "degC", "t_5"),
            Output("temperature_6", "Outlet temperature of bed 6.", "degC", "t_6"),
            Output("temperature_7", "Outlet temperature of bed 7.", "degC", "t_7"),
            Output("temperature_8", "Outlet temperature of bed 8.", "degC", "t_8"),
            Output("exchanger_total", "Heat taken out between the beds; negative if heat is added.", "kW", "Q_t"),
            Output("exchanger_first", "Heat taken out behind the first bed.", "kW", "Q_1"),
        ),
        formulas=(
            "X = |ν_1|·ξ/F_10, F_i = F_i0 + ν_i·ξ",
            "bed j: T = T_in − (ξ − ξ_(j−1))·ΔH(T_in)/Σ(F_i0 + ν_i·ξ)·c_i",
            "ξ_j = ξ_(j−1) + η_b·(ξ_e − ξ_(j−1)), with ξ_e where Πa_i^ν_i = K(T)",
            "Q between beds = ΣF_i·c_i·(T_j − T_z)/3600",
        ),
        assumptions=(
            (
                "Constant heat capacities, no loss of heat, one reaction, heat exchange between the beds without "
                "reaction."
            ),
        ),
        limitations=(
            "Cooling by cold feed between the beds is another case and not included.",
            "The volume of the beds needs the rate: mechanical/U-5101 for each bed.",
            "The pressure is the same in all beds.",
        ),
        sources=(LECTURE_EQUILIBRIUM,),
        related=(
            "mechanical/U-1205",
            "mechanical/U-5101",
            "mechanical/U-1105",
            "mechanical/U-1203",
        ),
        formula=_formula,
    )
)
