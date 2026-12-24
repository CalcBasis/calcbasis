"""mechanical/H-2305 — sensible heat store."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, own, positive, scope_error, temperature

CALC_ID = "mechanical/H-2305"


STORE = own("Heat content and cooling of a store", "Derived from the balance of energy; no empirical constant is used.")


def _formula(v, ctx):
    if (v["volume"] is None) == (v["heat_demand"] is None):
        raise CalcError(
            "missing_input" if v["volume"] is None else "invalid_value",
            f"{CALC_ID}: give either volume or heat_demand.",
            hint="One follows from the other.",
        )
    share = v["void_share"]
    filling = 0.0
    if share > 0.0:
        if v["void_density"] is None or v["void_specific_heat"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: voids need void_density and void_specific_heat.",
                hint="Air counts almost nothing; water counts more than the rock.",
            )
        filling = share * v["void_density"] * v["void_specific_heat"]
    per_volume = (1.0 - share) * v["density"] * v["specific_heat"] + filling
    span = v["hot_temperature"] - v["cold_temperature"]
    if span == 0.0:
        raise scope_error(CALC_ID, "both temperatures are equal: nothing is stored.", "Check them.")
    if v["volume"] is not None:
        volume = v["volume"]
    else:
        volume = v["heat_demand"] * 3.6e6 / (per_volume * abs(span))
    out = {
        "capacity": volume * per_volume * span / 3.6e6,
        "volume_result": volume,
        "heat_capacity": per_volume / 1e6,
        "mass": volume * (1.0 - share) * v["density"],
    }
    if v["heat_loss_coefficient"] is not None or v["time"] is not None:
        loss, around = v["heat_loss_coefficient"], v["ambient_temperature"]
        if loss is None or around is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the losses need heat_loss_coefficient and ambient_temperature.",
                hint="mechanical/H-1001 to H-1003 give the coefficient of the insulated walls.",
            )
        out["loss_at_start"] = loss * (v["hot_temperature"] - around)
        if loss > 0.0:
            out["time_constant"] = volume * per_volume / loss / 3600.0
        if v["time"] is not None:
            fade = math.exp(-v["time"] / out["time_constant"]) if loss > 0.0 else 1.0
            after = around + (v["hot_temperature"] - around) * fade
            out["temperature_after"] = after
            out["lost_heat"] = volume * per_volume * (v["hot_temperature"] - after) / 3.6e6
            out["usable_share"] = max((after - v["cold_temperature"]) / span, 0.0)
            if out["usable_share"] == 0.0:
                ctx.warn("empty", "After this time the store is no longer usable.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat store of water, rock or concrete: capacity, losses and temperature after a time",
        version="1.0.0",
        summary=(
            "Heat stored between two temperatures in a tank of water, a bed of gravel with water or air, or a "
            "block of concrete, the size needed for a heat demand, and how the store cools through its "
            "insulation: buffer tanks, solar stores, night storage."
        ),
        keywords=(
            "sensible heat storage capacity",
            "buffer tank size",
            "hot water store heat loss",
            "rock bed thermal storage",
            "standby loss storage tank",
            "显热蓄热",
            "蓄热水箱容积",
            "砾石蓄热",
            "混凝土蓄热",
            "水箱保温温降",
        ),
        inputs=(
            positive("volume", "Volume of the store.", "m**3", "V", required=False),
            positive("heat_demand", "Heat to be stored, when the volume is wanted.", "kWh", "Q_d", required=False),
            positive("density", "Density of the storage material, without its voids.", "kg/m**3", "ρ"),
            positive("specific_heat", "Its specific heat.", "J/(kg*K)", "c"),
            fraction(
                "void_share",
                "Share of voids between pieces of the material.",
                "f_v",
                required=False,
                default=0.0,
                default_reason="a liquid or a solid block",
            ),
            positive("void_density", "Density of what fills the voids.", "kg/m**3", "ρ_v", required=False),
            positive("void_specific_heat", "Specific heat of what fills the voids.", "J/(kg*K)", "c_v", required=False),
            temperature("hot_temperature", "Temperature of the full store.", "t_h"),
            temperature("cold_temperature", "Temperature of the empty store.", "t_n"),
            Param(
                "heat_loss_coefficient",
                "Heat loss of the store per kelvin, coefficient times surface.",
                unit="W/K",
                symbol="G",
                required=False,
                hard_min=0.0,
            ),
            temperature("ambient_temperature", "Temperature around the store.", "t_f", required=False),
            positive("time", "Time that the full store stands.", "hour", "τ", required=False),
        ),
        outputs=(
            Output("capacity", "Heat stored between the two temperatures.", "kWh", "Q"),
            Output("volume_result", "Volume of the store.", "m**3", "V_r"),
            Output("heat_capacity", "Heat per volume and kelvin.", "MJ/(m**3*K)", "C_v"),
            Output("mass", "Mass of the storage material without the filling of the voids.", "kg", "m"),
            Output("loss_at_start", "Heat loss of the full store.", "W", "Q_l"),
            Output("time_constant", "Time constant of the cooling.", "hour", "τ_c"),
            Output("temperature_after", "Temperature after the time.", "degC", "t_τ"),
            Output("lost_heat", "Heat lost in the time.", "kWh", "Q_v"),
            Output("usable_share", "Share of the stored heat still usable after the time.", "1", "x_u"),
        ),
        formulas=(
            "C_v = (1 − f_v)·ρ·c + f_v·ρ_v·c_v",
            "Q = V·C_v·(t_h − t_n), V_r = V or Q_d/(C_v·(t_h − t_n))",
            "m = V_r·(1 − f_v)·ρ, Q_l = G·(t_h − t_f)",
            "τ_c = V_r·C_v/G, t_τ = t_f + (t_h − t_f)·exp(−τ/τ_c)",
            "Q_v = V_r·C_v·(t_h − t_τ), x_u = (t_τ − t_n)/(t_h − t_n) ≥ 0",
        ),
        assumptions=("The store has one temperature; its properties are constant.",),
        limitations=(
            "A tank with layers of hot and cold water keeps more usable heat than this.",
            "For a cold store enter the cold state as t_h: the signs then turn round.",
        ),
        sources=(STORE,),
        related=(
            "mechanical/V-9018",
            "mechanical/H-1003",
        ),
        formula=_formula,
    )
)
