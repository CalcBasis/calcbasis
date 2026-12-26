"""mechanical/Y-7403 — cost of an additively made part."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BUILD_COST, scope_error

CALC_ID = "mechanical/Y-7403"


def _formula(v, ctx):
    if v["running_hours"] > 8784.0:
        raise scope_error(CALC_ID, "a year has no more than 8784 hours.", "Check running_hours.")
    rate = (v["machine_price"] / v["write_off"] + v["upkeep"]) / v["running_hours"]
    good = 1.0 - v["failure"] / 100.0
    share = 1.0 / (v["parts"] * good)
    machine = rate * v["build_time"] * share
    material = v["part_mass"] * (1.0 + v["material_loss"] / 100.0) * v["material_price"] / good
    energy = v["mean_power"] * v["energy_price"] * v["build_time"] * share
    labour = v["wage"] * (v["build_labour"] * share + v["part_labour"] / 60.0)
    total = machine + material + energy + labour + v["extra_cost"]
    return {
        "cost_per_part": total,
        "machine_rate": rate,
        "machine_cost": machine,
        "material_cost": material,
        "energy_cost": energy,
        "labour_cost": labour,
        "machine_share": 100.0 * machine / total if total else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cost of an additively made part",
        version="1.0.0",
        summary="Cost per good part from machine time, material with losses, energy, labour before and after the build, and failed builds, with the shares.",
        keywords=(
            "additive manufacturing cost",
            "3D printing cost",
            "machine rate",
            "cost per part",
            "打印成本",
            "增材制造成本",
            "机时费",
            "单件成本",
        ),
        inputs=(
            Param("build_time", "Time of one build.", unit="hour", symbol="T", hard_min=0.0, hard_min_exclusive=True),
            Param("parts", "Parts in one build.", symbol="n", hard_min=1.0, whole=True),
            Param("machine_price", "Price of the machine with installation.", symbol="K_m", hard_min=0.0),
            Param(
                "write_off",
                "Time over which it is written off.",
                unit="year",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "running_hours",
                "Hours of building per year.",
                unit="hour",
                symbol="h_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upkeep",
                "Service, gas and room per year.",
                symbol="K_a",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "part_mass",
                "Mass of one part with its supports.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "material_loss",
                "Material lost per mass built.",
                unit="percent",
                symbol="l",
                required=False,
                default=0.0,
                default_reason="all powder used again",
                hard_min=0.0,
            ),
            Param("material_price", "Price of one kilogram.", symbol="p_m", hard_min=0.0),
            Param(
                "mean_power",
                "Mean electric power.",
                unit="kW",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "energy_price",
                "Price of one kilowatt hour.",
                symbol="p_e",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "build_labour",
                "Working time per build.",
                unit="hour",
                symbol="t_b",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "part_labour",
                "Working time per part after the build.",
                unit="min",
                symbol="t_p",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "wage",
                "Cost of one hour of work.",
                symbol="w",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "extra_cost",
                "Other cost per part, such as heat treatment.",
                symbol="K_x",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "failure",
                "Share of the builds that fail.",
                unit="percent",
                symbol="f",
                required=False,
                default=0.0,
                default_reason="no failures",
                hard_min=0.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("cost_per_part", "Cost of one good part.", "1", "K"),
            Output("machine_rate", "Cost of one hour of the machine.", "1", "k_h"),
            Output("machine_cost", "Machine per part.", "1", "K_1"),
            Output("material_cost", "Material per part.", "1", "K_2"),
            Output("energy_cost", "Energy per part.", "1", "K_3"),
            Output("labour_cost", "Labour per part.", "1", "K_4"),
            Output("machine_share", "Machine over cost of the part.", "percent", "x_1"),
        ),
        formulas=(
            "k_h = (K_m/a + K_a)/h_a",
            "K_1 = k_h·T/(n·(1 − f)), K_2 = m·(1 + l)·p_m/(1 − f), K_3 = P·p_e·T/(n·(1 − f))",
            "K_4 = w·(t_b/(n·(1 − f)) + t_p), K = K_1 + K_2 + K_3 + K_4 + K_x",
        ),
        assumptions=(
            "All prices are in one currency.",
            "A failed build costs its full time and material, but no work on single parts.",
        ),
        limitations=(
            "Interest, profit and overhead are not included.",
            "Different parts in one build should share the time by their volume or height, not evenly.",
            "Design and data preparation are one-off costs and are not spread here.",
        ),
        sources=(BUILD_COST,),
        related=(
            "mechanical/Y-7402",
            "mechanical/Y-7405",
        ),
        formula=_formula,
    )
)
