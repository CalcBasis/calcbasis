"""mechanical/L-5111 — exceptional snow drifts, EN 1991-1-3 Annex B."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_snow import en1991_1_3

CALC_ID = "mechanical/L-5111"

NEEDS = {
    "multispan_valley": ("width_1", "width_2", "width_3"),
    "taller_structure": ("width_1", "width_2", "roof_pitch"),
    "parapet": ("width_1", "width_2"),
    "obstruction": ("width_1",),
    "door_canopy": ("width_1", "width_2"),
}


def _formula(v, ctx):
    case, h, s_k = v["case"], v["height"], v["ground_snow_load"]
    missing = [n for n in NEEDS[case] if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {case} needs {', '.join(missing)}.", hint="See EN 1991-1-3 B2 to B4."
        )
    b_1, b_2 = v["width_1"], v["width_2"]
    by_height = 2.0 * h / s_k
    if case == "multispan_valley":
        if v["width_3"] < max(b_1, b_2):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: width_3 is smaller than a drift length.",
                hint="b_3 is the width from which snow is blown; for equal spans 1.5 times the span.",
            )
        length = b_1
        peak = min(by_height, 2.0 * v["width_3"] / (b_1 + b_2), 5.0)
        out = {"second_drift_length": b_2}
    elif case in ("taller_structure", "parapet"):
        length = min(5.0 * h, b_1, 15.0)
        peak = min(by_height, 2.0 * max(b_1, b_2) / length, 8.0)
        out = {}
    elif case == "door_canopy":
        if b_1 > 5.0:
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: the canopy projects more than 5 m.", hint="Use case taller_structure."
            )
        length = min(5.0 * h, b_1)
        peak = min(by_height, 5.0, 2.0 * max(b_1, b_2) / length)
        out = {}
    else:
        if h > 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: B4(2) covers obstructions up to 1 m high.",
                hint="For a slender obstruction up to 2 m wide enter the smaller of its height and width.",
            )
        length = min(5.0 * h, b_1)
        peak = min(by_height, 5.0)
        out = {}
    at_wall = peak
    if case == "taller_structure":
        pitch = v["roof_pitch"]
        ridge = peak if pitch <= 15.0 else peak * max(30.0 - pitch, 0.0) / 15.0
        at_wall = peak if pitch <= 30.0 else peak * max(60.0 - pitch, 0.0) / 30.0
        out |= {"ridge_coefficient": ridge, "ridge_load": ridge * s_k}
    ctx.warn("accidental", "Accidental design situation: this drift acts alone, with no snow elsewhere on the roof.")
    return {
        "drift_load": at_wall * s_k,
        "drift_coefficient": at_wall,
        "drift_length": length,
        "limiting_coefficient": peak,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Exceptional snow drift on roofs (EN 1991-1-3 Annex B)",
        version="1.0.0",
        summary="Peak load, shape coefficient and length of exceptional snow drifts in valleys of multispan roofs, against taller buildings, behind parapets, at obstructions and on door canopies, by EN 1991-1-3 Annex B.",
        keywords=(
            "EN 1991-1-3",
            "exceptional snow drift",
            "Annex B",
            "parapet drift",
            "valley drift",
            "canopy snow",
            "accidental snow",
            "异常堆雪",
            "女儿墙堆雪",
            "欧标积雪漂移",
            "偶然雪荷载",
        ),
        inputs=(
            Param(
                "case",
                "Valley of a multispan roof (B2); roof against a taller structure (B3); behind a parapet, or an obstruction up to 1 m high, or a canopy over a door that projects at most 5 m (B4).",
                kind="choice",
                choices=tuple(NEEDS),
            ),
            Param(
                "height",
                "Height of the ridge above the valley, of the taller structure above the roof, of the parapet or of the obstruction.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ground_snow_load",
                "Characteristic snow load on the ground.",
                unit="kN/m^2",
                symbol="s_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width_1",
                "Width b_1 of the figure: slope beside the valley, lower roof, roof behind the parapet, roof beside the obstruction, or projection of the canopy.",
                unit="m",
                symbol="b_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width_2",
                "Width b_2: other slope of the valley, width of the taller structure, or whole width of the building behind the parapet or canopy.",
                unit="m",
                symbol="b_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width_3",
                "Width b_3 from which the snow is blown into the valley; 1.5 times the span for equal spans.",
                unit="m",
                symbol="b_3",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roof_pitch",
                "Pitch of the lower roof, whose ridge runs at right angles to the wall of the taller structure.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("drift_load", "Largest snow load of the drift.", "kN/m^2", "s_d"),
            Output(
                "drift_coefficient",
                "Shape coefficient at the valley, parapet or obstruction; at a taller structure μ_2, at the eaves beside the wall.",
                "1",
                "μ_d",
            ),
            Output("drift_length", "Drift length; the load falls to zero over it.", "m", "l_s"),
            Output("limiting_coefficient", "Coefficient before the reduction for the roof pitch.", "1", "μ_lim"),
            Output("second_drift_length", "Drift length on the other slope of the valley.", "m", "l_s2"),
            Output(
                "ridge_coefficient",
                "Coefficient at the ridge of the lower roof beside the wall, μ_1 of Table B1.",
                "1",
                "μ_r",
            ),
            Output("ridge_load", "Snow load at the ridge of the lower roof beside the wall.", "kN/m^2", "s_r"),
        ),
        formulas=(
            "s_d = μ_d s_k",
            "valley: μ = min[2 h/s_k, 2 b_3/(l_s1 + l_s2), 5], l_s1 = b_1, l_s2 = b_2",
            "taller structure and parapet: μ = min[2 h/s_k, 2 b/l_s, 8], l_s = min(5 h, b_1, 15 m), b = max(b_1, b_2)",
            "obstruction: μ = min[2 h/s_k, 5], canopy also 2 b/l_s; l_s = min(5 h, b_1)",
            "taller structure: μ_d = μ up to 30°, μ (60 − α)/30 to 60°, then 0; μ_r = μ up to 15°, μ (30 − α)/15 to 30°, then 0",
        ),
        assumptions=("The snow load on the roof is s = μ s_k, expression (5.3), without C_e and C_t.",),
        limitations=(
            "Use Annex B only where the National Annex allows it.",
            "For simultaneous drifts in several valleys the total is limited by B2(5), which is not checked.",
            "A valley behind a parapet at a gable end has the extra rule B4(5).",
        ),
        sources=(
            en1991_1_3(
                "Annex B, B2 to B4, Table B1, Figures B1 to B4; 5.2(3)P c)",
                "Limits 5 and 8, drift lengths 5 h and 15 m.",
            ),
        ),
        related=(
            "mechanical/L-5101",
            "mechanical/L-5107",
            "mechanical/L-5108",
        ),
        formula=_formula,
    )
)
