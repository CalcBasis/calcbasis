"""mechanical/F-6004 — precharge pressure of an accumulator by its task."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import pressure

CALC_ID = "mechanical/F-6004"

HYDAC_GUIDE = Source(
    title="Accumulator application guide",
    publisher="HYDAC",
    license_status="method_cited",
    url="https://betterfit-us.hydac.com/wp-content/uploads/Accumulator-Application-Guide.pdf",
    note="Read for the precharge rules (energy storage 0.9 × lowest working pressure, shock absorption 0.6 to 0.9 and "
    "pulsation dampening 0.6 to 0.8 × mean working pressure) and the pressure ratios 4:1 for bladder and 8:1, up to "
    "10:1, for diaphragm accumulators.",
)
TASKS = {"energy_storage": (0.9, 0.9), "shock_absorption": (0.6, 0.9), "pulsation_damping": (0.6, 0.8)}
RATIOS = {"bladder": 4.0, "diaphragm": 8.0, "piston": None}


def _formula(v, ctx):
    low, high = TASKS[v["task"]]
    working, top = v["working_pressure"], v["maximum_pressure"]
    if top < working:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the highest pressure ({top:g} bar) is below the working pressure ({working:g} bar).",
            hint="Check that the two pressures were not swapped.",
        )
    chosen = v["chosen_precharge"]
    precharge = chosen if chosen is not None else high * working
    out = {
        "precharge": precharge,
        "lowest_precharge": low * working,
        "highest_precharge": high * working,
        "pressure_ratio": top / precharge,
        "precharge_share": precharge / working,
    }
    allowed = v["allowed_ratio"] if v["allowed_ratio"] is not None else RATIOS[v["accumulator_type"]]
    if allowed is not None:
        out["precharge_for_ratio"] = top / allowed
        out["largest_ratio"] = allowed
        if out["pressure_ratio"] > allowed * (1.0 + 1e-9):
            ctx.warn(
                "pressure_ratio_too_large",
                f"The highest pressure is {out['pressure_ratio']:.3g} times the precharge, more than the {allowed:g} "
                f"allowed. The precharge would have to be at least {top / allowed:.4g} bar, or take another type.",
            )
    if chosen is not None and not low * working * (1 - 1e-9) <= chosen <= high * working * (1 + 1e-9):
        ctx.warn(
            "precharge_outside_rule",
            f"The usual precharge for this task lies between {low * working:.4g} and {high * working:.4g} bar.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Accumulator precharge pressure by task and allowable pressure ratio",
        version="1.0.1",
        summary=(
            "Nitrogen precharge of a hydraulic accumulator for storing energy, for taking up shocks or for damping "
            "pump pulsation, and whether the highest pressure stays within the ratio that a bladder or a diaphragm "
            "stands."
        ),
        keywords=(
            "precharge pressure",
            "nitrogen precharge",
            "pressure ratio",
            "bladder accumulator",
            "diaphragm accumulator",
            "pulsation damper",
            "shock absorber accumulator",
            "预充压力",
            "充气压力",
            "蓄能器压力比",
            "囊式蓄能器",
            "隔膜式蓄能器",
            "吸收脉动",
        ),
        inputs=(
            Param(
                "task",
                "energy_storage: gives out oil. shock_absorption: takes up pressure peaks. pulsation_damping: smooths "
                "the flow of a pump.",
                kind="choice",
                choices=tuple(TASKS),
            ),
            pressure(
                "working_pressure",
                "Lowest working gauge pressure for energy storage; mean working gauge pressure for the other tasks.",
                "p_w",
                hard_min_exclusive=True,
            ),
            pressure("maximum_pressure", "Highest gauge pressure that can occur.", "p_2"),
            Param(
                "accumulator_type",
                "Kind of the accumulator, for its largest pressure ratio.",
                kind="choice",
                choices=tuple(RATIOS),
                required=False,
                default="bladder",
                default_reason="the most common type, with the smallest ratio",
            ),
            Param(
                "allowed_ratio",
                "Largest ratio of highest pressure to precharge from the data sheet, if you know it.",
                symbol="r_all",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
            ),
            pressure(
                "chosen_precharge", "Precharge you have, to check it.", "p_0c", required=False, hard_min_exclusive=True
            ),
        ),
        outputs=(
            Output(
                "precharge", "Precharge at the working temperature: the chosen one or the highest usual.", "bar", "p_0"
            ),
            Output("lowest_precharge", "Lower end of the usual range.", "bar", "p_0min"),
            Output("highest_precharge", "Upper end of the usual range.", "bar", "p_0max"),
            Output("pressure_ratio", "Highest pressure over the precharge.", "1", "r"),
            Output("precharge_for_ratio", "Smallest precharge for the allowed ratio.", "bar", "p_0r"),
            Output("precharge_share", "Precharge over the working pressure.", "1", "x_0", intermediate=True),
            Output("largest_ratio", "Allowed ratio used.", "1", "r_max", intermediate=True),
        ),
        formulas=(
            "energy storage: p_0 = 0.9·p_w",
            "shock absorption: p_0 = (0.6 to 0.9)·p_w",
            "pulsation damping: p_0 = (0.6 to 0.8)·p_w",
            "r = p_2/p_0, p_0r = p_2/r_all",
        ),
        assumptions=(
            "Gauge pressures, as in the application guide; at the pressures of hydraulics the atmosphere hardly counts.",
        ),
        limitations=(
            "The values are for the working temperature; fill at another temperature with mechanical/F-6005.",
            "Follow the data sheet of the accumulator where it gives other limits.",
        ),
        sources=(HYDAC_GUIDE,),
        related=("mechanical/F-6005", "mechanical/F-6101", "mechanical/F-6102"),
        formula=_formula,
    )
)
