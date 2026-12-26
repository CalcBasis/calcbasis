"""mechanical/U-7202 — hydrogenation batch."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GAS_CONSTANT, ZERO, missing, own, positive, temperature

CALC_ID = "mechanical/U-7202"


def _formula(v, ctx):
    moles = v["equivalents"] * v["conversion"] * v["substrate_mass"] / v["molar_mass"]
    normal = moles * GAS_CONSTANT * ZERO / 101.325
    out = {"hydrogen_moles": moles, "hydrogen_mass": 2.016 * moles, "hydrogen_volume": normal}
    times = []
    if v["gas_liquid_transfer"] is not None:
        if v["solubility"] is None:
            raise missing(CALC_ID, "the transfer needs the solubility.", "Give solubility.")
        out["time_transfer"] = moles / (3.6 * v["gas_liquid_transfer"] * v["solubility"] * v["volume"])
        times.append(out["time_transfer"])
    heat = None
    if v["reaction_enthalpy"] is not None:
        heat = out["heat_total"] = -v["reaction_enthalpy"] * moles
    if v["cooling_power"] is not None:
        if heat is None:
            raise missing(CALC_ID, "the cooling needs the heat of reaction.", "Give reaction_enthalpy.")
        out["time_cooling"] = heat / (3.6 * v["cooling_power"])
        times.append(out["time_cooling"])
    if times:
        out["time_shortest"] = max(times)
        if max(times) > 0.0:
            out["supply_highest"] = normal / max(times)
    wanted = v["wanted_time"]
    if wanted is not None:
        out["supply_wanted"] = normal / wanted
        if v["solubility"] is not None:
            out["transfer_needed"] = moles / (3.6 * v["solubility"] * v["volume"] * wanted)
        if heat is not None:
            out["heat_wanted"] = heat / (3.6 * wanted)
        if times and wanted < max(times):
            ctx.warn("too_short", "The wanted time is shorter than transfer or cooling allow.")
    if v["vessel_volume"] is not None:
        out["buffer_drop"] = 0.01 * moles * GAS_CONSTANT * (v["vessel_temperature"] + ZERO) / v["vessel_volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydrogenation batch: hydrogen consumption, supply and shortest time",
        version="1.0.0",
        summary=(
            "Hydrogen for a batch from the amount of substrate and its equivalents, the mean and the highest "
            "supply flow, the shortest time allowed by the gas-liquid transfer and by the cooling, and the "
            "transfer coefficient for a wanted time."
        ),
        keywords=(
            "hydrogenation",
            "hydrogen consumption",
            "hydrogenation time",
            "hydrogen uptake batch",
            "autoclave hydrogen supply",
            "kLa needed",
            "加氢釜",
            "耗氢量",
            "供氢",
            "加氢反应时间",
            "氢气用量",
            "气液传质系数",
        ),
        inputs=(
            positive("substrate_mass", "Mass of the substrate in the batch, pure.", "kg", "m_S"),
            positive("molar_mass", "Molar mass of the substrate.", "g/mol", "M_S"),
            positive(
                "equivalents", "Moles of hydrogen taken up by one mole of substrate at complete conversion.", "1", "z_H"
            ),
            Param(
                "conversion",
                "Conversion of the substrate.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="complete",
            ),
            positive("volume", "Volume of the liquid.", "m**3", "V"),
            positive(
                "solubility",
                "Concentration of hydrogen in the liquid at equilibrium with the gas at the working pressure.",
                "mol/m**3",
                "C_e",
                required=False,
            ),
            positive(
                "gas_liquid_transfer",
                "Gas-liquid transfer coefficient times surface per volume of liquid.",
                "1/s",
                "k_La",
                required=False,
            ),
            Param(
                "reaction_enthalpy",
                "Heat of reaction per mole of hydrogen: negative if heat is released.",
                unit="kJ/mol",
                symbol="Δ H",
                hard_min=-1000.0,
                hard_max=0.0,
                required=False,
            ),
            positive("cooling_power", "Heat that the cooling can take away.", "kW", "Q_c", required=False),
            positive("wanted_time", "Wanted time of reaction.", "h", "θ_w", required=False),
            positive(
                "vessel_volume",
                "Volume of a hydrogen buffer or of the gas space, for the drop of its pressure.",
                "m**3",
                "V_b",
                required=False,
            ),
            temperature(
                "vessel_temperature",
                "Temperature of the hydrogen in the buffer.",
                "t_b",
                required=False,
                default=20.0,
                default_reason="surroundings",
            ),
        ),
        outputs=(
            Output("hydrogen_moles", "Hydrogen taken up.", "kmol", "n_H"),
            Output("hydrogen_mass", "Mass of the hydrogen.", "kg", "m_H"),
            Output("hydrogen_volume", "Volume of the hydrogen at 0 °C and 1 atm.", "m**3", "V_H"),
            Output("time_transfer", "Shortest time by the gas-liquid transfer.", "h", "θ_t"),
            Output("time_cooling", "Shortest time by the cooling.", "h", "θ_c"),
            Output("time_shortest", "Longer of both times.", "h", "θ_m"),
            Output("supply_highest", "Hydrogen flow at 0 °C and 1 atm at the shortest time.", "m**3/h", "q_m"),
            Output("transfer_needed", "Transfer coefficient for the wanted time.", "1/s", "k_w"),
            Output("supply_wanted", "Mean hydrogen flow at 0 °C and 1 atm for the wanted time.", "m**3/h", "q_w"),
            Output("heat_total", "Heat released.", "MJ", "Q_t"),
            Output("heat_wanted", "Mean heat flow for the wanted time.", "kW", "Q_w"),
            Output("buffer_drop", "Drop of the pressure of the buffer.", "bar", "Δ p_b"),
        ),
        formulas=(
            "n_H = z_H·X·m_S/M_S, V_H = 22.414·n_H, m_H = 2.016·n_H",
            "θ_t = n_H/(3.6·k_La·C_e·V), θ_c = Q_t/(3.6·Q_c), Q_t = −ΔH·n_H, θ_m = max(θ_t, θ_c)",
            "q_m = V_H/θ_m, q_w = V_H/θ_w, k_w = n_H/(3.6·C_e·V·θ_w), Q_w = Q_t/(3.6·θ_w)",
            "Δp_b = 0.01·n_H·R·T_b/V_b",
        ),
        assumptions=(
            (
                "Constant pressure during the reaction. At the shortest time the catalyst uses up all the hydrogen "
                "that dissolves, so the liquid holds none."
            ),
            "Hydrogen as an ideal gas; at 100 bar this is off by about 6 %.",
        ),
        limitations=(
            "Near the end the substrate gets scarce and the reaction slows down; add time for it.",
            "Leaks, purging and hydrogen dissolved in the liquid come on top.",
            "Hydrogen needs explosion protection and materials that resist it.",
        ),
        sources=(
            own(
                "Mole and heat balance of a hydrogenation",
                "Uptake by the stoichiometry, transfer with an empty liquid and heat by the uptake; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-7201",
            "mechanical/S-5008",
            "mechanical/U-5001",
        ),
        formula=_formula,
    )
)
