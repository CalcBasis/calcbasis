"""mechanical/L-8117 — time-history analysis rules, GB/T 50011 5.1.2 and Tables 5.1.2-1, 5.1.2-2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_seismic_sources import gb50011

CALC_ID = "mechanical/L-8117"
INTENSITY = {"0.05g": 6, "0.10g": 7, "0.15g": 7, "0.20g": 8, "0.30g": 8, "0.40g": 9}
PEAK = {  # cm/s²
    "frequent": {"0.05g": 18.0, "0.10g": 35.0, "0.15g": 55.0, "0.20g": 70.0, "0.30g": 110.0, "0.40g": 140.0},
    "rare": {"0.05g": 125.0, "0.10g": 220.0, "0.15g": 310.0, "0.20g": 400.0, "0.30g": 510.0, "0.40g": 620.0},
}
SINGLE_MIN, MEAN_MIN = 0.65, 0.80


def height_threshold(acc: str, site: str | None) -> float | None:
    i = INTENSITY[acc]
    if i == 6:
        return None
    if i == 7:
        return 100.0
    if i == 9:
        return 60.0
    if site is None:
        return None
    return 100.0 if site in ("I", "II") else 80.0


def _formula(v, ctx):
    acc, level = v["design_acceleration"], v["earthquake_level"]
    out = {"peak_acceleration": PEAK[level][acc]}
    th = height_threshold(acc, v["site_class"])
    if th is not None:
        out["height_threshold"] = th
    elif INTENSITY[acc] == 8:
        ctx.warn("site_needed", "At intensity 8 the height threshold depends on the site class (100 m for I–II, "
                 "80 m for III–IV); give site_class.")  # fmt: skip
    required = v["special_case"] == "yes"
    if v["building_height"] is not None and th is not None and v["building_height"] > th:
        required = True
    out["required"] = 1.0 if required else 0.0
    if required:
        ctx.warn("time_history_required", "Time-history analysis is required as a supplementary check under the "
                 "frequent earthquake.")  # fmt: skip
    n = v["record_count"]
    if n is not None:
        if n < 3:
            raise CalcError("out_of_scope", f"{CALC_ID}: 5.1.2 works with at least three records.",
                            hint="Use three records (envelope) or seven or more (mean).")  # fmt: skip
        out["minimum_real_records"] = float(math.ceil(2.0 * n / 3.0 - 1e-9))
        ctx.warn("result_rule", "Take the envelope of the records and the larger with the modal result."
                 if n < 7 else "Take the mean of the records and the larger with the modal result.")  # fmt: skip
    shears = v["record_base_shears"]
    modal = v["modal_base_shear"]
    if shears:
        if modal is None:
            raise CalcError("missing_input", f"{CALC_ID}: the base shear check needs the modal base shear.",
                            hint="modal_base_shear is the base shear of the response spectrum (modal) analysis.")  # fmt: skip
        ratios = [r["base_shear"] / modal for r in shears]
        out["smallest_ratio"] = min(ratios)
        out["mean_ratio"] = sum(ratios) / len(ratios)
        if min(ratios) < SINGLE_MIN - 1e-9:
            ctx.warn("record_shear_low", f"A record gives {min(ratios):.1%} of the modal base shear, below 65 %.")
        if out["mean_ratio"] < MEAN_MIN - 1e-9:
            ctx.warn("mean_shear_low", f"The mean is {out['mean_ratio']:.1%} of the modal base shear, below 80 %.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Time-history analysis rules: records, peak acceleration, base shear (GB 50011)",
        version="1.0.0",
        summary=(
            "Rules of GB/T 50011-2010 (2024 edition) 5.1.2 for elastic time-history analysis: when it is "
            "required (Table 5.1.2-1 heights, specially irregular and category A buildings), the peak "
            "acceleration of the records (Table 5.1.2-2), at least 2/3 real records, and the base shear check "
            "(each record ≥ 65 %, mean ≥ 80 % of the modal result)."
        ),
        keywords=(
            "GB 50011",
            "time history",
            "ground motion records",
            "base shear",
            "时程分析",
            "选波",
            "加速度时程最大值",
            "底部剪力校核",
            "抗震",
        ),  # fmt: skip
        inputs=(
            Param(
                "design_acceleration",
                "Design basic acceleration: 0.05g to 0.40g.",
                kind="choice",
                choices=tuple(INTENSITY),
            ),  # fmt: skip
            Param(
                "earthquake_level",
                "frequent or rare.",
                kind="choice",
                choices=("frequent", "rare"),
                default="frequent",
                default_reason="5.1.2 item 3 is the frequent-earthquake check.",
            ),  # fmt: skip
            Param(
                "site_class",
                "Site class I, II, III or IV (needed at intensity 8).",
                kind="choice",
                choices=("I", "II", "III", "IV"),
                required=False,
            ),  # fmt: skip
            Param("building_height", "Building height.", unit="m", symbol="H", required=False, hard_min=0.0),
            Param(
                "special_case",
                "yes for specially irregular or category A (甲类) buildings.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="Ordinary buildings.",
            ),  # fmt: skip
            Param(
                "record_count",
                "Number of acceleration records used.",
                unit="1",
                whole=True,
                required=False,
                hard_min=1.0,
            ),  # fmt: skip
            Param(
                "record_base_shears",
                "Base shear of each elastic time-history run.",
                kind="table",
                fields=(Param("base_shear", "Base shear of the record.", unit="kN", hard_min=0.0),),
                min_rows=1,
                max_rows=30,
                required=False,
            ),
            Param(
                "modal_base_shear",
                "Base shear of the modal response spectrum analysis.",
                unit="kN",
                symbol="V_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
        ),
        outputs=(
            Output("peak_acceleration", "Peak acceleration of the records.", "cm/s^2", "A_max"),
            Output("required", "1 if time-history analysis is required, else 0.", "1", "req"),
            Output("height_threshold", "Height above which it is required.", "m", "H_th"),
            Output("minimum_real_records", "Least number of real (recorded) motions.", "1", "n_real"),
            Output("smallest_ratio", "Smallest record base shear over the modal one.", "1", "V_min/V_0"),
            Output("mean_ratio", "Mean record base shear over the modal one.", "1", "V_avg/V_0"),
        ),
        formulas=(
            "required if H > 100 m (7, 8 at I–II), 80 m (8 at III–IV), 60 m (9), or specially irregular, category A",
            "n_real ≥ 2n/3; V_k ≥ 0.65 V_0, mean V ≥ 0.80 V_0",
        ),
        assumptions=(
            "Intensity follows the acceleration: 0.05g → 6, 0.10g and 0.15g → 7, 0.20g and 0.30g → 8, 0.40g → 9.",
        ),  # fmt: skip
        limitations=("Matching the mean response spectrum to the code spectrum is not checked here.",),
        sources=(
            gb50011(
                "5.1.2 item 3, Tables 5.1.2-1 and 5.1.2-2",
                "Required for specially irregular and category A buildings and above 100 m (8 at I–II and "
                "7), 80 m (8 at III–IV), 60 m (9); peak acceleration 18, 35 (55), 70 (110), 140 cm/s² "
                "frequent and 125, 220 (310), 400 (510), 620 rare for intensities 6 to 9, brackets for 0.15g "
                "and 0.30g; real records at least 2/3; each record base shear ≥ 65 %, mean ≥ 80 % of the "
                "modal result; three records → envelope, seven or more → mean.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-8005", "mechanical/L-8103"),
        formula=_formula,
    )
)
