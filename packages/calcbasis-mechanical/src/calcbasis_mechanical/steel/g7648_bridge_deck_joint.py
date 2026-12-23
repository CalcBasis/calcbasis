"""mechanical/G-7648 — movement and openings of a bridge deck joint, after the FHWA superstructure manual 3.7.2 and 8.3.4."""

from __future__ import annotations

from math import ceil, cos, radians, sin

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7648"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_SINGLE, _MODULAR = 101.6, 76.2  # 4 in and 3 in


def _formula(v, ctx):
    hot, cold, start = v["hottest"], v["coldest"], v["setting_temperature"]
    if not cold <= start <= hot or cold == hot:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the temperatures are not in order. No result is returned.",
            hint="coldest is at most setting_temperature, which is at most hottest.",
        )
    rate = v["load_factor"] * v["expansion"] * v["expansion_length"] * 1000.0
    other = v["other_movement"] or 0.0
    across, along = cos(radians(v["skew_angle"])), sin(radians(v["skew_angle"]))
    total = rate * (hot - cold) + other
    out = {
        "thermal_range": v["expansion"] * v["expansion_length"] * 1000.0 * (hot - cold),
        "movement": total,
        "racking": total * along,
    }
    kind = v["joint_type"]
    gaps = v["gaps"] if kind == "modular" else 1.0
    least = v["least_opening"] * gaps
    largest = least + total * across
    out["largest_opening"] = largest
    out["setting_opening"] = least + rate * (hot - start) * across
    if kind == "finger_plate":
        if v["finger_length"] is None or v["finger_gap"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a finger plate needs finger_length and finger_gap. No result is returned.",
                hint="finger_length is measured from the root of the fingers, finger_gap is the clear space between them.",
            )
        out["finger_overlap"] = v["finger_length"] - largest
        out["finger_gap_limit"] = 50.8 if largest > 203.2 else 76.2
        if out["finger_overlap"] < 38.1 * (1.0 - 1e-9):
            ctx.warn(
                "small_overlap",
                "The fingers overlap by less than 38 mm (1.5 in) in the coldest state. Use longer fingers.",
            )
        if v["finger_gap"] > out["finger_gap_limit"] * (1.0 + 1e-9):
            ctx.warn("wide_finger_gap", "The space between the fingers is too wide.")
        return out
    limit = _MODULAR if kind == "modular" else _SINGLE
    out["gap_opening"] = largest / gaps
    out["gap_ratio"] = out["gap_opening"] / limit
    room = _MODULAR - v["least_opening"]
    if room > 0.0:
        out["modular_gaps"] = float(max(1, ceil(total * across / room - 1e-9)))
    if out["gap_ratio"] > 1.0 + 1e-9:
        ctx.warn(
            "gap_too_wide", "The gap in the road surface is too wide. Use a modular or finger joint, or more gaps."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bridge deck expansion joint: movement, openings, gap limits and finger overlap (AASHTO LRFD)",
        version="1.0.0",
        summary="Movement of a deck joint from temperature, split across and along a skewed joint, with the opening to set at the temperature of the day and the limits for strip seal, modular and finger plate joints.",
        keywords=(
            "bridge deck joint opening setting temperature",
            "strip seal joint gap limit 4 inches",
            "modular expansion joint number of gaps",
            "finger plate joint overlap opening",
            "桥梁 伸缩缝 开口宽度 安装温度",
            "桥面 伸缩缝 温度位移 斜交",
            "梳齿板 伸缩缝 搭接",
        ),
        inputs=(
            Param(
                "expansion_length",
                "Distance from the joint to the neutral point. On a curve, take the chord.",
                unit="m",
                symbol="L",
                **_POS,
            ),
            Param(
                "expansion",
                "Coefficient of thermal expansion.",
                unit="1/K",
                symbol="α",
                default=1.17e-05,
                default_reason="Steel, 0.0000065 per °F.",
                **_POS,
            ),
            Param("hottest", "Highest design temperature of the superstructure.", unit="degC", symbol="T_max"),
            Param("coldest", "Lowest design temperature.", unit="degC", symbol="T_min"),
            Param(
                "setting_temperature",
                "Temperature of the superstructure when the joint is set.",
                unit="degC",
                symbol="T_set",
            ),
            Param(
                "load_factor",
                "Load factor on the thermal movement.",
                unit="1",
                symbol="γ_TU",
                default=1.2,
                default_reason="AASHTO LRFD strength limit state for deformations.",
                hard_max=2.0,
                **_POS,
            ),
            Param(
                "other_movement",
                "Other factored movement at the joint, such as shrinkage or end rotation.",
                unit="mm",
                symbol="Δ_o",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "skew_angle",
                "Skew of the joint, 0 for a joint square to the movement.",
                unit="deg",
                symbol="θ",
                default=0.0,
                default_reason="Square joint.",
                hard_min=0.0,
                hard_max=75.0,
            ),
            Param(
                "joint_type",
                "Type of joint.",
                kind="choice",
                choices=("single_gap", "modular", "finger_plate"),
                default="single_gap",
                default_reason="Strip seal or compression seal.",
            ),
            Param(
                "gaps",
                "Number of gaps of a modular joint.",
                unit="1",
                symbol="n_g",
                whole=True,
                hard_min=1,
                hard_max=30,
                default=2,
                default_reason="Least number for a modular joint. Not used for the others.",
            ),
            Param(
                "least_opening",
                "Opening of one gap in the hottest state, square to the joint.",
                unit="mm",
                symbol="W_min",
                hard_min=0.0,
            ),
            Param(
                "finger_length",
                "Length of the fingers from their root.",
                unit="mm",
                symbol="L_f",
                required=False,
                **_POS,
            ),
            Param(
                "finger_gap",
                "Clear space between adjacent fingers, across the traffic.",
                unit="mm",
                symbol="b_f",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("movement", "Factored movement range.", "mm", "Δ"),
            Output("largest_opening", "Total opening in the coldest state, square to the joint.", "mm", "W_max"),
            Output("setting_opening", "Total opening to set at the setting temperature.", "mm", "W_set"),
            Output("racking", "Factored movement along the joint.", "mm", "Δ_r"),
            Output("gap_opening", "Largest opening of one gap.", "mm", "W_1"),
            Output("gap_ratio", "Largest gap over its limit.", "1", "η_W"),
            Output("modular_gaps", "Number of gaps a modular joint needs.", "1", "n_req"),
            Output("finger_overlap", "Overlap of the fingers in the coldest state.", "mm", "L_o"),
            Output("finger_gap_limit", "Largest space between adjacent fingers.", "mm", "b_lim"),
            Output("thermal_range", "Thermal movement range without load factor.", "mm", "Δ_T", intermediate=True),
        ),
        formulas=(
            "Δ_T = α·L·(T_max − T_min)",
            "Δ = γ_TU·Δ_T + Δ_o",
            "W_max = n_g·W_min + Δ·cosθ, Δ_r = Δ·sinθ",
            "W_set = n_g·W_min + γ_TU·α·L·(T_max − T_set)·cosθ",
            "W_1 = W_max/n_g ≤ 101.6 mm (4 in) for one gap, 76.2 mm (3 in) for a modular joint",
            "Finger plate: L_o = L_f − W_max ≥ 38.1 mm (1.5 in)",
            "b_f ≤ 50.8 mm (2 in) for W_max > 203.2 mm (8 in), else 76.2 mm (3 in)",
        ),
        assumptions=("The deck moves along the line to the neutral point, without restraint.",),
        limitations=(
            "The other movement counts for the cold side only.",
            "The maker of the seal gives the least opening and the racking that the seal can take.",
            "Openings are square to the joint. On a skewed joint the gap is longer in the direction of the traffic.",
            "The seal, the edge beams, the anchorage and the finger plates themselves are separate checks.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "3.7.2 (pages 3.44 to 3.46) and 8.3.4 (page 8.59)",
                "Table 3.7.2-1 gives design temperatures: for steel 0 to 120 °F in a moderate and −30 to 120 °F in a cold climate.",
            ),
        ),
        related=(
            "mechanical/G-7639",
            "mechanical/G-7628",
        ),
        formula=_formula,
    )
)
