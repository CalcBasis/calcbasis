"""mechanical/P-417 — condensate load of a steam main during warm-up and in running."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-417"

HEAT_BALANCE = Source(
    title="Heat balance on the pipe metal and the running heat loss",
    license_status="own_derivation",
    note="Warm-up: the steam that condenses gives up its latent heat to raise the metal from its starting "
    "temperature to the steam saturation temperature, m = M·c·(T_s − T_0)/h_fg, spread over the warm-up "
    "time. Running: the condensate rate equals the heat lost through the wall and insulation divided by "
    "h_fg. The same balance is the basis of steam-trap sizing guides from trap manufacturers; their tables "
    "and margins were not used. The default specific heat of carbon steel, 0.49 kJ/(kg·K), is a typical "
    "value from memory for the range 20 to 200 °C.",
)


def _formula(v, ctx):
    t0, ts = v["initial_temperature"], v["steam_temperature"]
    if ts <= t0:
        raise CalcError(
            "invalid_value",
            "The steam temperature must be above the starting metal temperature.",
            hint="Use the saturation temperature at the steam pressure in the main.",
        )
    length = v["length"]
    metal_mass = v["pipe_mass_per_length"] * length + (v["extra_mass"] or 0.0)
    hfg = v["latent_heat"]  # kJ/kg
    warm_heat = metal_mass * v["metal_specific_heat"] * (ts - t0)  # kJ
    warm_mass = warm_heat / hfg  # kg
    hours = v["warm_up_time"] / 60.0
    out = {
        "metal_mass": metal_mass,
        "warm_up_heat": warm_heat / 1000.0,  # MJ
        "warm_up_condensate": warm_mass,
        "warm_up_condensate_rate": warm_mass / hours,
    }
    q = v["heat_loss_per_length"]
    if q is not None:
        out["running_condensate_rate"] = q * length * 3.6 / hfg  # W -> kJ/h
    else:
        ctx.warn(
            "running_load_not_given",
            "No heat loss was given, so the running condensate rate was not calculated. Take the loss per "
            "metre from P-801 (bare) or P-802 (insulated).",
        )
    if v["warm_up_time"] < 10.0:
        ctx.warn(
            "fast_warm_up",
            "A warm-up shorter than about 10 minutes gives a large condensate surge and risks water hammer "
            "and thermal shock; check the drainage and the start-up procedure.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steam main warm-up and running condensate load",
        version="1.0.0",
        summary=(
            "Condensate formed in a steam main while the pipe metal is heated from cold, "
            "m = M·c·(T_s − T_0)/h_fg, its average rate over the warm-up time, and the running condensate "
            "rate from the heat loss per metre. These are the loads used to size drain points and steam traps."
        ),
        keywords=(
            "steam main warm-up",
            "condensate load",
            "steam trap sizing load",
            "start-up condensate",
            "drip leg load",
            "暖管凝结水量",
            "疏水阀负荷",
            "蒸汽管凝结水",
        ),
        inputs=(
            Param(
                "pipe_mass_per_length",
                "Mass of the pipe per metre, empty (from the pipe tables, P-101).",
                unit="kg/m",
                symbol="m_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the main drained by the trap.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "extra_mass",
                "Mass of flanges, valves and fittings in the length, heated with the pipe.",
                unit="kg",
                symbol="M_f",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "metal_specific_heat",
                "Specific heat of the pipe metal.",
                unit="kJ/kg/K",
                symbol="c",
                default=0.49,
                default_reason="Typical carbon steel between 20 and 200 °C (from memory); stainless steel is about 0.50.",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.3,
                soft_max=0.7,
                range_reason="Steels are about 0.45 to 0.55 kJ/(kg·K) in this range.",
            ),
            Param(
                "initial_temperature",
                "Starting temperature of the metal (ambient for a cold start).",
                unit="degC",
                symbol="T_0",
                hard_min=-60.0,
                hard_max=400.0,
            ),
            Param(
                "steam_temperature",
                "Saturation temperature of the steam in the main.",
                unit="degC",
                symbol="T_s",
                hard_min=0.0,
                hard_max=374.0,
            ),
            Param(
                "latent_heat",
                "Latent heat of the steam at the main pressure (steam tables). No default: it falls from "
                "2257 kJ/kg at 1 atm to about 2000 kJ/kg at 10 bar(g).",
                unit="kJ/kg",
                symbol="h_fg",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=1000.0,
                soft_max=2500.0,
                range_reason="Saturated steam between about 0.1 and 100 bar.",
            ),
            Param(
                "warm_up_time",
                "Time allowed to bring the main up to temperature.",
                unit="min",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_loss_per_length",
                "Running heat loss of the main per metre at steam temperature (P-801 or P-802).",
                unit="W/m",
                symbol="q",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("warm_up_condensate", "Condensate formed in heating the metal from T₀ to T_s.", "kg", "m_w"),
            Output("warm_up_condensate_rate", "Average condensate rate over the warm-up time.", "kg/h", "ṁ_w"),
            Output("running_condensate_rate", "Condensate rate from the heat loss once warm.", "kg/h", "ṁ_r"),
            Output("metal_mass", "Total metal mass heated.", "kg", "M", intermediate=True),
            Output("warm_up_heat", "Heat taken up by the metal.", "MJ", "Q_w", intermediate=True),
        ),
        formulas=(
            "M = m_p·L + M_f",
            "m_w = M·c·(T_s − T_0)/h_fg",
            "ṁ_w = m_w/t",
            "ṁ_r = q·L/h_fg",
        ),
        assumptions=(
            "All the heat to warm the metal comes from condensing steam at the saturation temperature.",
            "The metal ends at the steam temperature; the insulation's own heat capacity is neglected "
            "(add its mass to the extra mass with a scaled specific heat if it matters).",
            "The condensate leaves saturated; no subcooling is credited.",
        ),
        limitations=(
            "The warm-up rate is an average; the actual rate peaks at the start, when the metal is coldest. "
            "Trap manufacturers apply start-up margins to cover this; none is applied here.",
            "During warm-up the heat loss is also present but smaller than in running; it is not added to "
            "the warm-up rate.",
            "Does not size the trap or the drain pocket; it gives the load they must pass.",
        ),
        sources=(HEAT_BALANCE,),
        related=("mechanical/P-101", "mechanical/P-801", "mechanical/P-802", "mechanical/P-414"),
        formula=_formula,
    )
)
