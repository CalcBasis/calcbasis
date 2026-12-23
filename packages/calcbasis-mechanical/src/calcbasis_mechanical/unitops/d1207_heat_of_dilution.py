"""mechanical/D-1207 — heat of diluting or concentrating a solution."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, WATER_HEAT, positive, share

CALC_ID = "mechanical/D-1207"


def _formula(v, ctx):
    x1, x2 = v["start_fraction"], v["end_fraction"]
    if not 0.0 < x2 < x1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the solution must be weaker after the dilution than before.",
            hint="For concentrating, enter the strong solution as the start and read the heat with the opposite sign.",
        )
    m1 = v["start_mass"]
    moles = 1000.0 * m1 * x1 / v["molar_mass"]
    end = m1 * x1 / x2
    water = end - m1
    heat = moles * (v["start_heat_of_solution"] - v["end_heat_of_solution"])  # kJ set free
    c1, c2 = v["start_specific_heat"] / 1000.0, v["end_specific_heat"] / 1000.0
    carried = m1 * c1 * (v["start_temperature"] - 25.0) + water * WATER_HEAT * (v["water_temperature"] - 25.0)
    mixed = 25.0 + (carried + heat) / (end * c2)
    if mixed > 100.0:
        ctx.warn(
            "may_boil", "Without cooling the mixture may boil: add the strong solution slowly to the water and cool."
        )
    if mixed < 0.0:
        ctx.warn("may_freeze", "Without heating the mixture may freeze.")
    out = {
        "heat_released": heat / 1000.0,
        "water_added": water,
        "end_mass": end,
        "mixing_temperature": mixed,
        "temperature_rise": heat / (end * c2),
        "heat_per_solute": heat / (m1 * x1),
    }
    if v["wanted_temperature"] is not None:
        out["cooling_duty"] = end * c2 * (mixed - v["wanted_temperature"]) / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat of dilution and mixing temperature",
        version="1.0.0",
        summary=(
            "Heat that is set free when a strong acid, lye or salt solution is diluted with water, the "
            "temperature of the mixture without cooling, and the heat to remove to reach a wanted temperature."
        ),
        keywords=(
            "heat of dilution",
            "heat of solution",
            "diluting sulfuric acid",
            "mixing temperature",
            "caustic dilution",
            "稀释热",
            "浓缩热",
            "溶解热",
            "硫酸稀释",
            "混合温度",
        ),
        inputs=(
            positive("start_mass", "Mass of the strong solution.", "kg", "m_1"),
            share("start_fraction", "Mass fraction of solute in the strong solution.", "x_1"),
            share("end_fraction", "Mass fraction of solute after the dilution.", "x_2"),
            positive("molar_mass", "Molar mass of the solute.", "g/mol", "M_s"),
            Param(
                "start_heat_of_solution",
                "Integral heat of solution at the start fraction and 25 °C, per mole of solute. Negative when dissolving sets heat free.",
                unit="kJ/mol",
                symbol="H_1",
            ),
            Param(
                "end_heat_of_solution",
                "Integral heat of solution at the end fraction and 25 °C, with the same sign rule.",
                unit="kJ/mol",
                symbol="H_2",
            ),
            positive("start_specific_heat", "Specific heat of the strong solution.", "J/(kg*K)", "c_1"),
            positive("end_specific_heat", "Specific heat of the diluted solution.", "J/(kg*K)", "c_2"),
            Param(
                "start_temperature",
                "Temperature of the strong solution.",
                unit="degC",
                symbol="t_1",
                required=False,
                default=25.0,
                default_reason="room temperature",
                hard_min=-50.0,
                hard_max=300.0,
            ),
            Param(
                "water_temperature",
                "Temperature of the water.",
                unit="degC",
                symbol="t_w",
                required=False,
                default=25.0,
                default_reason="room temperature",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "wanted_temperature",
                "Temperature wanted after cooling.",
                unit="degC",
                symbol="t_2",
                required=False,
                hard_min=-50.0,
                hard_max=300.0,
            ),
        ),
        outputs=(
            Output("heat_released", "Heat set free by the dilution. Negative if it takes up heat.", "MJ", "Q_d"),
            Output("water_added", "Water to add.", "kg", "m_w"),
            Output("end_mass", "Mass of the diluted solution.", "kg", "m_2"),
            Output("mixing_temperature", "Temperature of the mixture without cooling.", "degC", "t_m"),
            Output("temperature_rise", "Share of the heat of dilution in the rise.", "delta_degC", "Δt_d"),
            Output("heat_per_solute", "Heat set free per kg of solute.", "kJ/kg", "q_s"),
            Output("cooling_duty", "Heat to remove to reach the wanted temperature.", "MJ", "Q_c"),
        ),
        formulas=(
            "n_s = 1000·m_1·x_1/M_s",
            "m_2 = m_1·x_1/x_2, m_w = m_2 − m_1",
            "Q_d = n_s·(H_1 − H_2)/1000",
            "Δt_d = 1000·Q_d/(m_2·c_2/1000)",
            "t_m = 25 + [m_1·c_1/1000·(t_1 − 25) + 4.186·m_w·(t_w − 25)]/(m_2·c_2/1000) + Δt_d",
            "q_s = 1000·Q_d/(m_1·x_1)",
            "Q_c = m_2·c_2/1000·(t_m − t_2)/1000",
        ),
        assumptions=(
            ("The heats of solution hold at 25 °C, and the specific heats do not change with temperature."),
            ("No heat is lost to the surroundings."),
        ),
        limitations=(
            ("Take the heats of solution from a table for your solute; the calculation holds none."),
            ("If the mixture boils, the temperature stays at the boiling point and steam carries heat away."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-1204",
            "mechanical/D-2001",
        ),
        formula=_formula,
    )
)
