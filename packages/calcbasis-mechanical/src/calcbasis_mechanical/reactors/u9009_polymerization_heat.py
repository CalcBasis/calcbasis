"""mechanical/U-9009 — heat of a polymerization reactor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ZERO, missing, nonnegative, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-9009"


def _formula(v, ctx):
    whole = -v["polymerization_enthalpy"] * v["monomer_mass"] / v["molar_mass"]
    heat = whole * v["conversion"]
    mean = heat / (3.6 * v["time"])
    peak = v["peak_factor"] * mean + v["stirrer_power"]
    if v["total_mass"] < v["monomer_mass"]:
        raise scope_error(CALC_ID, "the content weighs less than its monomer.", "Check total_mass.")
    out = {
        "heat_total": heat,
        "heat_mean": mean,
        "heat_peak": peak,
        "adiabatic_rise": 1000.0 * whole / (v["total_mass"] * v["specific_heat"]),
    }
    if (v["heat_transfer"] is None) != (v["area"] is None):
        raise missing(CALC_ID, "the cooling needs the coefficient and the surface.", "Give heat_transfer and area.")
    if v["heat_transfer"] is None or v["process_temperature"] is None:
        return out
    transfer = v["heat_transfer"] * v["area"] / 1000.0
    out["coolant_needed"] = v["process_temperature"] - peak / transfer
    if out["coolant_needed"] < -ZERO:
        del out["coolant_needed"]
    if v["coolant_temperature"] is not None:
        if v["coolant_temperature"] >= v["process_temperature"]:
            raise scope_error(CALC_ID, "the coolant is not colder than the content.", "Check the temperatures.")
        capacity = transfer * (v["process_temperature"] - v["coolant_temperature"])
        out |= {"cooling_capacity": capacity, "use": peak / capacity}
        if capacity > v["stirrer_power"]:
            out["time_shortest"] = v["peak_factor"] * heat / (3.6 * (capacity - v["stirrer_power"]))
        if peak > capacity:
            ctx.warn("cooling_short", "The surface cannot take away the highest load.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Polymerization reactor: heat released, cooling load and batch time",
        version="1.0.0",
        summary=(
            "Heat released by a polymerization, mean and peak cooling load, the adiabatic temperature rise if the "
            "cooling fails, the heat the jacket can take away and the shortest batch time with it."
        ),
        keywords=(
            "heat of polymerization",
            "polymerization reactor cooling",
            "adiabatic rise polymerization",
            "jacket cooling polymerization",
            "peak heat load",
            "batch time polymerization",
            "聚合热",
            "聚合釜冷却",
            "聚合反应放热",
            "夹套冷却",
            "冷却负荷",
            "绝热温升",
        ),
        inputs=(
            positive("monomer_mass", "Mass of the monomer in the batch.", "kg", "m_M"),
            positive("molar_mass", "Molar mass of the monomer.", "g/mol", "M_M"),
            Param(
                "polymerization_enthalpy",
                "Heat of polymerization per mole of monomer: negative, since heat is released.",
                unit="kJ/mol",
                symbol="Δ H",
                hard_min=-1000.0,
                hard_max=0.0,
            ),
            Param(
                "conversion",
                "Conversion of the monomer.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="complete",
            ),
            positive("time", "Time of the reaction.", "h", "θ_g"),
            Param(
                "peak_factor",
                "Highest heat flow over the mean one.",
                unit="1",
                symbol="f_p",
                hard_min=1.0,
                required=False,
                default=1.0,
                default_reason="even release, as with a dosed monomer; a batch often has 1.5 to 3",
            ),
            positive("total_mass", "Mass of the whole content: monomer, polymer, water or solvent.", "kg", "m_t"),
            positive("specific_heat", "Mean specific heat capacity of the content.", "kJ/(kg*K)", "c_p"),
            nonnegative(
                "stirrer_power",
                "Power of the stirrer that ends up in the content.",
                "kW",
                "P_s",
                required=False,
                default=0.0,
                default_reason="neglected",
            ),
            positive(
                "heat_transfer",
                "Overall heat transfer coefficient of jacket or coil at the thickest state.",
                "W/(m**2*K)",
                "U",
                required=False,
            ),
            positive("area", "Cooling surface.", "m**2", "A_h", required=False),
            temperature("process_temperature", "Temperature of the content.", "t_p", required=False),
            temperature("coolant_temperature", "Mean temperature of the coolant.", "t_c", required=False),
        ),
        outputs=(
            Output("heat_total", "Heat released.", "MJ", "Q_t"),
            Output("heat_mean", "Mean heat flow of the reaction.", "kW", "Q_m"),
            Output("heat_peak", "Highest cooling load, with the stirrer.", "kW", "Q_p"),
            Output(
                "adiabatic_rise",
                "Temperature rise without cooling, for all the monomer converted.",
                "delta_degC",
                "Δ t_ad",
            ),
            Output("cooling_capacity", "Heat that the surface can take away.", "kW", "Q_c"),
            Output("use", "Highest load over the heat that can be taken away.", "1", "n_Q"),
            Output("time_shortest", "Shortest time that the cooling allows.", "h", "θ_m"),
            Output("coolant_needed", "Coolant temperature needed for the highest load.", "degC", "t_n"),
        ),
        formulas=(
            "Q_t = −ΔH·X·m_M/M_M, Q_m = Q_t/(3.6·θ_g), Q_p = f_p·Q_m + P_s",
            "Δt_ad = 1000·(−ΔH)·m_M/(M_M·m_t·c_p)",
            "Q_c = U·A_h·(t_p − t_c)/1000, n_Q = Q_p/Q_c, t_n = t_p − 1000·Q_p/(U·A_h)",
            "θ_m = f_p·Q_t/[3.6·(Q_c − P_s)]",
        ),
        assumptions=(
            "Constant temperature of the content; losses to the surroundings are neglected.",
            "The adiabatic rise takes all the monomer as unreacted at the failure, the worst case.",
        ),
        limitations=(
            "The heat transfer coefficient falls as the content gets thick. Use its value at the end.",
            "The gel effect can make the peak much higher than the mean.",
            "Heating the cold feed of a dosed reactor takes up heat, which is not counted here.",
            "A safety assessment needs a specialist and the local rules.",
        ),
        sources=(
            own(
                "Heat balance of the reactor",
                "Heat released by the converted monomer against the heat taken away by the surface; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-9004",
            "mechanical/U-5009",
            "mechanical/U-8002",
        ),
        formula=_formula,
    )
)
