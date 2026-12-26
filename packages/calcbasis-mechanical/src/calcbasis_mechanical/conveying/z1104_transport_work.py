"""mechanical/Z-1104 — least power to move and lift bulk material."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import LIFT_WORK, G

CALC_ID = "mechanical/Z-1104"


def _formula(v, ctx):
    weight = v["flow"] * G / 3600.0
    lifting, rubbing = weight * v["lift"], weight * v["friction"] * v["distance"]
    least = lifting + rubbing
    out = {
        "lifting_power": lifting,
        "friction_power": rubbing,
        "least_power": least,
        "energy_per_tonne": least / v["flow"],
    }
    if v["distance"] > 0.0:
        out["energy_per_tonne_km"] = 1000.0 * least / v["flow"] / v["distance"]
    if v["measured_power"] is not None and least > 0.0:
        out["overall_efficiency"] = least / v["measured_power"]
        if least > v["measured_power"]:
            ctx.warn("above_one", "The measured power is less than the least power: check the flow and the friction.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least power to move and lift bulk material",
        version="1.0.0",
        summary="Power for lifting and for friction along the way of a steady flow, the energy per tonne and per tonne-kilometre, and the overall efficiency against a measured power.",
        keywords=(
            "theoretical conveying power",
            "lifting power",
            "specific energy",
            "energy per tonne",
            "conveyor efficiency",
            "理论功率",
            "提升功率",
            "单位能耗",
            "每吨电耗",
            "输送效率",
        ),
        inputs=(
            Param("flow", "Mass flow.", unit="t/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "lift",
                "Height the material is raised, negative downhill.",
                unit="m",
                symbol="H",
                required=False,
                default=0.0,
                default_reason="level way",
            ),
            Param(
                "distance",
                "Level distance.",
                unit="m",
                symbol="L_h",
                required=False,
                default=0.0,
                default_reason="lift only",
                hard_min=0.0,
            ),
            Param(
                "friction",
                "Total friction force over the weight of the material, for all resistances together.",
                symbol="f_t",
                required=False,
                default=0.0,
                default_reason="no friction, the theoretical least",
                hard_min=0.0,
            ),
            Param(
                "measured_power",
                "Power taken from the mains.",
                unit="kW",
                symbol="P_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("lifting_power", "Power to lift the material.", "kW", "P_H"),
            Output("friction_power", "Power against friction.", "kW", "P_F"),
            Output("least_power", "Sum, negative if the material gives power back.", "kW", "P_t"),
            Output("energy_per_tonne", "Energy per tonne.", "kWh/t", "e_t"),
            Output("energy_per_tonne_km", "Energy per tonne and kilometre of level distance.", "kWh/(t*km)", "e_tk"),
            Output("overall_efficiency", "Least over measured power.", "1", "η"),
        ),
        formulas=(
            "P_H = Q·g·H/3600, P_F = f_t·Q·g·L_h/3600",
            "P_t = P_H + P_F, e_t = P_t/Q, e_tk = e_t/L_h",
            "η = P_t/P_m",
        ),
        assumptions=("The flow is steady, and the speed of the material is the same at both ends.",),
        limitations=(
            "The friction factor sums up the whole machine; no value is suggested here. For belt conveyors use mechanical/Z-2101.",
        ),
        sources=(LIFT_WORK,),
        related=(
            "mechanical/Z-1101",
            "mechanical/Z-2101",
            "mechanical/Z-2201",
            "mechanical/M-7307",
        ),
        formula=_formula,
    )
)
