"""mechanical/Y-3007 — grinding power, forces and specific energy."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import POWER, SHAW_MALKIN, need, one_of, reject_unused

CALC_ID = "mechanical/Y-3007"


def _formula(v, ctx):
    pair = ("depth_of_cut", "work_speed")
    if v["specific_rate"] is None:
        need(CALC_ID, v, pair, "the removal rate")
        rate = v["depth_of_cut"] * v["work_speed"] * 1000.0 / 60.0
    else:
        reject_unused(CALC_ID, v, pair, "a given removal rate")
        rate = v["specific_rate"]
    flow = rate * v["width"]
    if one_of(CALC_ID, v, ("specific_energy", "measured_power")) == "specific_energy":
        energy = v["specific_energy"]
        power = energy * flow / 1000.0
    else:
        power = v["measured_power"]
        energy = 1000.0 * power / flow
    force = 1000.0 * power / v["wheel_speed"]
    out = {
        "specific_rate": rate,
        "equivalent_thickness": rate / v["wheel_speed"],
        "specific_energy": energy,
        "power": power,
        "tangential_force": force,
        "removal_rate": 0.06 * flow,
    }
    if v["efficiency"] is not None:
        out["motor_power"] = power / v["efficiency"]
    if v["force_ratio"] is not None:
        out["normal_force"] = force / v["force_ratio"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Grinding power, forces and specific energy",
        version="1.0.0",
        summary="Specific removal rate, power, tangential and normal force from the specific grinding energy, or the specific energy from the power measured on the machine.",
        keywords=(
            "grinding power",
            "specific grinding energy",
            "specific removal rate",
            "grinding force",
            "磨削功率",
            "磨削比能",
            "磨削力",
            "单位宽度去除率",
        ),
        inputs=(
            Param(
                "width",
                "Width of the contact between wheel and work.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wheel_speed",
                "Speed at the circumference of the wheel.",
                unit="m/s",
                symbol="v_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth_of_cut",
                "Depth of cut of the wheel.",
                unit="mm",
                symbol="a_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_speed",
                "Speed of the work.",
                unit="m/min",
                symbol="v_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_rate",
                "Volume removed per second and mm of width. Give this or depth and work speed.",
                unit="mm**3/s/mm",
                symbol="Q_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_energy",
                "Energy per volume removed. Give this or measured_power.",
                unit="J/mm**3",
                symbol="e_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "measured_power",
                "Power of the spindle in the cut less the power when idling. Give this or specific_energy.",
                unit="kW",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force_ratio",
                "Tangential over normal force, for the normal force.",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency from motor to spindle.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("specific_rate", "Volume removed per second and mm of width.", "mm**3/s/mm", "Q_w"),
            Output("equivalent_thickness", "Equivalent chip thickness.", "µm", "h_eq"),
            Output("specific_energy", "Energy per volume removed.", "J/mm**3", "e_c"),
            Output("power", "Grinding power at the wheel.", "kW", "P"),
            Output("motor_power", "Power of the motor for the cut.", "kW", "P_m"),
            Output("tangential_force", "Tangential force.", "N", "F_t"),
            Output("normal_force", "Force that pushes wheel and work apart.", "N", "F_n"),
            Output("removal_rate", "Volume removed per minute.", "cm**3/min", "Q"),
        ),
        formulas=(
            "Q_w = a_e·v_w",
            "h_eq = Q_w/v_s",
            "P = e_c·Q_w·b, P_m = P/η",
            "F_t = P/v_s, F_n = F_t/μ",
        ),
        assumptions=("The work speed is small against the wheel speed.",),
        limitations=(
            "The specific energy depends on material, wheel and chip thickness; it rises steeply for thin chips and blunt wheels. Measure it on a similar job.",
            "Whether the work burns is not checked.",
        ),
        sources=(
            SHAW_MALKIN,
            POWER,
        ),
        related=(
            "mechanical/Y-3003",
            "mechanical/Y-3005",
            "mechanical/Y-3002",
        ),
        formula=_formula,
    )
)
