"""mechanical/H-6009 — insulated pipe in a shallow concrete trench."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import coefficient, fraction, positive, scope_error, temperature

CALC_ID = "mechanical/H-6009"


UFC_TRENCH = Source(
    title="UFC 3-430-09 Exterior Mechanical Utility Distribution, 31 July 2026",
    publisher="U.S. Department of Defense, Unified Facilities Criteria",
    year=2026,
    license_status="method_cited",
    section="Sections 2-5.7 to 2-5.7.2, equations 2-1 and 2-2",
    url="https://digital.wbdg.org/versions/0a372c8c-9cd3-4fa0-ab9d-9874243d63dd",
    note="Read for the heat loss formula with its values for the air of the trench (75 °F) and for the coefficient in "
    "still air, for the yearly owning cost and for the life of 25 years.",
)


def _formula(v, ctx):
    bore, pipe = v["bore"] / 2000.0, v["pipe_diameter"] / 2000.0
    if bore >= pipe:
        raise scope_error(CALC_ID, "the bore is not smaller than the pipe.", "Check the diameters.")
    if v["fluid_temperature"] <= v["trench_temperature"]:
        raise scope_error(
            CALC_ID, "the fluid is not warmer than the air of the trench.", "Use mechanical/H-1002 for cold lines."
        )
    rate, life = v["discount_rate"], v["life"]
    worth = -math.expm1(-life * math.log1p(rate)) / rate if rate > 1e-9 else life
    rows = []
    for row in v["choices"]:
        outer = pipe + row["thickness"] / 1000.0
        resistance = (
            math.log(pipe / bore) / v["pipe_conductivity"] + math.log(outer / pipe) / v["insulation_conductivity"]
        )
        loss = 2.0 * math.pi * (v["fluid_temperature"] - v["trench_temperature"])
        loss /= resistance + 1.0 / (v["coefficient"] * outer)
        heat = loss * v["operating_hours"] / 1000.0
        rows.append((row["installed_cost"] / worth + heat * v["heat_price"], loss, row, outer, heat))
    counted = v["heat_price"] > 0.0 and any(row["installed_cost"] > 0.0 for row in v["choices"])
    total, loss, row, outer, heat = min(rows, key=(lambda r: r[0]) if counted else (lambda r: r[1]))
    out = {
        "best_thickness": row["thickness"],
        "heat_loss": loss,
        "surface_temperature": v["trench_temperature"] + loss / (2.0 * math.pi * outer * v["coefficient"]),
        "yearly_heat": heat,
        "first_heat_loss": rows[0][1],
    }
    if counted:
        out |= {
            "owning_cost": row["installed_cost"] / worth,
            "heat_cost": heat * v["heat_price"],
            "total_cost": total,
            "worth_factor": worth,
        }
        if len(rows) > 1 and row["thickness"] == max(r["thickness"] for r in v["choices"]):
            ctx.warn("thickest", "The thickest insulation of the table is the best: compare still thicker ones.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heating pipe in a shallow trench: heat loss and best insulation (UFC 3-430-09)",
        version="1.0.0",
        summary=(
            "Heat loss per length of an insulated steam or hot water pipe in a shallow concrete trench by the "
            "formula of the U.S. military criteria, with the yearly cost of each insulation thickness offered and "
            "the best of them."
        ),
        keywords=(
            "shallow concrete trench heat distribution",
            "UFC 3-430-09 heat loss",
            "steam pipe trench heat loss",
            "heat distribution line insulation thickness",
            "annual owning cost pipe insulation",
            "浅沟敷设管道热损失",
            "供热管沟保温厚度",
            "蒸汽管沟散热",
            "地沟敷设保温经济厚度",
            "热力管沟",
        ),
        inputs=(
            positive("bore", "Inner diameter of the pipe.", "mm", "d_i"),
            positive("pipe_diameter", "Outer diameter of the pipe.", "mm", "d_o"),
            positive("pipe_conductivity", "Thermal conductivity of the pipe.", "W/(m*K)", "K_p"),
            positive("insulation_conductivity", "Thermal conductivity of the insulation.", "W/(m*K)", "K_i"),
            Param(
                "choices",
                "Insulation thicknesses to compare.",
                kind="table",
                fields=(
                    positive("thickness", "Thickness of the insulation.", "mm", "s_i"),
                    Param(
                        "installed_cost",
                        "Installed cost per length of the line with this insulation, in any currency.",
                        unit="1/m",
                        symbol="C_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="heat loss alone",
                    ),
                ),
                min_rows=1,
                max_rows=12,
            ),
            temperature("fluid_temperature", "Temperature of the steam or water.", "t_f"),
            temperature(
                "trench_temperature",
                "Temperature of the air in the trench.",
                "t_a",
                required=False,
                default=23.9,
                default_reason="75 °F, the value of UFC 3-430-09",
            ),
            coefficient(
                "coefficient",
                "Coefficient on the outside of the insulation.",
                "h_a",
                required=False,
                default=11.36,
                default_reason="2.0 Btu/(h·ft²·°F) for still air, the value of UFC 3-430-09",
            ),
            Param(
                "operating_hours",
                "Hours per year at temperature.",
                unit="h",
                symbol="τ",
                hard_min=0.0,
                hard_max=8784.0,
                default=8760.0,
                default_reason="hot all year",
            ),
            Param(
                "heat_price",
                "Price of the heat per kilowatt-hour, in the currency of the installed cost.",
                unit="1/(kW*h)",
                symbol="c_H",
                hard_min=0.0,
                default=0.0,
                default_reason="heat loss alone",
            ),
            fraction(
                "discount_rate",
                "Yearly discount rate.",
                "i",
                required=False,
                default=0.03,
                default_reason="an assumption: take the rate published for NIST Handbook 135",
            ),
            Param(
                "life",
                "Years over which the cost is spread.",
                unit="1",
                symbol="n",
                hard_min=1.0,
                hard_max=100.0,
                default=25.0,
                default_reason="the value of UFC 3-430-09",
            ),
        ),
        outputs=(
            Output(
                "best_thickness",
                "Thickness with the lowest yearly cost, or with the lowest loss when no cost is given.",
                "mm",
                "s_b",
            ),
            Output("heat_loss", "Heat loss per length with it.", "W/m", "Q"),
            Output("surface_temperature", "Temperature of its surface.", "degC", "t_s"),
            Output("yearly_heat", "Heat lost per length and year.", "kW*h/m", "E"),
            Output("owning_cost", "Yearly owning cost per length.", "1/m", "C_o"),
            Output("heat_cost", "Yearly cost of the lost heat per length.", "1/m", "C_h"),
            Output("total_cost", "Sum of both.", "1/m", "C_t"),
            Output("first_heat_loss", "Heat loss per length with the first thickness of the table.", "W/m", "Q_1"),
            Output("worth_factor", "Series present worth factor.", "1", "P"),
        ),
        formulas=(
            "Q = 2·π·(t_f − t_a)/[ln(r_p/r)/K_p + ln(r_i/r_p)/K_i + 1/(h_a·r_i)]",
            "r = d_i/2, r_p = d_o/2, r_i = r_p + s_i",
            "C_o = C_i/P, P = [1 − (1 + i)^(−n)]/i",
            "E = Q·τ/1000, C_h = E·c_H, C_t = C_o + C_h",
            "t_s = t_a + Q/(2·π·r_i·h_a)",
        ),
        assumptions=(
            (
                "The trench air keeps the given temperature: the resistance of the trench and the soil is left out, "
                "which gives a loss on the safe side."
            ),
            "The fluid has the same temperature as the inside of the pipe.",
            "One pipe; each pipe in the trench is worked out by itself.",
        ),
        limitations=(
            (
                "The criteria ask for this comparison when the line is longer than 152.5 m (500 ft), and for a "
                "thickness not below that of ASHRAE 90.1."
            ),
            "Wet insulation loses many times more.",
            "Pipes laid straight in the ground: see mechanical/P-812.",
        ),
        sources=(UFC_TRENCH,),
        related=(
            "mechanical/P-812",
            "mechanical/H-5105",
            "mechanical/H-5111",
            "mechanical/H-6010",
        ),
        formula=_formula,
    )
)
