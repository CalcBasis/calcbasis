"""mechanical/M-3110 — life of a rolling bearing that swings to and fro."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._bearing import BEARING_TYPE, EXPONENT, heavy_load_warning, iso_281
from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-3110"
SWING = Source(
    title="Swinging bearing as a bearing that turns the same way in total",
    license_status="own_derivation",
    note="One swing cycle with the amplitude θ to each side turns the ring by 4·θ in all, which is θ/90° of a turn. The way of a rolling element on the "
    "inner race is (1 + γ)/2 and on the outer race (1 − γ)/2 of the angle, γ = D_w·cos α/D_pw. If 2·θ times this share is less than the angle between two "
    "elements, 360°/Z, parts of the race are never rolled over.",
)


def _formula(v, ctx):
    swing, load, rating = v["swing_amplitude"], v["equivalent_load"], v["dynamic_load_rating"]
    heavy_load_warning(ctx, load, rating)
    turns = swing / 90.0
    million = (rating / load) ** EXPONENT[v["bearing_type"]]
    cycles = million / turns
    out = {
        "life_cycles": cycles,
        "life_revolutions": million,
        "turns_per_cycle": turns,
        "equivalent_load_rotating": load * turns ** (1.0 / EXPONENT[v["bearing_type"]]),
    }
    if v["swing_rate"] is not None:
        out["life_hours"] = cycles * 1e6 / (60.0 * v["swing_rate"])
        out["equivalent_speed"] = v["swing_rate"] * turns
    if v["required_cycles"] is not None:
        out["needed_rating"] = load * (v["required_cycles"] * turns) ** (1.0 / EXPONENT[v["bearing_type"]])
        if out["needed_rating"] > rating * (1.0 + 1e-9):
            ctx.warn("life_too_short", "The bearing does not reach the wanted number of cycles.")
    given = [v[name] is not None for name in ("element_count", "element_diameter", "pitch_diameter")]
    if any(given):
        if not all(given):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the smallest useful swing needs all sizes of the bearing.",
                hint="Give element_count, element_diameter and pitch_diameter together, or none of them.",
            )
        gamma = v["element_diameter"] * math.cos(math.radians(v["contact_angle"])) / v["pitch_diameter"]
        if gamma >= 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the rolling elements are larger than the pitch circle.",
                hint="Check element_diameter and pitch_diameter.",
            )
        spacing = 360.0 / v["element_count"]
        out["critical_swing_outer"] = spacing / (1.0 - gamma)
        out["critical_swing_inner"] = spacing / (1.0 + gamma)
        if swing < out["critical_swing_inner"] * (1.0 - 1e-9):
            ctx.warn(
                "small_swing",
                "The rolled parts of the races do not meet. The bearing can wear or rust at the rolling elements long before this life; "
                "turn it fully from time to time.",
            )
        elif swing < out["critical_swing_outer"] * (1.0 - 1e-9):
            ctx.warn(
                "small_swing_outer",
                "On the outer race the rolled parts do not meet; some places there are never oiled.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Life of an oscillating rolling bearing",
        version="1.0.0",
        summary="Life in swings and hours of a rolling bearing that only swings to and fro, the load rating it needs, and the smallest swing at "
        "which the rolling elements still cover the whole races.",
        keywords=(
            "oscillating bearing life",
            "swinging bearing",
            "oscillation angle",
            "critical oscillation angle",
            "bearing in a joint",
            "false brinelling",
            "摆动轴承寿命",
            "摆动工况",
            "摆角",
            "临界摆角",
            "往复摆动",
            "伪布氏压痕",
        ),
        inputs=(
            BEARING_TYPE,
            positive("dynamic_load_rating", "Basic dynamic load rating from the catalogue.", "kN", "C"),
            positive("equivalent_load", "Dynamic equivalent load, from mechanical/M-3005.", "kN", "P"),
            Param(
                "swing_amplitude",
                "Swing to each side of the middle, half of the whole angle.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            optional("swing_rate", "Full swing cycles per minute, there and back.", "1/min", "n_s"),
            optional("required_cycles", "Wanted life in millions of swing cycles.", None, "N_req"),
            optional("element_count", "Number of rolling elements in one row.", None, "Z"),
            optional("element_diameter", "Diameter of the rolling elements.", "mm", "D_w"),
            optional(
                "pitch_diameter", "Diameter of the circle through the centres of the rolling elements.", "mm", "D_pw"
            ),
            Param(
                "contact_angle",
                "Contact angle.",
                unit="deg",
                symbol="α",
                default=0.0,
                default_reason="radial bearing",
                hard_min=0.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("life_cycles", "Life in millions of swing cycles, 90 percent of the bearings.", "1", "N_10"),
            Output("life_hours", "Life in hours.", "h", "L_h"),
            Output("life_revolutions", "Life in millions of full turns.", "1", "L_10"),
            Output("needed_rating", "Load rating for the wanted life.", "kN", "C_req"),
            Output("equivalent_load_rotating", "Load with the same life in turns as the swings.", "kN", "P_e"),
            Output("equivalent_speed", "Speed of steady turning with the same life in hours.", "rpm", "n_e"),
            Output("turns_per_cycle", "Full turns that count for one swing cycle.", "1", "u"),
            Output(
                "critical_swing_inner", "Smallest swing at which the rolled parts of the inner race meet.", "deg", "θ_i"
            ),
            Output(
                "critical_swing_outer", "Smallest swing at which the rolled parts of the outer race meet.", "deg", "θ_e"
            ),
        ),
        formulas=(
            "u = 4·θ/360° = θ/90°, L_10 = (C/P)^p, p = 3 (ball), 10/3 (roller)",
            "N_10 = L_10/u, L_h = 10⁶·N_10/(60·n_s), n_e = u·n_s",
            "C_req = P·(N_req·u)^(1/p), P_e = P·u^(1/p)",
            "γ = D_w·cos α/D_pw",
            "θ_i = 360°/[Z·(1 + γ)], θ_e = 360°/[Z·(1 − γ)]",
        ),
        assumptions=(
            "Fatigue counts the rolled way, so a swing does the same damage as turning by the same angle.",
            "The load does not change during the swing.",
        ),
        limitations=(
            "At small swings the loaded place on the race stays the same and rolled over more often; the true fatigue life is then different.",
            "At very small swings the bearing fails by wear and rust (false brinelling), not by fatigue.",
        ),
        sources=(iso_281("5.3.1, 6.3.1", "Read for the life equation and its exponents."), SWING),
        related=("mechanical/M-3101", "mechanical/M-3005", "mechanical/M-3107"),
        formula=_formula,
    )
)
