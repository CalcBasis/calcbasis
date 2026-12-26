"""mechanical/N-8404 — electricity the secondary refrigerant pumps take for the cold they carry."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_158_SYSTEM

CALC_ID = "mechanical/N-8404"


def _formula(v, ctx):
    rows = v["pumps"]
    cold = v["cold"] * 1000.0
    powers = [9.80665 * row["flow"] * row["head"] / (row["efficiency"] * 0.90 * 0.98) for row in rows]
    power = sum(powers)
    differences = {"charging": 3.4, "series_discharge": 8.0, "parallel_discharge": 5.0}
    difference = v["temperature_difference"] or differences[v["mode"]]
    out = {
        "ecr": power / cold,
        "pump_power": power / 1000.0,
        "difference_used": difference,
        "largest_pump": max(powers) / 1000.0,
        "total_flow": sum(row["flow"] for row in rows),
        "carried": sum(row["flow"] for row in rows) * v["specific_heat"] * difference / 1000.0,
    }
    if v["flow_coefficient"] is not None and v["resistance_coefficient"] is not None:
        limit = v["flow_coefficient"] * v["resistance_coefficient"] / (v["specific_heat"] * difference)
        out["limit"] = limit
        out["utilization"] = out["ecr"] / limit
        if out["ecr"] > limit:
            ctx.warn("over_limit", "The pumps take more electricity for the cold they carry than the standard allows.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name=("Secondary refrigerant pumps of an ice storage system: electricity for the cold carried (ECR, JGJ 158)"),
        version="1.0.0",
        summary=(
            "Ratio of the power of the secondary refrigerant pumps to the cold they carry after clause 3.3.5 of "
            "JGJ 158, with the limit that follows from the coefficients of the standard, the specific heat of the "
            "solution and the temperature difference of the operating mode."
        ),
        keywords=(
            "ECR secondary refrigerant pump",
            "electricity for cold carried",
            "ice storage pump power",
            "耗电输冷比",
            "载冷剂循环泵",
            "蓄冰系统水泵",
            "乙二醇泵功率",
            "输送能效",
        ),
        inputs=(
            Param(
                "pumps",
                "Secondary refrigerant pumps that run in this mode.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    Param(
                        "flow", "Mass flow of one pump.", unit="kg/s", symbol="m", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "head",
                        "Design head of one pump, in metres of water.",
                        unit="m",
                        symbol="H",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "efficiency",
                        "Efficiency of this pump at its design point.",
                        symbol="η_b",
                        hard_min=0.1,
                        hard_max=1.0,
                        default=0.7,
                        default_reason="a usual pump of this size",
                    ),
                ),
            ),
            Param(
                "cold",
                "Cold the pumps carry in this mode.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mode",
                "Mode the pumps are chosen for, which sets the temperature difference of the limit: 3.4 K while the store is charged, 8 K while it is released in series, 5 K while it is released in parallel.",
                kind="choice",
                choices=("charging", "series_discharge", "parallel_discharge"),
                default="charging",
                default_reason="the mode the pumps are usually chosen for",
            ),
            Param(
                "temperature_difference",
                "Temperature difference of the limit, when it is not the one of the mode.",
                unit="delta_degC",
                symbol="ΔT",
                hard_min=0.5,
                hard_max=20.0,
                required=False,
            ),
            Param(
                "specific_heat",
                "Specific heat of the secondary refrigerant, from annex B of the standard for the concentration in use.",
                unit="J/(kg*K)",
                symbol="C_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5000.0,
                default=3500.0,
                default_reason="ethylene glycol of about 25 % by mass",
            ),
            Param(
                "flow_coefficient",
                "Coefficient A of the standard, which belongs to the flow of the pump, from table 3.3.5-1.",
                unit="1",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=40.0,
                required=False,
            ),
            Param(
                "resistance_coefficient",
                "Coefficient B of the standard, which stands for the head the parts of the plant are allowed to take, from table 3.3.5-2 added up along the flow path.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                required=False,
            ),
        ),
        outputs=(
            Output("ecr", "Electricity the pumps take for the cold they carry.", "1", "ECR"),
            Output("pump_power", "Power of all the pumps.", "kW", "N"),
            Output("limit", "Limit the standard sets.", "1", "ECR_l"),
            Output(
                "utilization",
                "The ratio over the limit. Above 1 the pumps take more than the standard allows.",
                "1",
                "u",
            ),
            Output("difference_used", "Temperature difference that was used for the limit.", "delta_degC", "ΔT"),
            Output("largest_pump", "Power of the largest pump.", "kW", "N_1"),
            Output("total_flow", "Mass flow of all the pumps together.", "kg/s", "Σm"),
            Output(
                "carried",
                "Cold one pump carries at the temperature difference of the mode, for a check of the flows.",
                "kW",
                "Q_m",
            ),
        ),
        formulas=(
            "ECR = N/Q = 11.136·Σ[m·H/(η_b·Q)]",
            "ECR ≤ A·B/(C_p·ΔT)",
            "N = Σ[9.81·m·H/(η_b·η_d·η_c)], with η_d = 0.90 and η_c = 0.98",
        ),
        assumptions=(
            (
                "The factor 11.136 holds the motor efficiency of 0.90 and the drive efficiency of 0.98 that the "
                "explanation of the clause names."
            ),
            "The head is given in metres of water, as the clause does.",
            "Every pump in the table runs at the same time in this mode.",
        ),
        limitations=(
            (
                "The standard prints the cold in kilowatts while the right hand side has the specific heat in "
                "J/(kg·K). Both sides are ratios of power to power, so the cold has to be taken in watts; that is how "
                "it is worked out here."
            ),
            (
                "The coefficients A and B come from the two tables of the clause, which are not part of this "
                "calculation. A follows from the flow of the pump, B from the parts the flow passes: add the columns "
                "of the table along the path, and for a parallel system take the largest sum of two of them."
            ),
            (
                "The limit is a limit for the design. A pump that runs at part load most of the year can still take "
                "more electricity over the year than a pump that just meets it."
            ),
            (
                "Only the secondary refrigerant pumps are meant. For the chilled water pumps on the other side of the "
                "exchanger use the ratio of GB 50736, which mechanical/N-7104 works out."
            ),
        ),
        sources=(JGJ_158_SYSTEM,),
        related=(
            "mechanical/N-8401",
            "mechanical/N-8403",
            "mechanical/N-7104",
            "mechanical/N-7103",
        ),
        formula=_formula,
    )
)
