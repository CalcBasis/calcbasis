"""mechanical/L-9105 — lift impact and emergency landing of a helicopter, GB 50009-2012 10.3 and EN 1991-1-7 4.7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_accidental import en1991_1_7
from ._gb_live_sources import gb50009

CALC_ID = "mechanical/L-9105"


def _need(v, name: str, case: str) -> float:
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: case {case} needs {name}.", hint="See the list of inputs.")
    return v[name]


def _formula(v, ctx):
    if v["case"] == "helicopter":
        force = 3.0 * math.sqrt(_need(v, "helicopter_mass", "helicopter"))
        return {"impact_force": force, "impact_pressure": force / 4.0, "edge_distance": 7.0}
    weight = _need(v, "lift_weight", "lift")
    factor = v["lift_factor"]
    if factor is None:
        factor = 6.0
    elif v["lift_speed"] is not None and v["lift_speed"] >= 2.5 and factor < 6.0:
        ctx.warn("high_speed_lift", "Speed of 2.5 m/s or more: the commentary advises the upper limit, 6.")
    return {"impact_force": factor * weight, "force_factor": factor}


register(
    Calculation(
        id=CALC_ID,
        name="Lift impact and helicopter emergency landing force",
        version="1.0.0",
        summary="Vertical impact force of a lift on its pit, 4 to 6 times its total weight (GB 50009-2012 10.3.1), and of a helicopter in an emergency landing, 3 √m (GB 50009 10.3.3 and EN 1991-1-7 4.7).",
        keywords=(
            "GB 50009",
            "EN 1991-1-7",
            "lift pit load",
            "elevator impact",
            "helicopter emergency landing",
            "helipad",
            "accidental action",
            "电梯撞击荷载",
            "电梯底坑荷载",
            "直升机紧急着陆",
            "非正常着陆",
            "偶然荷载",
        ),
        inputs=(
            Param("case", "lift or helicopter.", kind="choice", choices=("lift", "helicopter")),
            Param(
                "lift_weight",
                "Total weight of the lift: rated load plus the car.",
                unit="kN",
                symbol="G",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lift_factor",
                "Factor on the weight, 4 to 6. Without it 6 is used.",
                symbol="β",
                required=False,
                hard_min=4.0,
                hard_max=6.0,
            ),
            Param(
                "lift_speed",
                "Rated speed of the lift, for a check of the factor.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "helicopter_mass",
                "Mass of the helicopter.",
                unit="kg",
                symbol="m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("impact_force", "Vertical equivalent static force.", "kN", "P_k"),
            Output("force_factor", "Factor used for the lift.", "1", "β_used"),
            Output("impact_pressure", "Pressure of the helicopter on its area of 2 m by 2 m.", "kN/m^2", "p_k"),
            Output(
                "edge_distance",
                "The helicopter force acts on the pad and up to this distance from its edge.",
                "m",
                "d_e",
            ),
        ),
        formulas=(
            "lift: P_k = β G, β = 4 to 6",
            "helicopter: P_k = 3 √m (kN, kg)",
            "p_k = P_k/(2 m × 2 m)",
        ),
        assumptions=("The force is vertical and static.",),
        limitations=(
            "The lift rule is for electric traction or positive-drive lifts, not for hydraulic lifts or dumb waiters.",
            "The normal landing load of a helipad is in mechanical/L-1216.",
        ),
        sources=(
            gb50009(
                "10.3.1 and 10.3.3 with commentary",
                "Factor 4 to 6, upper limit for lifts of 2.5 m/s or more; C = 3 kN/kg^0.5, area 2 m by 2 m, 7 m from the edge.",
            ),
            en1991_1_7("4.7, expression (4.3)", "The same helicopter rule."),
        ),
        related=(
            "mechanical/L-1216",
            "mechanical/L-9109",
        ),
        formula=_formula,
    )
)
