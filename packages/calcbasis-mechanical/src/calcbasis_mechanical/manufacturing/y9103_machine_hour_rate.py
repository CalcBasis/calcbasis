"""mechanical/Y-9103 — machine hour rate."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MONEY, scope_error

CALC_ID = "mechanical/Y-9103"


def _formula(v, ctx):
    hours = v["productive_hours"]
    if hours > 8784.0:
        raise scope_error(CALC_ID, "a year has no more than 8784 hours.", "Check productive_hours.")
    if v["residual"] > v["price"]:
        raise scope_error(CALC_ID, "the machine gains value.", "Check price and residual.")
    parts = {
        "depreciation": (v["price"] - v["residual"]) / v["life"] / hours,
        "interest_cost": v["interest"] / 100.0 * 0.5 * (v["price"] + v["residual"]) / hours,
        "space_rate": v["floor_area"] * v["space_cost"] / hours,
        "maintenance_rate": v["maintenance"] / hours,
        "energy_rate": v["power"] * v["power_share"] / 100.0 * v["energy_price"],
    }
    machine = sum(parts.values()) + v["consumables"]
    labour = v["workers"] * v["wage"]
    return parts | {
        "machine_rate": machine,
        "labour_rate": labour,
        "hour_rate": (machine + labour) * (1.0 + v["overhead"] / 100.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Machine hour rate",
        version="1.0.0",
        summary="Cost of one hour of a machine from depreciation, interest, space, maintenance, energy, consumables and labour over the hours it really works.",
        keywords=(
            "machine hour rate",
            "hourly rate CNC",
            "depreciation",
            "shop rate",
            "机时费",
            "机床小时费率",
            "折旧",
            "小时成本",
        ),
        inputs=(
            Param("price", "Price with installation.", symbol="K_m", hard_min=0.0),
            Param(
                "residual",
                "Value at the end.",
                symbol="K_r",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param("life", "Years of use.", unit="year", symbol="n_y", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "interest",
                "Interest per year on the mean value.",
                unit="percent",
                symbol="i",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "floor_area",
                "Floor space.",
                unit="m**2",
                symbol="A_f",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "space_cost",
                "Cost of one square metre per year.",
                symbol="k_f",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "maintenance",
                "Maintenance per year.",
                symbol="K_w",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "power",
                "Rated power.",
                unit="kW",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "power_share",
                "Mean power over rated power.",
                unit="percent",
                symbol="φ",
                required=False,
                default=100.0,
                default_reason="on the safe side",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "energy_price",
                "Price of one kilowatt hour.",
                symbol="k_e",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "consumables",
                "Tools, coolant and the like per hour.",
                symbol="k_c",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "wage",
                "Cost of a worker per hour with charges.",
                symbol="k_w",
                required=False,
                default=0.0,
                default_reason="without labour",
                hard_min=0.0,
            ),
            Param(
                "workers",
                "Workers per machine; below 1 when one worker runs several.",
                symbol="n_w",
                required=False,
                default=1.0,
                default_reason="one worker",
                hard_min=0.0,
            ),
            Param(
                "productive_hours",
                "Hours per year that can be charged.",
                unit="hour",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "overhead",
                "Overhead on the sum.",
                unit="percent",
                symbol="o",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("hour_rate", "Cost of one hour with labour and overhead.", "1", "k_h"),
            Output("machine_rate", "Cost of one hour of the machine alone.", "1", "k_M"),
            Output("depreciation", "Depreciation per hour.", "1", "k_1"),
            Output("interest_cost", "Interest per hour.", "1", "k_2"),
            Output("space_rate", "Space per hour.", "1", "k_3"),
            Output("maintenance_rate", "Maintenance per hour.", "1", "k_4"),
            Output("energy_rate", "Energy per hour.", "1", "k_5"),
            Output("labour_rate", "Labour per hour.", "1", "k_6"),
        ),
        formulas=(
            "k_1 = (K_m − K_r)/(n_y·H), k_2 = i·(K_m + K_r)/(2·H)",
            "k_3 = A_f·k_f/H, k_4 = K_w/H, k_5 = φ·P·k_e, k_6 = n_w·k_w",
            "k_M = Σ k_1…k_5 + k_c, k_h = (k_M + k_6)·(1 + o)",
        ),
        assumptions=(
            "All money is in one currency; straight depreciation over the years of use.",
            "The mean value that carries interest is half of the first and the last value.",
        ),
        limitations=(
            "The productive hours decide: hours planned but not sold make the real rate higher.",
            "Tax rules for depreciation are another matter.",
        ),
        sources=(MONEY,),
        related=(
            "mechanical/Y-9101",
            "mechanical/Y-1401",
            "mechanical/Y-9005",
            "mechanical/Y-7403",
        ),
        formula=_formula,
    )
)
