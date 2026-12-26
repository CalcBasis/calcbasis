"""mechanical/Y-3102 — lapping and polishing rate by Preston's relation."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import PRESTON, need, reject_unused

CALC_ID = "mechanical/Y-3102"


TRIAL = ("trial_removed", "trial_time", "trial_pressure", "trial_speed")


def _formula(v, ctx):
    if v["preston_factor"] is None:
        need(CALC_ID, v, TRIAL, "without Preston's factor")
        path = v["trial_speed"] * v["trial_time"]
        factor = 1e-9 * v["trial_removed"] / (v["trial_pressure"] * path)
    else:
        reject_unused(CALC_ID, v, TRIAL, "Preston's factor is given")
        factor = v["preston_factor"]
    pressure = 10.0 * v["force"] / v["area"]
    rate = 1e9 * factor * pressure * v["speed"]
    time = v["depth"] / rate
    out = {
        "factor": factor,
        "pressure": pressure,
        "removal_rate": rate,
        "time": time,
        "distance": v["speed"] * time,
    }
    if v["density"] is not None:
        out["mass"] = v["density"] * v["area"] * v["depth"] / 1e4
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lapping and polishing rate by Preston's relation",
        version="1.0.0",
        summary="Removal rate and time of lapping or polishing from pressure and speed with Preston's relation, where the factor is given or comes from a trial, with the sliding distance and the mass removed.",
        keywords=(
            "lapping",
            "polishing",
            "Preston equation",
            "removal rate",
            "pressure and speed",
            "研磨",
            "抛光",
            "普林斯顿方程",
            "去除率",
        ),
        inputs=(
            Param("force", "Force on the part.", unit="N", symbol="F", hard_min=0.0, hard_min_exclusive=True),
            Param("area", "Area in contact.", unit="cm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Mean sliding speed.", unit="m/min", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "preston_factor",
                "Preston's factor.",
                unit="1/Pa",
                symbol="k_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trial_removed",
                "Depth removed in a trial, to get the factor.",
                unit="um",
                symbol="h_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trial_time",
                "Time of the trial.",
                unit="min",
                symbol="t_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trial_pressure",
                "Pressure in the trial.",
                unit="kPa",
                symbol="p_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trial_speed",
                "Mean speed in the trial.",
                unit="m/min",
                symbol="v_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("depth", "Depth to remove.", unit="um", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "density",
                "Density of the part, for the mass.",
                unit="g/cm**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("factor", "Preston's factor.", "1/Pa", "k_r"),
            Output("pressure", "Pressure.", "kPa", "p"),
            Output("removal_rate", "Depth removed per minute.", "um/min", "w"),
            Output("time", "Time.", "min", "t"),
            Output("distance", "Sliding distance.", "m", "s"),
            Output("mass", "Mass removed.", "g", "m"),
        ),
        formulas=(
            "w = k_p·p·v, p = F/A",
            "k_p = h_v/(p_v·v_v·t_v)",
            "t = h/w, s = v·t",
            "m = ρ·A·h",
        ),
        assumptions=("The removal grows in proportion to pressure and speed; slurry and plate stay the same.",),
        limitations=(
            "At high speed the part floats on the slurry and the removal falls behind.",
            "The factor of a trial holds only for the same part, abrasive, plate and flow.",
        ),
        sources=(PRESTON,),
        related=(
            "mechanical/Y-3101",
            "mechanical/Y-3009",
        ),
        formula=_formula,
    )
)
